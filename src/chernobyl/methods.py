from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.interpolate import RBFInterpolator

from .kriging import drift_fit, krige, lognormal_back_transform
from .variography import FittedVariogram, fit_variogram


@dataclass(frozen=True)
class SurfacePrediction:
    concentration: np.ndarray
    log_mean: np.ndarray | None = None
    log_variance: np.ndarray | None = None
    standard_error: np.ndarray | None = None


@dataclass(frozen=True)
class ModelSet:
    """各克里金方法所用的变异函数：log 原值 / 一阶残差 / 径向衰减残差。"""

    ordinary: FittedVariogram
    linear: FittedVariogram
    radial: FittedVariogram


def idw_predict(
    coordinates: np.ndarray, values: np.ndarray, targets: np.ndarray, power: float = 2.0
) -> np.ndarray:
    """全局 IDW，幂指数 2（ArcGIS 默认值）。"""
    predictions = []
    for start in range(0, len(targets), 2000):
        chunk = targets[start : start + 2000]
        distances = np.linalg.norm(chunk[:, None, :] - coordinates[None, :, :], axis=2)
        safe = np.maximum(distances, 1e-10)
        weights = safe ** (-power)
        prediction = np.sum(weights * values[None, :], axis=1) / np.sum(weights, axis=1)
        exact_i, exact_j = np.where(distances < 1e-10)
        prediction[exact_i] = values[exact_j]
        predictions.append(prediction)
    return np.concatenate(predictions)


def rbf_predict(coordinates: np.ndarray, values: np.ndarray, targets: np.ndarray) -> np.ndarray:
    """薄板样条径向基函数（原始浓度尺度，不截断，以便暴露过冲/负值）。"""
    interpolator = RBFInterpolator(coordinates, values, kernel="thin_plate_spline", smoothing=0.01)
    return interpolator(targets)


def fit_models(coordinates: np.ndarray, values: np.ndarray) -> ModelSet:
    log_values = np.log1p(values)
    ordinary = fit_variogram(coordinates, log_values)
    _, linear_residual = drift_fit(coordinates, log_values, "linear")
    _, radial_residual = drift_fit(coordinates, log_values, "radial")
    return ModelSet(
        ordinary=ordinary,
        linear=fit_variogram(coordinates, linear_residual),
        radial=fit_variogram(coordinates, radial_residual),
    )


# 方法名 -> (变异函数, 是否各向异性, 漂移类型)
KRIGING_SPECS = {
    "OK": ("ordinary", False, "ordinary"),
    "UK": ("linear", False, "linear"),
    "KED": ("radial", False, "radial"),
    "KED-aniso": ("radial", True, "radial"),
}


def predict_concentration(
    method: str,
    coordinates: np.ndarray,
    values: np.ndarray,
    targets: np.ndarray,
    models: ModelSet,
) -> SurfacePrediction:
    if method == "IDW":
        return SurfacePrediction(idw_predict(coordinates, values, targets))
    if method == "RBF":
        return SurfacePrediction(rbf_predict(coordinates, values, targets))
    if method not in KRIGING_SPECS:
        raise ValueError(f"未知浓度插值方法: {method}")
    model_name, anisotropic, drift = KRIGING_SPECS[method]
    result = krige(coordinates, np.log1p(values), targets, getattr(models, model_name), anisotropic, drift)
    concentration, standard_error = lognormal_back_transform(result.mean, result.variance)
    return SurfacePrediction(concentration, result.mean, result.variance, standard_error)


def predict_indicator(
    coordinates: np.ndarray,
    values: np.ndarray,
    targets: np.ndarray,
    threshold: float,
    fitted: FittedVariogram | None = None,
) -> tuple[np.ndarray, np.ndarray, FittedVariogram]:
    """指示克里金：I(x)=1[z>阈值]，对指示变量做普通克里金，结果即条件超标概率。"""
    indicator = (values > threshold).astype(float)
    model = fitted or fit_variogram(coordinates, indicator)
    result = krige(coordinates, indicator, targets, model, anisotropic=False)
    probability = np.clip(result.mean, 0.0, 1.0)
    return probability, result.variance, model


def make_grid(radius: float = 60.0, size: int = 181) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    axis = np.linspace(-radius, radius, size)
    x_grid, y_grid = np.meshgrid(axis, axis)
    targets = np.column_stack((x_grid.ravel(), y_grid.ravel()))
    mask = np.linalg.norm(targets, axis=1) <= radius
    return axis, x_grid, y_grid, mask


CONCENTRATION_METHODS = ("IDW", "RBF", "OK", "UK", "KED", "KED-aniso")
KRIGING_METHODS = ("OK", "UK", "KED", "KED-aniso")
METHOD_LABELS = {
    "IDW": "反距离权重 IDW",
    "RBF": "径向基函数 RBF（薄板样条）",
    "OK": "普通克里金 OK",
    "UK": "泛克里金 UK（一阶漂移）",
    "KED": "外部漂移克里金 KED",
    "KED-aniso": "KED + 几何各向异性",
}
SHORT_LABELS = {
    "IDW": "IDW",
    "RBF": "RBF",
    "OK": "OK",
    "UK": "UK",
    "KED": "KED",
    "KED-aniso": "KED-各向异性",
}
