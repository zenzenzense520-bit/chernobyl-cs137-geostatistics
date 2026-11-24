from __future__ import annotations

from dataclasses import asdict
import json
import logging

import numpy as np

from .config import CONFIG, ProjectConfig
from .data import load_samples
from .kriging import drift_fit, krige
from .methods import CONCENTRATION_METHODS, ModelSet, fit_models, make_grid, predict_concentration, predict_indicator
from .plotting import configure_style
from .plotting.eda import plot_eda, plot_sampling, plot_sector_rose, plot_trend
from .plotting.results import (
    plot_anisotropy_compare,
    plot_bullseye_zoom,
    plot_cross_validation,
    plot_metric_bars,
    plot_probability,
    plot_surfaces,
    plot_transformation,
    plot_variograms,
)
from .validation import ValidationResults, cross_validate, leave_one_out, metrics_as_dict
from .variography import FittedVariogram, fit_variogram


LOGGER = logging.getLogger(__name__)


def _variogram_summary(fitted: FittedVariogram) -> dict[str, object]:
    return {
        "isotropic": asdict(fitted.isotropic),
        "anisotropy": asdict(fitted.anisotropy),
        "directional_models": [
            {"azimuth_deg": experiment.direction, **asdict(model)}
            for experiment, model in zip(fitted.experiments, fitted.directional_models)
        ],
    }


def _write_metrics(results: list[ValidationResults], config: ProjectConfig) -> None:
    lines = ["# 交叉验证结果", "", "ME、RMSE、MAE 单位 Ci/km²；log-RMSE、ASE、RMSSE 在 log(1+z) 尺度计算。", ""]
    for result in results:
        lines += [f"## {result.scheme}", "",
                  "| 方法 | ME | RMSE | MAE | log-RMSE | ASE | RMSSE |", "|---|---:|---:|---:|---:|---:|---:|"]
        for item in result.concentration:
            ase = "—" if item.ase_log1p is None else f"{item.ase_log1p:.3f}"
            rmsse = "—" if item.rmsse_log1p is None else f"{item.rmsse_log1p:.3f}"
            lines.append(f"| {item.method} | {item.me_ci_km2:+.2f} | {item.rmse_ci_km2:.2f} | {item.mae_ci_km2:.2f} | "
                         f"{item.rmse_log1p:.3f} | {ase} | {rmsse} |")
        lines += ["", "| 指示阈值（Ci/km²） | Brier | ROC-AUC | 样本超标率 |", "|---:|---:|---:|---:|"]
        for item in result.indicator:
            lines.append(f"| {item.threshold_ci_km2:g} | {item.brier_score:.3f} | {item.roc_auc:.3f} | {item.prevalence:.3f} |")
        lines.append("")
    (config.table_dir / "cross_validation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(config: ProjectConfig = CONFIG) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    configure_style()
    config.ensure_directories()
    figures = config.figure_dir
    for ext in ("*.png", "*.pdf", "*.svg"):
        for old in figures.glob(ext):
            old.unlink()
    LOGGER.info("读取并审计 UKCEH 原始数据")
    samples, audit = load_samples(config)
    xy = samples.coordinates
    log_values = samples.log_values
    LOGGER.info("有效 Cs-137 样本 %d 个；均值 %.3f，最大值 %.3f Ci/km²", audit.valid_cs137, audit.mean_ci_km2, audit.maximum_ci_km2)
    plot_sampling(samples, figures / "01_sampling_map.png")
    plot_sector_rose(samples, figures / "02_sector_rose.png")
    plot_eda(samples, figures / "03_eda_histogram_qq.png")
    plot_trend(samples, figures / "04_trend_analysis.png")

    LOGGER.info("拟合变异函数：原始 / log / 一阶残差 / 径向衰减残差")
    raw_fit = fit_variogram(xy, samples.cs137_ci_km2)
    models = fit_models(xy, samples.cs137_ci_km2)
    linear_coefficients, linear_residual = drift_fit(xy, log_values, "linear")
    radial_coefficients, radial_residual = drift_fit(xy, log_values, "radial")
    plot_variograms(models.ordinary, figures / "05_directional_variograms_log.png", "直接对 log 值计算的方向半变异函数（表观结构）")
    plot_variograms(models.radial, figures / "06_directional_variograms_residual.png", "扣除径向衰减漂移后的方向半变异函数（残差结构）")
    plot_anisotropy_compare(models.ordinary, models.radial, figures / "07_anisotropy_compare.png")
    plot_transformation(xy, [
        ("① 原始值", samples.cs137_ci_km2, "#64748b"),
        ("② log(1+z)", log_values, "#2563eb"),
        ("③ log − 一阶 XY 趋势", linear_residual, "#0ea5e9"),
        ("④ log − 径向衰减 ln r", radial_residual, "#dc2626"),
    ], figures / "08_transformation_detrending.png")

    thresholds = config.thresholds_ci_km2
    LOGGER.info("五折交叉验证（每折重估）")
    cv = cross_validate(samples, thresholds, config.cv_folds, config.random_seed)
    indicator_fits = {t: fit_variogram(xy, (samples.cs137_ci_km2 > t).astype(float)) for t in thresholds}
    LOGGER.info("留一法交叉验证（固定模型）")
    loo = leave_one_out(samples, thresholds, models, indicator_fits)
    _write_metrics([cv, loo], config)
    plot_cross_validation(cv, figures / "13_cross_validation_scatter.png")
    plot_metric_bars(cv, loo, figures / "14_cross_validation_metrics.png")

    axis, x_grid, y_grid, mask = make_grid(config.grid_radius_km, config.grid_size)
    targets = np.column_stack((x_grid.ravel(), y_grid.ravel()))
    surfaces: dict[str, np.ndarray] = {}
    for method in CONCENTRATION_METHODS:
        LOGGER.info("生成浓度面：%s", method)
        surfaces[method] = predict_concentration(method, xy, samples.cs137_ci_km2, targets, models).concentration
    rbf_negative_share = float(np.mean(surfaces["RBF"][mask] <= 0.1))
    plot_surfaces(axis, mask, surfaces, samples, figures / "09_concentration_surfaces.png", rbf_negative_share)

    zoom_axis = np.linspace(-25, 25, 251)
    zx, zy = np.meshgrid(zoom_axis, zoom_axis)
    zoom_targets = np.column_stack((zx.ravel(), zy.ravel()))
    zoom = {m: predict_concentration(m, xy, samples.cs137_ci_km2, zoom_targets, models).concentration for m in ("IDW", "KED")}
    plot_bullseye_zoom(zoom_axis, zoom, samples, figures / "10_idw_bullseye_zoom.png")

    ked = krige(xy, log_values, targets, models.radial, anisotropic=False, drift="radial")
    log_std = np.sqrt(ked.variance)
    probabilities: dict[float, np.ndarray] = {}
    areas: dict[float, float] = {}
    areas_90: dict[float, float] = {}
    cell_area = float((axis[1] - axis[0]) ** 2)
    for threshold in thresholds:
        LOGGER.info("指示克里金概率面：%.1f Ci/km²", threshold)
        probability, _, _ = predict_indicator(xy, samples.cs137_ci_km2, targets, threshold, indicator_fits[threshold])
        probabilities[threshold] = probability
        areas[threshold] = float(np.sum(mask & (probability > 0.5)) * cell_area)
        areas_90[threshold] = float(np.sum(mask & (probability > 0.9)) * cell_area)
    plot_probability(axis, mask, probabilities, log_std, samples, areas, figures / "11_probability_uncertainty.png")
    # 对照：KED 点估计直接按阈值硬分类的面积
    hard_areas = {t: float(np.sum(mask & (surfaces["KED"] > t)) * cell_area) for t in thresholds}

    payload: dict[str, np.ndarray] = {"axis": axis, "mask": mask, "ked_log_std": log_std}
    payload.update({f"surface_{name}": values for name, values in surfaces.items()})
    payload.update({f"probability_{threshold:g}": values for threshold, values in probabilities.items()})
    np.savez_compressed(config.processed_dir / "interpolation_surfaces.npz", **payload)

    r2_radial = 1 - np.var(radial_residual) / np.var(log_values)
    r2_linear = 1 - np.var(linear_residual) / np.var(log_values)
    summary = {
        "data": asdict(audit),
        "drift": {
            "linear_coefficients": linear_coefficients.tolist(),
            "linear_r2": float(r2_linear),
            "radial_coefficients": radial_coefficients.tolist(),
            "radial_r2": float(r2_radial),
            "radial_formula": "log(1+Cs) = b0 + b1·ln(max(r,5 km))",
        },
        "variograms": {
            "raw": _variogram_summary(raw_fit),
            "ordinary_log1p": _variogram_summary(models.ordinary),
            "linear_residual": _variogram_summary(models.linear),
            "radial_residual": _variogram_summary(models.radial),
            "indicator": {f"threshold_{t:g}": _variogram_summary(f) for t, f in indicator_fits.items()},
        },
        "cross_validation_5fold": metrics_as_dict(cv),
        "cross_validation_loocv": metrics_as_dict(loo),
        "high_risk_areas_km2": {
            "ik_p_gt_0.5": {f"{t:g}": v for t, v in areas.items()},
            "ik_p_gt_0.9": {f"{t:g}": v for t, v in areas_90.items()},
            "ked_hard_threshold": {f"{t:g}": v for t, v in hard_areas.items()},
            "study_area": float(np.sum(mask) * cell_area),
        },
        "rbf_share_le_0.1": rbf_negative_share,
        "design": {
            "validation": "5 折：每折重新估计漂移与变异函数（随机种子 42）；LOOCV：固定全样本模型，逐点剔除",
            "grid": f"{config.grid_size}×{config.grid_size}，0.667 km 分辨率，60 km 圆形掩膜",
            "kriging": "OK/UK/KED 于 log(1+z) 尺度求解并对数正态反变换；UK 漂移 1+x+y；KED 漂移 1+ln r；IK 阈值 1 与 15 Ci/km²",
            "idw": "全局、幂指数 2",
            "rbf": "薄板样条，平滑 0.01，原始尺度",
            "units": "浓度 Ci/km²；距离 km；1 Ci/km²=37,000 Bq/m²",
        },
        "sources": {
            "dataset_doi": "10.5285/a408ac9d-763e-4f4c-ba72-73bc2d1f596d",
            "paper_doi": "10.5194/essd-12-1861-2020",
            "zip_sha256": "313a58fa1b7e7e784d78162093472611a8e0ab5b22aa36bc80690787e6910fe6",
            "csv_sha256": "2e6ccd1df54a33ac5ea7e3474393802569a2f9ba2a07d01e37a241b967e1d873",
        },
    }
    with config.summary_path.open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)
    LOGGER.info("全部分析完成：%s", config.summary_path)


if __name__ == "__main__":
    run()
