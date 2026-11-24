from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class ProjectConfig:
    """集中管理分析参数，距离单位为 km，浓度单位为 Ci/km²。"""

    raw_csv: Path = ROOT / "data/raw/ukceh_chernobyl_1987/data/Radionuclide_deposition_60km_ChNPP.csv"
    processed_dir: Path = ROOT / "data/processed"
    figure_dir: Path = ROOT / "outputs/figures"
    table_dir: Path = ROOT / "outputs/tables"
    summary_path: Path = ROOT / "outputs/analysis_summary.json"
    bqm2_per_ci_km2: float = 37000.0
    thresholds_ci_km2: tuple[float, ...] = (1.0, 15.0)
    max_lag_km: float = 60.0
    lag_width_km: float = 5.0
    direction_tolerance_deg: float = 22.5
    directional_angles_deg: tuple[float, ...] = (0.0, 45.0, 90.0, 135.0)
    ellipse_angles_deg: tuple[float, ...] = tuple(float(a) for a in range(0, 180, 15))
    grid_size: int = 181
    grid_radius_km: float = 60.0
    cv_folds: int = 5
    random_seed: int = 42

    def ensure_directories(self) -> None:
        for path in (self.processed_dir, self.figure_dir, self.table_dir):
            path.mkdir(parents=True, exist_ok=True)


CONFIG = ProjectConfig()
