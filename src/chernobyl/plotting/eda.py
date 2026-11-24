from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from scipy import stats

from ..data import SampleData
from . import save_figure


def plot_sampling(samples: SampleData, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.5, 7.5))
    norm = LogNorm(vmin=0.1, vmax=float(np.max(samples.cs137_ci_km2)))
    scatter = ax.scatter(samples.coordinates[:, 0], samples.coordinates[:, 1], c=samples.cs137_ci_km2,
                         cmap="turbo", norm=norm, s=30, edgecolor="white", linewidth=0.25)
    ax.add_patch(plt.Circle((0, 0), 60, fill=False, color="#334155", linewidth=1.2))
    ax.add_patch(plt.Circle((0, 0), 30, fill=False, color="#334155", linewidth=1.2, linestyle="--"))
    ax.text(21.5, -21.5, "30 km 隔离区", rotation=45, ha="center", va="center", fontsize=11, color="#334155")
    ax.scatter([0], [0], marker="*", s=260, color="black", label="切尔诺贝利核电站 4 号机组", zorder=5)
    ax.plot([40, 60], [-56, -56], color="black", linewidth=2.5)
    ax.text(50, -53, "20 km", ha="center")
    ax.annotate("N", xy=(-57, 58), xytext=(-57, 44), arrowprops={"arrowstyle": "->", "lw": 1.8}, ha="center", fontsize=14)
    ax.set(xlabel="X（km，向东为正）", ylabel="Y（km，向北为正）",
           title=f"1987 年径向采样网：36 条方位线 × 15 个距离，有效样点 {len(samples.cs137_ci_km2)} 个",
           aspect="equal", xlim=(-66, 66), ylim=(-66, 66))
    ax.grid(alpha=0.15)
    ax.legend(loc="upper right", frameon=False)
    fig.colorbar(scatter, ax=ax, label="Cs-137（Ci/km²，对数色标）", shrink=0.82)
    save_figure(fig, path)


def plot_sector_rose(samples: SampleData, path: Path) -> None:
    """按 10° 方位线统计 15–60 km 外圈的几何平均沉降，展示羽流方向。"""
    angles = np.unique(samples.angle_degree)
    outer = samples.distance_km >= 10
    means = np.array([
        np.expm1(np.mean(samples.log_values[(samples.angle_degree == a) & outer])) for a in angles
    ])
    fig = plt.figure(figsize=(8, 7.5))
    ax = fig.add_subplot(projection="polar")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    colors = plt.cm.YlOrRd(np.clip(np.log10(means + 1) / np.log10(means.max() + 1), 0.15, 1))
    ax.bar(np.deg2rad(angles), means, width=np.deg2rad(9), color=colors, edgecolor="#7f1d1d", linewidth=0.5)
    top = np.argsort(means)[-3:]
    for index in top:
        ax.text(np.deg2rad(angles[index]), means[index] * 1.08, f"{angles[index]:.0f}°", ha="center", fontsize=11,
                fontweight="bold", color="#7f1d1d")
    ax.set_title("各方位线 Cs-137 几何平均值（10–60 km）\n“污染玫瑰”：西、北、南三条羽流", pad=24)
    ax.set_rlabel_position(135)
    ax.tick_params(labelsize=11)
    save_figure(fig, path)


def plot_eda(samples: SampleData, path: Path) -> None:
    values = samples.cs137_ci_km2
    log_values = samples.log_values
    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    axes[0, 0].hist(values, bins=40, color="#dc2626", alpha=0.85, edgecolor="white")
    axes[0, 0].axvline(np.mean(values), color="black", linestyle="--", label=f"均值 {np.mean(values):.1f}")
    axes[0, 0].axvline(np.median(values), color="#2563eb", linestyle="-", label=f"中位数 {np.median(values):.1f}")
    axes[0, 0].legend(frameon=False)
    axes[0, 0].set(title=f"原始值：偏度 {stats.skew(values):.2f}，强右偏", xlabel="Cs-137（Ci/km²）", ylabel="频数")
    axes[0, 1].hist(log_values, bins=30, color="#2563eb", alpha=0.85, edgecolor="white")
    axes[0, 1].set(title=f"log(1+z) 变换后：偏度 {stats.skew(log_values):.2f}", xlabel="log(1 + Cs-137)", ylabel="频数")
    for ax, data, title in ((axes[1, 0], values, "原始值正态 Q–Q 图"), (axes[1, 1], log_values, "变换后正态 Q–Q 图")):
        theoretical, ordered = stats.probplot(data, dist="norm", fit=False)
        ax.scatter(theoretical, ordered, s=18, alpha=0.7, color="#0f766e")
        slope, intercept = np.polyfit(theoretical, ordered, 1)
        line_x = np.array([np.min(theoretical), np.max(theoretical)])
        ax.plot(line_x, slope * line_x + intercept, color="#dc2626", linewidth=1.6)
        ax.set(title=title, xlabel="理论正态分位数", ylabel="样本分位数")
        ax.grid(alpha=0.15)
    fig.tight_layout()
    save_figure(fig, path)


def plot_trend(samples: SampleData, path: Path) -> None:
    x, y = samples.coordinates.T
    z = samples.log_values
    fig = plt.figure(figsize=(14, 10))
    ax3d = fig.add_subplot(2, 2, 1, projection="3d")
    scatter = ax3d.scatter(x, y, z, c=z, cmap="viridis", s=14, alpha=0.8)
    ax3d.set(title="三维趋势分析", xlabel="X（km）", ylabel="Y（km）", zlabel="log(1+Cs)")
    ax3d.view_init(elev=26, azim=-60)
    for index, (coordinate, label, color) in enumerate(((x, "东西向 X", "#2563eb"), (y, "南北向 Y", "#dc2626")), start=2):
        ax = fig.add_subplot(2, 2, index)
        ax.scatter(coordinate, z, s=12, alpha=0.35, color=color)
        line = np.linspace(-60, 60, 200)
        for degree, style, line_color in ((1, "-", "black"), (2, "--", "#f59e0b")):
            coefficients = np.polyfit(coordinate, z, degree)
            ax.plot(line, np.polyval(coefficients, line), style, color=line_color, linewidth=2, label=f"{degree} 阶多项式")
        ax.set(title=f"{label}投影", xlabel=f"{label}（km）", ylabel="log(1+Cs-137)")
        ax.grid(alpha=0.2)
        ax.legend(frameon=False)
    ax = fig.add_subplot(2, 2, 4)
    r = samples.distance_km
    ax.scatter(r, z, s=12, alpha=0.35, color="#7c3aed")
    design = np.column_stack((np.ones_like(r), np.log(r)))
    coefficients, *_ = np.linalg.lstsq(design, z, rcond=None)
    fitted = design @ coefficients
    r2 = 1 - np.sum((z - fitted) ** 2) / np.sum((z - z.mean()) ** 2)
    line = np.linspace(5, 60, 200)
    ax.plot(line, coefficients[0] + coefficients[1] * np.log(line), color="black", linewidth=2.2,
            label=f"z = {coefficients[0]:.2f} {coefficients[1]:+.2f}·ln r   R²={r2:.2f}")
    ax.set(xscale="log", title="离源距离衰减：物理漂移", xlabel="离源距离 r（km，对数轴）", ylabel="log(1+Cs-137)")
    ax.set_xticks([5, 10, 20, 40, 60], ["5", "10", "20", "40", "60"])
    ax.grid(alpha=0.2)
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout()
    save_figure(fig, path)
