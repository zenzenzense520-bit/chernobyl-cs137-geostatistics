from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

from ..data import SampleData
from ..methods import CONCENTRATION_METHODS, KRIGING_METHODS, METHOD_LABELS, SHORT_LABELS
from ..validation import ValidationResults
from ..variography import FittedVariogram, empirical_variogram, fit_model, model_semivariance
from . import save_figure


DIRECTION_NAMES = {0.0: "0°（南—北）", 45.0: "45°（东北—西南）", 90.0: "90°（东—西）", 135.0: "135°（东南—西北）"}
MAX_LAG = 60.0


def plot_variograms(fitted: FittedVariogram, path: Path, title: str) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(13, 9.5))
    line = np.linspace(0, MAX_LAG, 400)
    top = max(float(np.max(e.semivariances)) for e in fitted.experiments) * 1.1
    for ax, experiment, directional in zip(axes.ravel(), fitted.experiments, fitted.directional_models):
        ax.scatter(experiment.distances, experiment.semivariances, s=25 + experiment.counts / 20,
                   color="#2563eb", alpha=0.75, label="方向实验值（点径∝点对数）")
        ax.plot(line, model_semivariance(line, directional), color="#dc2626", linewidth=2.2, label="方向拟合模型")
        ax.plot(line, model_semivariance(line, fitted.isotropic), color="#64748b", linestyle="--", label="各向同性模型")
        range_text = f"≥{MAX_LAG:.0f}（未达基台）" if directional.range_km >= MAX_LAG else f"{directional.range_km:.1f}"
        ax.text(0.03, 0.97, f"变程 a = {range_text} km\n块金 C0 = {directional.nugget:.3f}\n偏基台 C = {directional.partial_sill:.3f}",
                transform=ax.transAxes, va="top", fontsize=11,
                bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "#cbd5e1"})
        ax.set(title=DIRECTION_NAMES.get(experiment.direction, f"{experiment.direction}°"),
               xlabel="滞后距离 h（km）", ylabel="γ(h)", ylim=(0, top), xlim=(0, MAX_LAG + 2))
        ax.grid(alpha=0.18)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False)
    fig.suptitle(title, fontsize=16, fontweight="bold")
    fig.tight_layout(rect=(0, 0.05, 1, 0.96))
    save_figure(fig, path)


def _polar_ellipse(ax, fitted: FittedVariogram, title: str, color: str) -> None:
    aniso = fitted.anisotropy
    angles = np.deg2rad(aniso.ellipse_angles_deg)
    ranges = np.minimum(np.array(aniso.directional_ranges_km), 120)
    ax.scatter(angles, ranges, color="#2563eb", s=40, label="各方向实验变程", zorder=3)
    ax.scatter(angles + np.pi, ranges, color="#2563eb", s=40, zorder=3)
    theta = np.arange(0, 361)
    delta = np.deg2rad(theta - aniso.major_azimuth_deg)
    major, minor = aniso.major_range_km, aniso.minor_range_km
    ellipse = major * minor / np.sqrt((minor * np.cos(delta)) ** 2 + (major * np.sin(delta)) ** 2)
    ax.plot(np.deg2rad(theta), ellipse, color=color, linewidth=2.5, label="几何各向异性椭圆")
    ax.plot(np.deg2rad(theta), np.full(theta.shape, MAX_LAG), color="#94a3b8", linestyle=":", linewidth=1.2,
            label="最大可靠滞后 60 km")
    ax.annotate("", xy=(np.deg2rad(aniso.major_azimuth_deg), major), xytext=(0, 0),
                arrowprops={"arrowstyle": "->", "color": color, "lw": 2})
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_rmax(max(130, major * 1.05) if major > 60 else 80)
    ax.set_rlabel_position(200)
    improvement = 100 * (aniso.isotropic_weighted_rmse - aniso.anisotropic_weighted_rmse) / aniso.isotropic_weighted_rmse
    ax.set_title(f"{title}\n主轴 {aniso.major_azimuth_deg:.0f}°  主/次变程 {major:.0f}/{minor:.0f} km  比值 {aniso.ratio:.1f}\n"
                 f"椭圆 vs 各向同性拟合误差：{improvement:+.0f}%", pad=22, fontsize=12)


def plot_anisotropy_compare(apparent: FittedVariogram, residual: FittedVariogram, path: Path) -> None:
    fig = plt.figure(figsize=(15, 7.5))
    ax1 = fig.add_subplot(1, 2, 1, projection="polar")
    _polar_ellipse(ax1, apparent, "① 直接对 log 值建模（表观）", "#64748b")
    ax2 = fig.add_subplot(1, 2, 2, projection="polar")
    _polar_ellipse(ax2, residual, "② 扣除径向衰减漂移后的残差（真实）", "#dc2626")
    handles, labels = ax2.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=12)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    save_figure(fig, path)


def plot_transformation(coordinates: np.ndarray, series: list[tuple[str, np.ndarray, str]], path: Path) -> None:
    fig, axes = plt.subplots(1, len(series), figsize=(4.4 * len(series), 4.6))
    line = np.linspace(0, MAX_LAG, 300)
    for ax, (title, values, color) in zip(axes, series):
        experiment = empirical_variogram(coordinates, values, MAX_LAG, 5.0)
        model = fit_model(experiment)
        ax.scatter(experiment.distances, experiment.semivariances, color=color, alpha=0.7)
        ax.plot(line, model_semivariance(line, model), color=color, linewidth=2)
        ratio = model.nugget / model.sill
        range_text = f"≥{MAX_LAG:.0f}" if model.range_km >= MAX_LAG else f"{model.range_km:.0f}"
        ax.text(0.97, 0.05, f"{model.model}\n变程 {range_text} km\n块金/基台 {ratio:.0%}", transform=ax.transAxes,
                ha="right", va="bottom", fontsize=11, bbox={"facecolor": "white", "edgecolor": "#cbd5e1"})
        ax.set(title=title, xlabel="h（km）", ylabel="γ(h)", ylim=(0, None))
        ax.grid(alpha=0.2)
    fig.tight_layout()
    save_figure(fig, path)


def _map_axis(ax: plt.Axes, surface: np.ndarray, extent, norm: LogNorm, title: str, cmap) -> plt.Artist:
    image = ax.imshow(surface, origin="lower", extent=extent, cmap=cmap, norm=norm, interpolation="nearest")
    ax.scatter([0], [0], marker="*", s=90, color="black", zorder=4)
    ax.set_title(title, fontsize=13)
    ax.set(aspect="equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    return image


def _turbo_with_under():
    cmap = plt.get_cmap("turbo").copy()
    cmap.set_under("#d4d4d8")
    cmap.set_bad("white")
    return cmap


def plot_surfaces(axis: np.ndarray, mask: np.ndarray, surfaces: dict[str, np.ndarray], samples: SampleData, path: Path,
                  rbf_negative_share: float) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(15, 10.5))
    size = len(axis)
    norm = LogNorm(vmin=0.1, vmax=float(np.max(samples.cs137_ci_km2)))
    cmap = _turbo_with_under()
    extent = (axis[0], axis[-1], axis[0], axis[-1])
    image = None
    for ax, method in zip(axes.ravel(), CONCENTRATION_METHODS):
        values = np.where(surfaces[method] <= 0.1, 0.05, surfaces[method])
        surface = np.where(mask, values, np.nan).reshape(size, size)
        image = _map_axis(ax, surface, extent, norm, METHOD_LABELS[method], cmap)
        for level, color in ((1, "white"), (15, "black")):
            ax.contour(axis, axis, np.where(mask, surfaces[method], np.nan).reshape(size, size), levels=[level],
                       colors=color, linewidths=0.9)
    axes[0, 1].text(0.5, -0.04, f"灰色：预测 ≤0.1 或为负（占 {rbf_negative_share:.0%}，样条过冲）", transform=axes[0, 1].transAxes,
                    ha="center", va="top", fontsize=11, color="#52525b")
    fig.colorbar(image, ax=axes.ravel().tolist(), label="Cs-137（Ci/km²，统一对数色标）", shrink=0.75, extend="min")
    fig.text(0.42, 0.04, "白线：1 Ci/km² 等值线    黑线：15 Ci/km² 等值线    ★ 核电站", ha="center", fontsize=12)
    save_figure(fig, path)


def plot_bullseye_zoom(axis: np.ndarray, surfaces: dict[str, np.ndarray], samples: SampleData, path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14, 6.6))
    size = len(axis)
    norm = LogNorm(vmin=0.1, vmax=float(np.max(samples.cs137_ci_km2)))
    cmap = _turbo_with_under()
    extent = (axis[0], axis[-1], axis[0], axis[-1])
    inside = (np.abs(samples.coordinates[:, 0]) <= axis[-1]) & (np.abs(samples.coordinates[:, 1]) <= axis[-1])
    image = None
    for ax, method in zip(axes, ("IDW", "KED")):
        image = _map_axis(ax, surfaces[method].reshape(size, size), extent, norm, METHOD_LABELS[method], cmap)
        ax.scatter(samples.coordinates[inside, 0], samples.coordinates[inside, 1], s=6, color="black", alpha=0.6)
    fig.colorbar(image, ax=axes.tolist(), label="Cs-137（Ci/km²）", shrink=0.85)
    fig.suptitle(f"局部放大（中心 ±{axis[-1]:.0f} km）：IDW 在每个样点形成“牛眼”，KED 给出连续羽流", fontsize=14,
                 fontweight="bold")
    save_figure(fig, path)


def plot_probability(axis: np.ndarray, mask: np.ndarray, probabilities: dict[float, np.ndarray],
                     log_std: np.ndarray, samples: SampleData, areas: dict[float, float], path: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    size = len(axis)
    extent = (axis[0], axis[-1], axis[0], axis[-1])
    for ax, (threshold, values) in zip(axes[:2], probabilities.items()):
        surface = np.where(mask, values, np.nan).reshape(size, size)
        image = ax.imshow(surface, origin="lower", extent=extent, cmap="magma", vmin=0, vmax=1)
        ax.contour(axis, axis, surface, levels=[0.5], colors="cyan", linewidths=2)
        ax.contour(axis, axis, surface, levels=[0.9], colors="white", linewidths=1.2, linestyles="--")
        ax.scatter([0], [0], marker="*", s=90, color="cyan")
        ax.set_title(f"P(Cs-137 > {threshold:g} Ci/km²)\nP>0.5 面积 ≈ {areas[threshold]:,.0f} km²", fontsize=13)
        ax.set(aspect="equal", xticks=[], yticks=[])
        fig.colorbar(image, ax=ax, label="超标概率", shrink=0.8)
    uncertainty = np.where(mask, log_std, np.nan).reshape(size, size)
    image = axes[2].imshow(uncertainty, origin="lower", extent=extent, cmap="viridis")
    axes[2].scatter(samples.coordinates[:, 0], samples.coordinates[:, 1], s=3, color="white", alpha=0.45)
    axes[2].set_title("KED 预测标准差（log 尺度）\n样点稀疏的外圈不确定性最大", fontsize=13)
    axes[2].set(aspect="equal", xticks=[], yticks=[])
    fig.colorbar(image, ax=axes[2], label="σ（log(1+Cs)）", shrink=0.8)
    fig.text(0.36, 0.02, "青线：P = 0.5 边界    白虚线：P = 0.9 边界", ha="center", fontsize=12)
    save_figure(fig, path)


def plot_cross_validation(results: ValidationResults, path: Path) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    metrics = {item.method: item for item in results.concentration}
    for ax, method in zip(axes.ravel(), CONCENTRATION_METHODS):
        predicted = np.maximum(results.predictions[method], 0.05)
        ax.scatter(results.observed, predicted, s=14, alpha=0.45, color="#2563eb")
        ax.plot([0.05, 600], [0.05, 600], color="#dc2626", linestyle="--")
        metric = metrics[method]
        ax.set(title=METHOD_LABELS[method], xlabel="实测（Ci/km²）", ylabel="预测（Ci/km²）", xscale="log", yscale="log",
               xlim=(0.05, 600), ylim=(0.05, 600))
        ax.text(0.04, 0.95, f"RMSE = {metric.rmse_ci_km2:.1f}\nlog-RMSE = {metric.rmse_log1p:.3f}\nME = {metric.me_ci_km2:+.2f}",
                transform=ax.transAxes, va="top", fontsize=11, bbox={"facecolor": "white", "edgecolor": "#cbd5e1"})
        ax.grid(alpha=0.18)
    fig.tight_layout()
    save_figure(fig, path)


def plot_metric_bars(cv: ValidationResults, loo: ValidationResults, path: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.6))
    names = list(CONCENTRATION_METHODS)
    labels = [SHORT_LABELS[n] for n in names]
    colors = ["#94a3b8", "#94a3b8", "#0ea5e9", "#0ea5e9", "#dc2626", "#f59e0b"]
    position = np.arange(len(names))
    for ax, attribute, title in ((axes[0], "rmse_ci_km2", "RMSE（Ci/km²，越低越好）"),
                                 (axes[1], "rmse_log1p", "log 尺度 RMSE（越低越好）")):
        cv_values = [getattr({m.method: m for m in cv.concentration}[n], attribute) for n in names]
        loo_values = [getattr({m.method: m for m in loo.concentration}[n], attribute) for n in names]
        ax.bar(position - 0.2, cv_values, 0.4, color=colors, label="5 折（每折重估模型）")
        ax.bar(position + 0.2, loo_values, 0.4, color=colors, alpha=0.45, hatch="//", label="留一法 LOOCV")
        low = min(cv_values + loo_values)
        high = max(cv_values + loo_values)
        ax.set_ylim(low - (high - low) * 0.8, high + (high - low) * 0.4)
        for x, value in zip(position - 0.2, cv_values):
            ax.text(x, value, f"{value:.2f}" if value < 5 else f"{value:.1f}", ha="center", va="bottom", fontsize=10)
        ax.set_xticks(position, labels, rotation=20)
        ax.set_title(title)
        ax.grid(axis="y", alpha=0.2)
    axes[0].legend(frameon=False, loc="upper right", fontsize=10)
    kriging = list(KRIGING_METHODS)
    rmsse = [{m.method: m for m in cv.concentration}[n].rmsse_log1p for n in kriging]
    axes[2].bar(range(len(kriging)), rmsse, color=colors[2:])
    axes[2].axhline(1.0, color="black", linestyle="--", label="理想值 1")
    for x, value in enumerate(rmsse):
        axes[2].text(x, value, f"{value:.2f}", ha="center", va="bottom", fontsize=11)
    axes[2].set_xticks(range(len(kriging)), [SHORT_LABELS[n] for n in kriging], rotation=20)
    axes[2].set(title="RMSSE（越接近 1 越好，仅克里金可计算）", ylim=(0, 1.3))
    axes[2].legend(frameon=False)
    fig.tight_layout()
    save_figure(fig, path)
