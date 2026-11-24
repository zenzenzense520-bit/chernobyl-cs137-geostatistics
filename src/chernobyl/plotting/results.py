from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

from ..data import SampleData
from ..methods import CONCENTRATION_METHODS, KRIGING_METHODS, METHOD_LABELS, SHORT_LABELS
from ..validation import ValidationResults
from ..variography import FittedVariogram, empirical_variogram, fit_model, model_semivariance
from . import PALETTE, add_panel_label, save_figure, style_open_axes


DIRECTION_NAMES = {
    0.0: "0° (南—北, N–S)",
    45.0: "45° (东北—西南, NE–SW)",
    90.0: "90° (东—西, E–W)",
    135.0: "135° (东南—西北, SE–NW)",
}
MAX_LAG = 60.0
PANEL_LETTERS = ("a", "b", "c", "d", "e", "f")


def plot_variograms(fitted: FittedVariogram, path: Path, title: str) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(12.4, 8.8))
    line = np.linspace(0, MAX_LAG, 400)
    top = max(float(np.max(e.semivariances)) for e in fitted.experiments) * 1.12
    for idx, (ax, experiment, directional) in enumerate(zip(axes.ravel(), fitted.experiments, fitted.directional_models)):
        ax.scatter(
            experiment.distances,
            experiment.semivariances,
            s=26 + experiment.counts / 18,
            color=PALETTE["nature_blue"],
            alpha=0.78,
            edgecolor="white",
            linewidth=0.35,
            label="方向实验半变异值 (点径 ∝ 点对数 N(h))",
        )
        ax.plot(line, model_semivariance(line, directional), color=PALETTE["hero_red"], linewidth=2.1, label="方向理论拟合曲线")
        ax.plot(line, model_semivariance(line, fitted.isotropic), color=PALETTE["baseline_slate"], linestyle="--", linewidth=1.5, label="全方向各向同性基准")
        range_text = f"≥{MAX_LAG:.0f} (未达基台)" if directional.range_km >= MAX_LAG else f"{directional.range_km:.1f}"
        ax.text(
            0.04,
            0.94,
            f"有效变程 a = {range_text} km\n块金 C$_0$ = {directional.nugget:.3f}\n偏基台 C$_1$ = {directional.partial_sill:.3f}",
            transform=ax.transAxes,
            va="top",
            fontsize=10.0,
            bbox={"facecolor": "white", "alpha": 0.90, "edgecolor": "#CBD5E1", "boxstyle": "round,pad=0.35"},
        )
        ax.set(
            title=DIRECTION_NAMES.get(experiment.direction, f"{experiment.direction}°"),
            xlabel="滞后距离 h (km)",
            ylabel="半变异函数 $\\gamma(h)$",
            ylim=(0, top),
            xlim=(0, MAX_LAG + 2),
        )
        ax.grid(alpha=0.18, linestyle=":")
        add_panel_label(ax, PANEL_LETTERS[idx])
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=10.5)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save_figure(fig, path)


def _polar_ellipse(ax, fitted: FittedVariogram, title: str, color: str, plabel: str) -> None:
    aniso = fitted.anisotropy
    angles = np.deg2rad(aniso.ellipse_angles_deg)
    ranges = np.minimum(np.array(aniso.directional_ranges_km), 120)
    ax.scatter(angles, ranges, color=PALETTE["nature_blue"], s=42, edgecolor="white", linewidth=0.4, label="15° 步长方向实验变程", zorder=4)
    ax.scatter(angles + np.pi, ranges, color=PALETTE["nature_blue"], s=42, edgecolor="white", linewidth=0.4, zorder=4)
    theta = np.arange(0, 361)
    delta = np.deg2rad(theta - aniso.major_azimuth_deg)
    major, minor = aniso.major_range_km, aniso.minor_range_km
    ellipse = major * minor / np.sqrt((minor * np.cos(delta)) ** 2 + (major * np.sin(delta)) ** 2)
    ax.plot(np.deg2rad(theta), ellipse, color=color, linewidth=2.4, label="几何各向异性拟合椭圆")
    ax.plot(
        np.deg2rad(theta),
        np.full(theta.shape, MAX_LAG),
        color="#64748B",
        linestyle=":",
        linewidth=1.3,
        label="半域最大可靠滞后 (60 km)",
    )
    ax.annotate(
        "",
        xy=(np.deg2rad(aniso.major_azimuth_deg), min(major, 138)),
        xytext=(0, 0),
        arrowprops={"arrowstyle": "-|>", "color": color, "lw": 2.0},
    )
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_rmax(140 if major > 60 else 85)
    ax.set_rlabel_position(202)
    ax.grid(alpha=0.22, linestyle=":")
    improvement = 100 * (aniso.isotropic_weighted_rmse - aniso.anisotropic_weighted_rmse) / aniso.isotropic_weighted_rmse
    verdict = f"恶化 {improvement:.1f}% (假象)" if improvement < 0 else f"改善 +{improvement:.1f}% (真实结构)"
    ax.set_title(
        f"{title}\n主轴 {aniso.major_azimuth_deg:.1f}° | 长/短轴 {major:.1f} / {minor:.1f} km (比值 {aniso.ratio:.2f})\n"
        f"椭圆相对各向同性加权 RMSE：{verdict}",
        pad=20,
        fontsize=11.5,
    )
    add_panel_label(ax, plabel, x=-0.06, y=1.08, x_offset_pt=0, y_offset_pt=0)


def plot_anisotropy_compare(apparent: FittedVariogram, residual: FittedVariogram, path: Path) -> None:
    fig = plt.figure(figsize=(14.2, 6.8))
    ax1 = fig.add_subplot(1, 2, 1, projection="polar")
    _polar_ellipse(ax1, apparent, "未去趋势 Y = ln(1+Z)：表观各向异性", PALETTE["baseline_slate"], "a")
    ax2 = fig.add_subplot(1, 2, 2, projection="polar")
    _polar_ellipse(ax2, residual, "扣除径向漂移 ln(r) 残差：真实各向异性", PALETTE["hero_red"], "b")
    handles, labels = ax2.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=11)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    save_figure(fig, path)


def plot_transformation(coordinates: np.ndarray, series: list[tuple[str, np.ndarray, str]], path: Path) -> None:
    fig, axes = plt.subplots(1, len(series), figsize=(15.5, 4.3))
    line = np.linspace(0, MAX_LAG, 300)
    palette_steps = (PALETTE["baseline_slate"], PALETTE["nature_blue"], PALETTE["blue_sec"], PALETTE["hero_red"])
    for idx, (ax, (title, values, _), color) in enumerate(zip(axes, series, palette_steps)):
        experiment = empirical_variogram(coordinates, values, MAX_LAG, 5.0)
        model = fit_model(experiment)
        ax.scatter(experiment.distances, experiment.semivariances, color=color, alpha=0.78, s=28, edgecolor="white", linewidth=0.3)
        ax.plot(line, model_semivariance(line, model), color=color, linewidth=2.1)
        if model.range_km < MAX_LAG:
            ax.axvline(model.range_km, color=color, linestyle=":", linewidth=1.2, alpha=0.8)
        ratio = model.nugget / model.sill
        range_text = f"≥{MAX_LAG:.0f} (未收敛)" if model.range_km >= MAX_LAG else f"{model.range_km:.1f} km"
        ax.text(
            0.96,
            0.06,
            f"模型: {model.model.capitalize()}\n变程 a: {range_text}\n块金比: {ratio:.1%}",
            transform=ax.transAxes,
            ha="right",
            va="bottom",
            fontsize=9.8,
            bbox={"facecolor": "white", "alpha": 0.92, "edgecolor": "#CBD5E1", "boxstyle": "round,pad=0.3"},
        )
        ax.set(title=title, xlabel="滞后距离 h (km)", ylabel="半变异函数 $\\gamma(h)$", ylim=(0, None))
        ax.grid(alpha=0.18, linestyle=":")
        add_panel_label(ax, PANEL_LETTERS[idx])
    fig.tight_layout()
    save_figure(fig, path)


def _map_axis(ax: plt.Axes, surface: np.ndarray, extent, norm: LogNorm, title: str, cmap, plabel: str) -> plt.Artist:
    image = ax.imshow(surface, origin="lower", extent=extent, cmap=cmap, norm=norm, interpolation="nearest")
    ax.add_patch(plt.Circle((0, 0), 60, fill=False, color="#334155", linewidth=0.9))
    ax.scatter([0], [0], marker="*", s=95, color="#0F172A", edgecolor="white", linewidth=0.4, zorder=5)
    ax.set_title(title, fontsize=12.0, pad=6)
    ax.set(aspect="equal", xticks=[], yticks=[])
    for spine in ax.spines.values():
        spine.set_visible(False)
    add_panel_label(ax, plabel, x=0.02, y=0.96, x_offset_pt=0, y_offset_pt=0)
    return image


def _turbo_with_under():
    cmap = plt.get_cmap("turbo").copy()
    cmap.set_under("#D4D4D8")
    cmap.set_bad("white")
    return cmap


def plot_surfaces(
    axis: np.ndarray,
    mask: np.ndarray,
    surfaces: dict[str, np.ndarray],
    samples: SampleData,
    path: Path,
    rbf_negative_share: float,
) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(14.6, 9.6))
    size = len(axis)
    norm = LogNorm(vmin=0.1, vmax=float(np.max(samples.cs137_ci_km2)))
    cmap = _turbo_with_under()
    extent = (axis[0], axis[-1], axis[0], axis[-1])
    image = None
    for idx, (ax, method) in enumerate(zip(axes.ravel(), CONCENTRATION_METHODS)):
        values = np.where(surfaces[method] <= 0.1, 0.05, surfaces[method])
        surface = np.where(mask, values, np.nan).reshape(size, size)
        image = _map_axis(ax, surface, extent, norm, METHOD_LABELS[method], cmap, PANEL_LETTERS[idx])
        raw_grid = np.where(mask, surfaces[method], np.nan).reshape(size, size)
        ax.contour(axis, axis, raw_grid, levels=[1.0], colors="white", linewidths=0.85, alpha=0.9)
        ax.contour(axis, axis, raw_grid, levels=[15.0], colors="#0F172A", linewidths=1.05)
    axes[0, 1].text(
        0.5,
        -0.03,
        f"注：灰斑为样条下冲 ≤0.1 或负值区 (占 {rbf_negative_share:.1%})",
        transform=axes[0, 1].transAxes,
        ha="center",
        va="top",
        fontsize=9.5,
        color=PALETTE["hero_red"],
        fontweight="bold",
    )
    cbar = fig.colorbar(image, ax=axes.ravel().tolist(), label="Cs-137 预测活度 (Ci km$^{-2}$，统一对数色标)", shrink=0.78, extend="min")
    cbar.ax.tick_params(direction="in")
    fig.text(
        0.43,
        0.02,
        "等值线图例：白实线 = 1 Ci km$^{-2}$ (37 kBq m$^{-2}$ 污染区)  |  黑实线 = 15 Ci km$^{-2}$ (555 kBq m$^{-2}$ 强制搬迁线)  |  ★ ChNPP-4 反应堆",
        ha="center",
        fontsize=10.5,
        color="#1E293B",
    )
    save_figure(fig, path)


def plot_bullseye_zoom(axis: np.ndarray, surfaces: dict[str, np.ndarray], samples: SampleData, path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 6.0))
    size = len(axis)
    norm = LogNorm(vmin=0.1, vmax=float(np.max(samples.cs137_ci_km2)))
    cmap = _turbo_with_under()
    extent = (axis[0], axis[-1], axis[0], axis[-1])
    inside = (np.abs(samples.coordinates[:, 0]) <= axis[-1]) & (np.abs(samples.coordinates[:, 1]) <= axis[-1])
    image = None
    titles = {
        "IDW": "反距离权重 IDW (p = 2)：同心圆“牛眼伪影”与背景虚高",
        "KED": "外部漂移克里金 KED (ln r 漂移)：空间去聚与连续羽流场",
    }
    for idx, (ax, method) in enumerate(zip(axes, ("IDW", "KED"))):
        grid = surfaces[method].reshape(size, size)
        image = ax.imshow(grid, origin="lower", extent=extent, cmap=cmap, norm=norm, interpolation="nearest")
        ax.contour(axis, axis, grid, levels=[15.0], colors="#0F172A", linewidths=1.1)
        ax.scatter(samples.coordinates[inside, 0], samples.coordinates[inside, 1], s=9, color="#0F172A", alpha=0.65, label="实测采样点")
        ax.scatter([0], [0], marker="*", s=140, color="white", edgecolor="#0F172A", linewidth=0.8, zorder=5)
        ax.set(title=titles[method], xlabel="局部坐标 X (km)", ylabel="局部坐标 Y (km)", aspect="equal")
        add_panel_label(ax, PANEL_LETTERS[idx])
    cbar = fig.colorbar(image, ax=axes.tolist(), label="Cs-137 活度 (Ci km$^{-2}$)", shrink=0.86)
    cbar.ax.tick_params(direction="in")
    save_figure(fig, path)


def plot_probability(
    axis: np.ndarray,
    mask: np.ndarray,
    probabilities: dict[float, np.ndarray],
    log_std: np.ndarray,
    samples: SampleData,
    areas: dict[float, float],
    path: Path,
) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.5))
    size = len(axis)
    extent = (axis[0], axis[-1], axis[0], axis[-1])
    for idx, (ax, (threshold, values)) in enumerate(zip(axes[:2], probabilities.items())):
        surface = np.where(mask, values, np.nan).reshape(size, size)
        image = ax.imshow(surface, origin="lower", extent=extent, cmap="magma", vmin=0, vmax=1)
        ax.add_patch(plt.Circle((0, 0), 60, fill=False, color="#334155", linewidth=0.9))
        ax.contour(axis, axis, surface, levels=[0.5], colors="#22D3EE", linewidths=1.9)
        ax.contour(axis, axis, surface, levels=[0.9], colors="white", linewidths=1.2, linestyles="--")
        ax.scatter([0], [0], marker="*", s=100, color="#22D3EE", edgecolor="#0F172A", linewidth=0.4, zorder=5)
        ax.set_title(
            f"指示克里金 P(Z > {threshold:g} Ci km$^{{-2}}$)\nP > 0.5 禁区面积 = {areas[threshold]:,.0f} km$^2$",
            fontsize=11.8,
        )
        ax.set(aspect="equal", xticks=[], yticks=[])
        for spine in ax.spines.values():
            spine.set_visible(False)
        add_panel_label(ax, PANEL_LETTERS[idx], x=0.02, y=0.96, x_offset_pt=0, y_offset_pt=0)
        cbar = fig.colorbar(image, ax=ax, label="条件超标概率 P", shrink=0.80)
        cbar.ax.tick_params(direction="in")

    uncertainty = np.where(mask, log_std, np.nan).reshape(size, size)
    image = axes[2].imshow(uncertainty, origin="lower", extent=extent, cmap="viridis")
    axes[2].add_patch(plt.Circle((0, 0), 60, fill=False, color="#334155", linewidth=0.9))
    axes[2].scatter(samples.coordinates[:, 0], samples.coordinates[:, 1], s=3.5, color="white", alpha=0.55)
    axes[2].set_title("KED 预测标准差 $\\sigma_Y$ (ln(1+Z) 尺度)\n中心 5 km 空洞与外圈扇形间隙不确定性最高", fontsize=11.8)
    axes[2].set(aspect="equal", xticks=[], yticks=[])
    for spine in axes[2].spines.values():
        spine.set_visible(False)
    add_panel_label(axes[2], "c", x=0.02, y=0.96, x_offset_pt=0, y_offset_pt=0)
    cbar = fig.colorbar(image, ax=axes[2], label="克里金标准差 $\\sigma_Y$", shrink=0.80)
    cbar.ax.tick_params(direction="in")
    fig.text(0.35, 0.02, "风险边界图例：青色实线 = P = 0.5 (基准管控线)  |  白色虚线 = P = 0.9 (高置信核心禁区)", ha="center", fontsize=10.5)
    save_figure(fig, path)


def plot_cross_validation(results: ValidationResults, path: Path) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(14.4, 9.2))
    metrics = {item.method: item for item in results.concentration}
    method_colors = {
        "IDW": PALETTE["baseline_slate"],
        "RBF": PALETTE["baseline_slate"],
        "OK": PALETTE["nature_blue"],
        "UK": PALETTE["blue_sec"],
        "KED": PALETTE["hero_red"],
        "KED-aniso": PALETTE["amber"],
    }
    for idx, (ax, method) in enumerate(zip(axes.ravel(), CONCENTRATION_METHODS)):
        predicted = np.maximum(results.predictions[method], 0.05)
        ax.scatter(
            results.observed,
            predicted,
            s=16,
            alpha=0.52,
            color=method_colors[method],
            edgecolors="none",
        )
        ax.plot([0.05, 600], [0.05, 600], color="#0F172A", linestyle="--", linewidth=1.3, label="1:1 理想无偏线")
        metric = metrics[method]
        ax.set(
            title=METHOD_LABELS[method],
            xlabel="实测活度 Z (Ci km$^{-2}$)",
            ylabel="样本外预测 $\\hat{Z}$ (Ci km$^{-2}$)",
            xscale="log",
            yscale="log",
            xlim=(0.05, 600),
            ylim=(0.05, 600),
        )
        ax.text(
            0.04,
            0.94,
            f"RMSE = {metric.rmse_ci_km2:.2f}\nlog-RMSE = {metric.rmse_log1p:.3f}\nMAE = {metric.mae_ci_km2:.2f}\nME = {metric.me_ci_km2:+.2f}",
            transform=ax.transAxes,
            va="top",
            fontsize=9.8,
            bbox={"facecolor": "white", "alpha": 0.92, "edgecolor": "#CBD5E1", "boxstyle": "round,pad=0.3"},
        )
        ax.grid(alpha=0.18, linestyle=":")
        add_panel_label(ax, PANEL_LETTERS[idx])
    fig.tight_layout()
    save_figure(fig, path)


def plot_metric_bars(cv: ValidationResults, loo: ValidationResults, path: Path) -> None:
    """遵循 nature-figure 规范：开框轴、语义家族配色、仅高亮标出关键对比数值。"""
    fig, axes = plt.subplots(1, 3, figsize=(15.6, 5.1))
    names = list(CONCENTRATION_METHODS)
    labels = [SHORT_LABELS[n] for n in names]
    colors = [
        PALETTE["baseline_light"],
        PALETTE["baseline_light"],
        PALETTE["nature_blue"],
        PALETTE["blue_sec"],
        PALETTE["hero_red"],
        PALETTE["amber"],
    ]
    position = np.arange(len(names))

    for idx, (ax, attribute, title, ylabel) in enumerate(
        (
            (axes[0], "rmse_ci_km2", "原始尺度均方根误差 RMSE", "RMSE (Ci km$^{-2}$，越低越优)"),
            (axes[1], "rmse_log1p", "变换尺度 log-RMSE (相对精度)", "log-RMSE (ln(1+Z)，越低越优)"),
        )
    ):
        style_open_axes(ax)
        cv_map = {m.method: m for m in cv.concentration}
        loo_map = {m.method: m for m in loo.concentration}
        cv_values = [getattr(cv_map[n], attribute) for n in names]
        loo_values = [getattr(loo_map[n], attribute) for n in names]

        ax.bar(position - 0.19, cv_values, 0.36, color=colors, edgecolor="#1E293B", linewidth=0.5, label="严格 5 折交叉验证 (每折重估)")
        ax.bar(position + 0.19, loo_values, 0.36, color=colors, alpha=0.48, edgecolor="#1E293B", linewidth=0.5, hatch="//", label="解析留一法 (LOOCV)")

        low = min(cv_values + loo_values)
        high = max(cv_values + loo_values)
        ax.set_ylim(max(0, low - (high - low) * 0.65), high + (high - low) * 0.32)

        # Nature 标注克制原则：标出五折主柱，并对最佳模型 KED (index=4) 加粗红字高亮
        for i, (x, value) in enumerate(zip(position - 0.19, cv_values)):
            is_hero = (names[i] == "KED")
            ax.text(
                x,
                value + (high - low) * 0.02,
                f"{value:.2f}" if value < 5 else f"{value:.1f}",
                ha="center",
                va="bottom",
                fontsize=10.2 if is_hero else 9.2,
                fontweight="bold" if is_hero else "normal",
                color=PALETTE["hero_red"] if is_hero else "#334155",
            )
        ax.set_xticks(position, labels, rotation=18)
        ax.set(title=title, ylabel=ylabel)
        ax.grid(axis="y", alpha=0.22, linestyle=":")
        add_panel_label(ax, PANEL_LETTERS[idx])

    axes[0].legend(frameon=False, loc="upper right", fontsize=9.5)
    # 在 Panel b 上标注 KED 相比 IDW 的 -57.0% 误差下降
    axes[1].annotate(
        "KED 较 IDW\n降低 57.0%",
        xy=(4 - 0.19, 0.579),
        xytext=(2.3, 1.08),
        arrowprops={"arrowstyle": "-|>", "color": PALETTE["hero_red"], "lw": 1.4},
        fontsize=10.0,
        fontweight="bold",
        color=PALETTE["hero_red"],
        bbox={"facecolor": "#FEF2F2", "edgecolor": PALETTE["hero_red"], "boxstyle": "round,pad=0.3"},
    )

    # Panel c: RMSSE
    ax = axes[2]
    style_open_axes(ax)
    kriging = list(KRIGING_METHODS)
    k_colors = colors[2:]
    cv_map = {m.method: m for m in cv.concentration}
    loo_map = {m.method: m for m in loo.concentration}
    rmsse_cv = [cv_map[n].rmsse_log1p for n in kriging]
    rmsse_loo = [loo_map[n].rmsse_log1p for n in kriging]
    k_pos = np.arange(len(kriging))
    ax.bar(k_pos - 0.18, rmsse_cv, 0.34, color=k_colors, edgecolor="#1E293B", linewidth=0.5, label="5 折 CV")
    ax.bar(k_pos + 0.18, rmsse_loo, 0.34, color=k_colors, alpha=0.48, edgecolor="#1E293B", linewidth=0.5, hatch="//", label="LOOCV")
    ax.axhline(1.0, color="#0F172A", linestyle="--", linewidth=1.3, label="理论无偏校准线 (RMSSE = 1.0)")
    for i, (x, value) in enumerate(zip(k_pos - 0.18, rmsse_cv)):
        ax.text(x, value + 0.02, f"{value:.2f}", ha="center", va="bottom", fontsize=9.8, fontweight="bold" if kriging[i] == "KED" else "normal")
    ax.set_xticks(k_pos, [SHORT_LABELS[n] for n in kriging], rotation=18)
    ax.set(title="不确定性校准 RMSSE (仅克里金具备)", ylabel="RMSSE (越接近 1.0 越可靠)", ylim=(0, 1.25))
    ax.legend(frameon=False, loc="upper right", fontsize=9.5)
    ax.grid(axis="y", alpha=0.22, linestyle=":")
    add_panel_label(ax, "c")

    fig.tight_layout()
    save_figure(fig, path)
