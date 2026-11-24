from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.transforms import ScaledTranslation

try:
    import scienceplots  # noqa: F401
    plt.style.use(["science", "no-latex"])
except Exception:
    pass


# Nature + Paul Tol 色盲安全语义调色板
PALETTE = {
    "hero_red": "#B64342",       # 核心胜出模型 KED / 关键信号
    "hero_red_light": "#E9A6A1",
    "nature_blue": "#0F4D92",    # 传统克里金 OK / 变换后主色
    "blue_sec": "#3775BA",       # 泛克里金 UK
    "teal": "#0D9488",           # Q-Q / 空间不确定性
    "amber": "#D97706",          # KED-aniso / 二阶曲线
    "violet": "#6D28D9",         # 径向衰减散点
    "baseline_slate": "#64748B", # 确定性反面基准 IDW / RBF
    "baseline_light": "#94A3B8",
    "ink": "#0F172A",
    "grid": "#CBD5E1",
}


def configure_style() -> None:
    """应用 SciencePlots (science + nature) 与中文兼容的出版级 Matplotlib 样式。"""
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "Arial Unicode MS", "Arial", "DejaVu Sans"],
        "mathtext.fontset": "stixsans",
        "axes.unicode_minus": False,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#1E293B",
        "axes.linewidth": 0.85,
        "axes.titleweight": "bold",
        "axes.titlesize": 12.5,
        "axes.labelsize": 11.5,
        "font.size": 11.0,
        "xtick.labelsize": 10.5,
        "ytick.labelsize": 10.5,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.major.size": 4.0,
        "ytick.major.size": 4.0,
        "xtick.minor.size": 2.0,
        "ytick.minor.size": 2.0,
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "xtick.minor.visible": True,
        "ytick.minor.visible": True,
        "xtick.top": True,
        "ytick.right": True,
        "legend.fontsize": 10.0,
        "legend.frameon": False,
        "lines.linewidth": 1.8,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.06,
        "savefig.facecolor": "white",
    })


def style_open_axes(ax: plt.Axes) -> None:
    """Nature 经典开框轴（去掉顶部与右侧轴脊，用于柱状图与直方图）。"""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.xaxis.set_ticks_position("bottom")
    ax.yaxis.set_ticks_position("left")


def add_panel_label(
    ax: plt.Axes,
    label: str,
    x: float = 0.0,
    y: float = 1.0,
    x_offset_pt: float = -8.0,
    y_offset_pt: float = 6.0,
    fontsize: float = 13.5,
    color: str = "#0F172A",
) -> None:
    """按 nature-figure 规范在子图左上角添加固定物理偏移的粗体面板角标 (a, b, c...)。"""
    offset = ScaledTranslation(
        x_offset_pt / 72.0,
        y_offset_pt / 72.0,
        ax.figure.dpi_scale_trans,
    )
    text_fn = getattr(ax, "text2D", ax.text)
    text_fn(
        x,
        y,
        label,
        transform=ax.transAxes + offset,
        fontsize=fontsize,
        fontweight="bold",
        fontfamily="Arial",
        color=color,
        ha="right" if x_offset_pt < 0 else "left",
        va="bottom",
        zorder=20,
    )


def save_figure(figure: plt.Figure, path: Path) -> None:
    """同时导出 300 DPI PNG 与矢量可编辑 PDF（供论文印刷与 Illustrator 排版）。"""
    import logging
    logging.getLogger("fontTools").setLevel(logging.ERROR)
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    figure.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    pdf_path = path.with_suffix(".pdf")
    try:
        figure.savefig(pdf_path, bbox_inches="tight", facecolor="white")
    except Exception:
        pass
    plt.close(figure)
