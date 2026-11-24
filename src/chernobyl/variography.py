from __future__ import annotations

from dataclasses import dataclass
import warnings

import numpy as np
from scipy.optimize import least_squares


MODEL_NAMES = ("spherical", "exponential", "gaussian")


@dataclass(frozen=True)
class ExperimentalVariogram:
    direction: float | None
    distances: np.ndarray
    semivariances: np.ndarray
    counts: np.ndarray


@dataclass(frozen=True)
class VariogramParameters:
    model: str
    nugget: float
    partial_sill: float
    range_km: float
    rmse: float
    weighted_rmse: float

    @property
    def sill(self) -> float:
        return self.nugget + self.partial_sill


@dataclass(frozen=True)
class AnisotropyParameters:
    major_range_km: float
    minor_range_km: float
    major_azimuth_deg: float
    ratio: float
    isotropic_weighted_rmse: float
    anisotropic_weighted_rmse: float
    ellipse_angles_deg: tuple[float, ...]
    directional_ranges_km: tuple[float, ...]


@dataclass(frozen=True)
class FittedVariogram:
    isotropic: VariogramParameters
    anisotropy: AnisotropyParameters
    experiments: tuple[ExperimentalVariogram, ...]
    directional_models: tuple[VariogramParameters, ...]


def empirical_variogram(
    coordinates: np.ndarray,
    values: np.ndarray,
    max_lag: float = 60.0,
    lag_width: float = 5.0,
    direction: float | None = None,
    tolerance: float = 22.5,
) -> ExperimentalVariogram:
    """以 Matheron 估计量计算实验半变异函数，方向角从北顺时针计。"""
    i, j = np.triu_indices(len(coordinates), k=1)
    delta = coordinates[j] - coordinates[i]
    distances = np.linalg.norm(delta, axis=1)
    squared = 0.5 * (values[j] - values[i]) ** 2
    keep = (distances > 0) & (distances <= max_lag)
    if direction is not None:
        azimuths = np.mod(np.degrees(np.arctan2(delta[:, 0], delta[:, 1])), 180.0)
        difference = np.abs((azimuths - direction + 90.0) % 180.0 - 90.0)
        keep &= difference <= tolerance
    distances = distances[keep]
    squared = squared[keep]
    bins = np.floor(distances / lag_width).astype(int)
    bin_count = int(np.ceil(max_lag / lag_width))
    counts = np.bincount(bins, minlength=bin_count)
    sums = np.bincount(bins, weights=squared, minlength=bin_count)
    distance_sums = np.bincount(bins, weights=distances, minlength=bin_count)
    occupied = counts > 0
    return ExperimentalVariogram(
        direction=direction,
        distances=distance_sums[occupied] / counts[occupied],
        semivariances=sums[occupied] / counts[occupied],
        counts=counts[occupied].astype(int),
    )


def structure(distances: np.ndarray, range_km: float, model: str) -> np.ndarray:
    scaled = np.asarray(distances, dtype=float) / range_km
    if model == "spherical":
        return np.where(scaled < 1.0, 1.5 * scaled - 0.5 * scaled**3, 1.0)
    if model == "exponential":
        return 1.0 - np.exp(-3.0 * scaled)
    if model == "gaussian":
        return 1.0 - np.exp(-3.0 * scaled**2)
    raise ValueError(f"不支持的变异函数模型: {model}")


def model_semivariance(distances: np.ndarray, parameters: VariogramParameters) -> np.ndarray:
    return parameters.nugget + parameters.partial_sill * structure(
        distances, parameters.range_km, parameters.model
    )


def fit_model(experiment: ExperimentalVariogram, model: str | None = None) -> VariogramParameters:
    if len(experiment.distances) < 3:
        raise ValueError("有效距离组不足，无法稳定拟合半变异函数")
    x = experiment.distances
    y = experiment.semivariances
    weights = np.sqrt(experiment.counts.astype(float))
    max_gamma = max(float(np.max(y)), 1e-6)
    models = (model,) if model else MODEL_NAMES
    candidates: list[VariogramParameters] = []
    for model_name in models:
        initial = np.array([max(0.0, 0.15 * y[0]), max(max_gamma * 0.8, 1e-5), 30.0])
        lower = np.array([0.0, 1e-8, 1.0])
        upper = np.array([max_gamma * 2.0, max_gamma * 5.0, 120.0])
        initial = np.minimum(np.maximum(initial, lower + 1e-8), upper - 1e-8)

        def residuals(params: np.ndarray) -> np.ndarray:
            candidate = VariogramParameters(model_name, *map(float, params), 0.0, 0.0)
            return weights * (model_semivariance(x, candidate) - y)

        result = least_squares(residuals, initial, bounds=(lower, upper), loss="soft_l1", max_nfev=3000)
        params = VariogramParameters(model_name, *map(float, result.x), 0.0, 0.0)
        errors = model_semivariance(x, params) - y
        fitted = VariogramParameters(
            model=model_name,
            nugget=params.nugget,
            partial_sill=params.partial_sill,
            range_km=params.range_km,
            rmse=float(np.sqrt(np.mean(errors**2))),
            weighted_rmse=float(np.sqrt(np.average(errors**2, weights=experiment.counts))),
        )
        candidates.append(fitted)
    return min(candidates, key=lambda item: item.weighted_rmse)


def _ellipse_range(angles: np.ndarray, minor: float, ratio: float, azimuth: float) -> np.ndarray:
    major = minor * ratio
    delta = np.deg2rad(angles - azimuth)
    return major * minor / np.sqrt((minor * np.cos(delta)) ** 2 + (major * np.sin(delta)) ** 2)


def fit_variogram(
    coordinates: np.ndarray,
    values: np.ndarray,
    max_lag: float = 60.0,
    lag_width: float = 5.0,
    display_angles: tuple[float, ...] = (0.0, 45.0, 90.0, 135.0),
    ellipse_angles: tuple[float, ...] = tuple(float(a) for a in range(0, 180, 15)),
) -> FittedVariogram:
    isotropic_experiment = empirical_variogram(coordinates, values, max_lag, lag_width)
    isotropic = fit_model(isotropic_experiment)
    all_angles = tuple(dict.fromkeys(display_angles + ellipse_angles))
    experiments = tuple(
        empirical_variogram(coordinates, values, max_lag, lag_width, angle, 22.5) for angle in all_angles
    )
    models = tuple(fit_model(exp, isotropic.model) for exp in experiments)
    angle_index = {angle: index for index, angle in enumerate(all_angles)}
    ellipse_indices = [angle_index[angle] for angle in ellipse_angles]
    ranges = np.array([models[index].range_km for index in ellipse_indices])
    angles = np.array(ellipse_angles)
    pair_counts = np.array([np.sum(experiments[index].counts) for index in ellipse_indices], dtype=float)
    weights = np.sqrt(pair_counts / np.max(pair_counts))
    best_result = None
    for start_angle in np.arange(0.0, 180.0, 30.0):
        initial = np.array([max(1.0, float(np.min(ranges))), max(1.0, np.max(ranges) / np.min(ranges)), start_angle])
        lower = np.array([0.5, 1.0, 0.0])
        upper = np.array([120.0, 6.0, 180.0])
        initial = np.minimum(np.maximum(initial, lower + 1e-6), upper - 1e-6)

        def ellipse_residuals(params: np.ndarray) -> np.ndarray:
            predicted = _ellipse_range(angles, *params)
            return weights * (np.log(predicted) - np.log(ranges))

        result = least_squares(ellipse_residuals, initial, bounds=(lower, upper), max_nfev=3000)
        if best_result is None or np.sum(result.fun**2) < np.sum(best_result.fun**2):
            best_result = result
    if best_result is None:
        raise RuntimeError("各向异性椭圆拟合失败")
    minor, ratio, azimuth = map(float, best_result.x)
    iso_errors: list[float] = []
    aniso_errors: list[float] = []
    error_weights: list[float] = []
    for exp, directional in zip(experiments, models):
        aniso_range = float(_ellipse_range(np.array([exp.direction]), minor, ratio, azimuth)[0])
        aniso_model = VariogramParameters(
            isotropic.model, isotropic.nugget, isotropic.partial_sill, aniso_range, 0.0, 0.0
        )
        iso_errors.extend(model_semivariance(exp.distances, isotropic) - exp.semivariances)
        aniso_errors.extend(model_semivariance(exp.distances, aniso_model) - exp.semivariances)
        error_weights.extend(exp.counts)
    iso_wrmse = float(np.sqrt(np.average(np.array(iso_errors) ** 2, weights=error_weights)))
    aniso_wrmse = float(np.sqrt(np.average(np.array(aniso_errors) ** 2, weights=error_weights)))
    anisotropy = AnisotropyParameters(
        major_range_km=minor * ratio,
        minor_range_km=minor,
        major_azimuth_deg=azimuth % 180.0,
        ratio=ratio,
        isotropic_weighted_rmse=iso_wrmse,
        anisotropic_weighted_rmse=aniso_wrmse,
        ellipse_angles_deg=ellipse_angles,
        directional_ranges_km=tuple(map(float, ranges)),
    )
    display_indices = [angle_index[angle] for angle in display_angles]
    return FittedVariogram(
        isotropic=isotropic,
        anisotropy=anisotropy,
        experiments=tuple(experiments[index] for index in display_indices),
        directional_models=tuple(models[index] for index in display_indices),
    )


def covariance(
    first: np.ndarray,
    second: np.ndarray,
    fitted: FittedVariogram,
    anisotropic: bool = True,
) -> np.ndarray:
    """由几何各向异性模型计算协方差；零距离处加入块金。"""
    delta = first[:, None, :] - second[None, :, :]
    params = fitted.isotropic
    if anisotropic:
        aniso = fitted.anisotropy
        angle = np.deg2rad(aniso.major_azimuth_deg)
        major = delta[..., 0] * np.sin(angle) + delta[..., 1] * np.cos(angle)
        minor = delta[..., 0] * np.cos(angle) - delta[..., 1] * np.sin(angle)
        normalized = np.sqrt((major / aniso.major_range_km) ** 2 + (minor / aniso.minor_range_km) ** 2)
        spatial = structure(normalized, 1.0, params.model)
    else:
        distances = np.linalg.norm(delta, axis=2)
        spatial = structure(distances, params.range_km, params.model)
    result = params.partial_sill * (1.0 - spatial)
    result[np.linalg.norm(delta, axis=2) == 0] += params.nugget
    return result
