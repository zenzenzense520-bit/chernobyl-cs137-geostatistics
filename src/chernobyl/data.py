from __future__ import annotations

from dataclasses import asdict, dataclass
import json

import numpy as np
import pandas as pd
from scipy import stats

from .config import CONFIG, ProjectConfig


@dataclass(frozen=True)
class SampleData:
    identifiers: np.ndarray
    coordinates: np.ndarray
    cs137_ci_km2: np.ndarray
    angle_degree: np.ndarray
    distance_km: np.ndarray

    @property
    def log_values(self) -> np.ndarray:
        return np.log1p(self.cs137_ci_km2)


@dataclass(frozen=True)
class DataAudit:
    total_rows: int
    total_columns: int
    valid_cs137: int
    missing_cs137: int
    nonnumeric_cs137: int
    duplicate_polar_coordinates: int
    minimum_ci_km2: float
    q25_ci_km2: float
    median_ci_km2: float
    mean_ci_km2: float
    q75_ci_km2: float
    maximum_ci_km2: float
    skewness: float
    log_skewness: float
    above_1_ci_km2: int
    above_15_ci_km2: int
    coordinate_system: str
    conversion: str


def load_samples(config: ProjectConfig = CONFIG) -> tuple[SampleData, DataAudit]:
    """读取官方极坐标并转换为反应堆局部平面坐标。"""
    frame = pd.read_csv(config.raw_csv, encoding="utf-8-sig")
    required = ("Identifier", "Angle_degree", "Distance_from_ChNPP_km", "Cs-137_Bqm2")
    missing_columns = [name for name in required if name not in frame.columns]
    if missing_columns:
        raise ValueError(f"缺少必要字段: {missing_columns}")

    raw_values = frame["Cs-137_Bqm2"]
    numeric_values = pd.to_numeric(raw_values, errors="coerce")
    nonnumeric = int((raw_values.notna() & numeric_values.isna()).sum())
    valid = numeric_values.notna().to_numpy()
    selected = frame.loc[valid].copy()
    values_bqm2 = numeric_values.loc[valid].to_numpy(dtype=float)
    values = values_bqm2 / config.bqm2_per_ci_km2
    if np.any(values < 0):
        raise ValueError("Cs-137 浓度出现负值，需核查原始记录")

    angle = pd.to_numeric(selected["Angle_degree"], errors="raise").to_numpy(dtype=float)
    distance = pd.to_numeric(selected["Distance_from_ChNPP_km"], errors="raise").to_numpy(dtype=float)
    radians = np.deg2rad(angle)
    x = distance * np.sin(radians)
    y = distance * np.cos(radians)
    coordinates = np.column_stack((x, y))
    duplicate_count = int(len(coordinates) - len(np.unique(np.round(coordinates, 8), axis=0)))
    log_values = np.log1p(values)
    audit = DataAudit(
        total_rows=len(frame),
        total_columns=len(frame.columns),
        valid_cs137=int(valid.sum()),
        missing_cs137=int((~valid).sum()),
        nonnumeric_cs137=nonnumeric,
        duplicate_polar_coordinates=duplicate_count,
        minimum_ci_km2=float(np.min(values)),
        q25_ci_km2=float(np.quantile(values, 0.25)),
        median_ci_km2=float(np.median(values)),
        mean_ci_km2=float(np.mean(values)),
        q75_ci_km2=float(np.quantile(values, 0.75)),
        maximum_ci_km2=float(np.max(values)),
        skewness=float(stats.skew(values, bias=False)),
        log_skewness=float(stats.skew(log_values, bias=False)),
        above_1_ci_km2=int(np.sum(values > 1.0)),
        above_15_ci_km2=int(np.sum(values > 15.0)),
        coordinate_system="ChNPP-4 局部平面坐标；x=r·sinθ，y=r·cosθ；单位 km",
        conversion="1 Ci/km² = 37,000 Bq/m²",
    )
    samples = SampleData(
        identifiers=selected["Identifier"].astype(str).to_numpy(),
        coordinates=coordinates,
        cs137_ci_km2=values,
        angle_degree=angle,
        distance_km=distance,
    )
    config.ensure_directories()
    np.savez_compressed(
        config.processed_dir / "cs137_samples.npz",
        identifiers=samples.identifiers,
        coordinates=samples.coordinates,
        cs137_ci_km2=samples.cs137_ci_km2,
        angle_degree=samples.angle_degree,
        distance_km=samples.distance_km,
    )
    with (config.table_dir / "data_audit.json").open("w", encoding="utf-8") as handle:
        json.dump(asdict(audit), handle, ensure_ascii=False, indent=2)
    return samples, audit


def linear_residuals(coordinates: np.ndarray, values: np.ndarray) -> np.ndarray:
    """以一阶多项式表示全局漂移，返回用于结构分析的残差。"""
    design = np.column_stack((np.ones(len(coordinates)), coordinates / 60.0))
    coefficients = np.linalg.lstsq(design, values, rcond=None)[0]
    return values - design @ coefficients
