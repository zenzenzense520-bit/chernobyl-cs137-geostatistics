from __future__ import annotations

from dataclasses import dataclass
import logging

import numpy as np

from .variography import FittedVariogram, covariance


LOGGER = logging.getLogger(__name__)

MIN_SOURCE_DISTANCE_KM = 5.0


@dataclass(frozen=True)
class KrigingPrediction:
    mean: np.ndarray
    variance: np.ndarray


def _solve(matrix: np.ndarray, right: np.ndarray) -> np.ndarray:
    try:
        return np.linalg.solve(matrix, right)
    except np.linalg.LinAlgError:
        LOGGER.warning("克里金矩阵病态，改用最小二乘求解")
        return np.linalg.lstsq(matrix, right, rcond=1e-10)[0]


def drift_matrix(coordinates: np.ndarray, kind: str = "ordinary") -> np.ndarray:
    """漂移项。

    ordinary：常数均值（普通克里金）；
    linear：1 + x + y（泛克里金，一阶趋势）；
    radial：1 + ln(离源距离)（外部漂移克里金，物理衰减漂移；距离下限 5 km，即最内圈采样半径）。
    """
    ones = np.ones((len(coordinates), 1))
    if kind == "ordinary":
        return ones
    if kind == "linear":
        return np.column_stack((ones, coordinates / 60.0))
    if kind == "radial":
        distance = np.maximum(np.linalg.norm(coordinates, axis=1), MIN_SOURCE_DISTANCE_KM)
        return np.column_stack((ones, np.log(distance)))
    raise ValueError(f"未知漂移类型: {kind}")


def drift_fit(coordinates: np.ndarray, values: np.ndarray, kind: str) -> tuple[np.ndarray, np.ndarray]:
    """最小二乘估计漂移系数，返回 (系数, 残差)。"""
    design = drift_matrix(coordinates, kind)
    coefficients = np.linalg.lstsq(design, values, rcond=None)[0]
    return coefficients, values - design @ coefficients


def krige(
    train_coordinates: np.ndarray,
    train_values: np.ndarray,
    target_coordinates: np.ndarray,
    fitted: FittedVariogram,
    anisotropic: bool = True,
    drift: str = "ordinary",
    chunk_size: int = 1000,
) -> KrigingPrediction:
    """普通/泛/外部漂移克里金统一求解（拉格朗日乘子形式）。"""
    n = len(train_coordinates)
    design = drift_matrix(train_coordinates, drift)
    drift_count = design.shape[1]
    system = np.zeros((n + drift_count, n + drift_count), dtype=float)
    system[:n, :n] = covariance(train_coordinates, train_coordinates, fitted, anisotropic)
    system[:n, :n] += np.eye(n) * max(fitted.isotropic.sill * 1e-10, 1e-12)
    system[:n, n:] = design
    system[n:, :n] = design.T
    means: list[np.ndarray] = []
    variances: list[np.ndarray] = []
    for start in range(0, len(target_coordinates), chunk_size):
        target = target_coordinates[start : start + chunk_size]
        target_drift = drift_matrix(target, drift)
        cov = covariance(train_coordinates, target, fitted, anisotropic)
        right = np.vstack((cov, target_drift.T))
        solution = _solve(system, right)
        weights = solution[:n]
        multipliers = solution[n:]
        means.append(weights.T @ train_values)
        variance = fitted.isotropic.sill - np.sum(weights * cov, axis=0) - np.sum(
            multipliers * target_drift.T, axis=0
        )
        variances.append(variance)
    variance_array = np.concatenate(variances)
    if np.any(variance_array < -1e-6 * max(fitted.isotropic.sill, 1.0)):
        LOGGER.warning("出现超出数值误差范围的负克里金方差，已截断为零")
    return KrigingPrediction(np.concatenate(means), np.maximum(variance_array, 0.0))


def simple_krige(
    train_coordinates: np.ndarray,
    train_residuals: np.ndarray,
    target_coordinates: np.ndarray,
    fitted: FittedVariogram,
    anisotropic: bool = False,
    chunk_size: int = 1000,
) -> KrigingPrediction:
    """简单克里金：残差均值已知为 0，无无偏约束。"""
    system = covariance(train_coordinates, train_coordinates, fitted, anisotropic)
    system += np.eye(len(train_coordinates)) * max(fitted.isotropic.sill * 1e-10, 1e-12)
    means: list[np.ndarray] = []
    variances: list[np.ndarray] = []
    for start in range(0, len(target_coordinates), chunk_size):
        target = target_coordinates[start : start + chunk_size]
        cov = covariance(train_coordinates, target, fitted, anisotropic)
        weights = _solve(system, cov)
        means.append(weights.T @ train_residuals)
        variances.append(fitted.isotropic.sill - np.sum(weights * cov, axis=0))
    return KrigingPrediction(np.concatenate(means), np.maximum(np.concatenate(variances), 0.0))


def lognormal_back_transform(mean: np.ndarray, variance: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """将对数正态克里金结果还原为 Ci/km² 的均值与标准差。"""
    safe_variance = np.maximum(variance, 0.0)
    log_mean = np.clip(mean + 0.5 * safe_variance, -30.0, 30.0)
    prediction = np.expm1(log_mean)
    second_moment = np.exp(np.clip(2.0 * mean + safe_variance, -30.0, 30.0))
    standard_deviation = np.sqrt(np.maximum(np.expm1(safe_variance) * second_moment, 0.0))
    if not np.all(np.isfinite(prediction)) or not np.all(np.isfinite(standard_deviation)):
        raise FloatingPointError("对数正态反变换产生非有限值")
    return prediction, standard_deviation
