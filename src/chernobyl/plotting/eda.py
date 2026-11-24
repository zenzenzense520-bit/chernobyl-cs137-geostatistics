from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from scipy import stats

from ..data import SampleData
from . import PALETTE, add_panel_label, save_figure, style_open_axes


def plot_sampling(samples: SampleData, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.2, 7.2))
    norm = LogNorm(vmin=0.1, vmax=float(np.max(samples.cs137_ci_km2)))
    scatter = ax.scatter(
        samples.coordinates[:, 0],
        samples.coordinates[:, 1],
        c=samples.cs137_ci_km2,
        cmap="turbo",
        norm=norm,
        s=32,
        edgecolor="white",
        linewidth=0.35,
        zorder=3,
    )
    ax.add_patch(plt.Circle((0, 0), 60, fill=False, color="#1E293B", linewidth=1.2))
    ax.add_patch(plt.Circle((0, 0), 30, fill=False, color="#475569", linewidth=1.1, linestyle="--"))
    ax.text(21.5, -21.5, "30 km 隔离区边界", rotation=45, ha="center", va="center", fontsize=10.5, color="#334155")
    ax.scatter([0], [0], marker="*", s=260, color="#0F172A", label="ChNPP-4 号反应堆原点 (0, 0)", zorder=5)
    ax.plot([38, 58], [-56, -56], color="#0F172A", linewidth=2.4)
    ax.text(48, -53, "20 km", ha="center", fontsize=10.5, fontweight="bold")
    ax.annotate(
        "N",
        xy=(-56, 57),
        xytext=(-56, 43),
        arrowprops={"arrowstyle": "-|>", "lw": 1.6, "color": "#0F172A"},
        ha="center",
        fontsize=12.5,
        fontweight="bold",
    )
    ax.set(
        xlabel="局部笛卡尔坐标 X (km，向东为正)",
        ylabel="局部笛卡尔坐标 Y (km，向北为正)",
        title=f"1987 年 60 km 径向监测网 (36 方位线 × 15 距离圈, n = {len(samples.cs137_ci_km2)})",
        aspect="equal",
        xlim=(-66, 66),
        ylim=(-66, 66),
    )
    ax.grid(alpha=0.18, linestyle=":")
    ax.legend(loc="upper right", frameon=False)
    cbar = fig.colorbar(scatter, ax=ax, label="Cs-137 沉降活度 (Ci km$^{-2}$，对数色标)", shrink=0.84)
    cbar.ax.tick_params(direction="in")
    save_figure(fig, path)


def plot_sector_rose(samples: SampleData, path: Path) -> None:
    """按 10° 方位线统计 10–60 km 外圈的几何平均沉降，展示三条旋转羽流。"""
    angles = np.unique(samples.angle_degree)
    outer = samples.distance_km >= 10
    means = np.array([
        np.expm1(np.mean(samples.log_values[(samples.angle_degree == a) & outer])) for a in angles
    ])
    fig = plt.figure(figsize=(7.8, 7.2))
    ax = fig.add_subplot(projection="polar")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    colors = plt.cm.YlOrRd(np.clip(np.log10(means + 1) / np.log10(means.max() + 1), 0.18, 0.96))
    ax.bar(np.deg2rad(angles), means, width=np.deg2rad(8.8), color=colors, edgecolor="#7F1D1D", linewidth=0.55)
    top = np.argsort(means)[-3:]
    for index in top:
        ax.text(
            np.deg2rad(angles[index]),
            means[index] * 1.09,
            f"{angles[index]:.0f}°\n({means[index]:.1f})",
            ha="center",
            fontsize=10.0,
            fontweight="bold",
            color="#7F1D1D",
        )
    ax.set_title("各 10° 扇区 Cs-137 几何均值 (10–60 km, Ci km$^{-2}$)\n西北 (330°–340°)、正北 (10°) 与西向 (270°) 三条主羽流", pad=22)
    ax.set_rlabel_position(135)
    ax.grid(alpha=0.25, linestyle=":")
    save_figure(fig, path)


def plot_eda(samples: SampleData, path: Path) -> None:
    values = samples.cs137_ci_km2
    log_values = samples.log_values
    fig, axes = plt.subplots(2, 2, figsize=(12.2, 8.4))

    # Panel a: 原始值直方图
    ax = axes[0, 0]
    style_open_axes(ax)
    ax.hist(values, bins=38, color=PALETTE["hero_red"], alpha=0.85, edgecolor="white", linewidth=0.4)
    ax.axvline(np.mean(values), color="#0F172A", linestyle="--", linewidth=1.4, label=f"算术均值 = {np.mean(values):.1f}")
    ax.axvline(np.median(values), color=PALETTE["nature_blue"], linestyle="-", linewidth=1.5, label=f"中位数 = {np.median(values):.1f}")
    ax.legend(frameon=False, loc="upper right")
    ax.set(
        title=f"原始浓度 Z(s)：偏度 = {stats.skew(values, bias=False):.2f}，峰度 = {stats.kurtosis(values, bias=False):.1f}",
        xlabel="Cs-137 活度 Z (Ci km$^{-2}$)",
        ylabel="样点频数 (n = 488)",
    )
    add_panel_label(ax, "a")

    # Panel b: 对数变换后直方图
    ax = axes[0, 1]
    style_open_axes(ax)
    ax.hist(log_values, bins=28, color=PALETTE["nature_blue"], alpha=0.85, edgecolor="white", linewidth=0.4)
    ax.axvline(np.mean(log_values), color="#0F172A", linestyle="--", linewidth=1.4, label=f"均值 = {np.mean(log_values):.2f}")
    ax.axvline(np.median(log_values), color=PALETTE["hero_red"], linestyle="-", linewidth=1.5, label=f"中位数 = {np.median(log_values):.2f}")
    ax.legend(frameon=False, loc="upper right")
    ax.set(
        title=f"变换变量 Y = ln(1+Z)：偏度 = {stats.skew(log_values, bias=False):.2f} (下降 91%)",
        xlabel="Y = ln(1 + Cs-137)",
        ylabel="样点频数 (n = 488)",
    )
    add_panel_label(ax, "b")

    # Panel c & d: 正态 Q-Q 图
    for ax, data, title, label, col in (
        (axes[1, 0], values, "原始浓度 Z(s) 正态 Q–Q 诊断图", "c", PALETTE["hero_red"]),
        (axes[1, 1], log_values, "变换变量 Y = ln(1+Z) 正态 Q–Q 诊断图", "d", PALETTE["teal"]),
    ):
        theoretical, ordered = stats.probplot(data, dist="norm", fit=False)
        ax.scatter(theoretical, ordered, s=16, alpha=0.68, color=col, edgecolors="none")
        slope, intercept = np.polyfit(theoretical, ordered, 1)
        line_x = np.array([np.min(theoretical), np.max(theoretical)])
        ax.plot(line_x, slope * line_x + intercept, color="#0F172A", linewidth=1.5, linestyle="--", label="理论正态参考线")
        ax.set(title=title, xlabel="标准正态理论分位数", ylabel="样本分位数")
        ax.legend(loc="upper left", frameon=False)
        ax.grid(alpha=0.18, linestyle=":")
        add_panel_label(ax, label)

    fig.tight_layout()
    save_figure(fig, path)


def plot_trend(samples: SampleData, path: Path) -> None:
    x, y = samples.coordinates.T
    z = samples.log_values
    fig = plt.figure(figsize=(13.2, 9.2))

    # Panel a: 3D 趋势投影
    ax3d = fig.add_subplot(2, 2, 1, projection="3d")
    scatter = ax3d.scatter(x, y, z, c=z, cmap="viridis", s=14, alpha=0.82)
    ax3d.set(title="三维空间趋势场 Y = ln(1+Z)", xlabel="X (km)", ylabel="Y (km)", zlabel="ln(1+Z)")
    ax3d.view_init(elev=26, azim=-58)
    add_panel_label(ax3d, "a", x=0.02, y=0.95, x_offset_pt=0, y_offset_pt=0)

    # Panel b & c: X / Y 投影
    for index, (coordinate, axis_name, color, plabel) in enumerate(
        ((x, "东西向 X", PALETTE["nature_blue"], "b"), (y, "南北向 Y", PALETTE["hero_red"], "c")),
        start=2,
    ):
        ax = fig.add_subplot(2, 2, index)
        ax.scatter(coordinate, z, s=13, alpha=0.35, color=color, edgecolors="none")
        line = np.linspace(-60, 60, 200)
        for degree, style, line_color in ((1, "-", "#0F172A"), (2, "--", PALETTE["amber"])):
            coefficients = np.polyfit(coordinate, z, degree)
            ax.plot(line, np.polyval(coefficients, line), style, color=line_color, linewidth=2.0, label=f"{degree} 阶多项式拟合")
        ax.set(title=f"{axis_name} 轴正交投影趋势 (一阶平面 R$^2$ = 0.168)", xlabel=f"{axis_name} 坐标 (km)", ylabel="Y = ln(1+Cs-137)")
        ax.grid(alpha=0.18, linestyle=":")
        ax.legend(frameon=False, loc="upper right")
        add_panel_label(ax, plabel)

    # Panel d: 离源距离衰减物理漂移
    ax = fig.add_subplot(2, 2, 4)
    r = samples.distance_km
    ax.scatter(r, z, s=14, alpha=0.36, color=PALETTE["violet"], edgecolors="none", label="实测样点 (n = 488)")
    reg = stats.linregress(np.log(r), z)
    line = np.linspace(5, 60, 200)
    pred = reg.intercept + reg.slope * np.log(line)
    ax.plot(
        line,
        pred,
        color=PALETTE["hero_red"],
        linewidth=2.3,
        label=f"Y = {reg.intercept:.2f} {reg.slope:+.2f}·ln r (R$^2$ = {reg.rvalue**2:.3f}, p < 10$^{{-47}}$)",
    )
    ax.set(
        xscale="log",
        title="离源径向距离幂律衰减：物理外部漂移 (解释力翻倍)",
        xlabel="离源距离 r (km，对数坐标轴)",
        ylabel="Y = ln(1+Cs-137)",
    )
    ax.set_xticks([5, 10, 20, 40, 60], ["5", "10", "20", "40", "60"])
    ax.grid(alpha=0.18, linestyle=":")
    ax.legend(frameon=False, loc="upper right")
    add_panel_label(ax, "d")

    fig.tight_layout()
    save_figure(fig, path)
