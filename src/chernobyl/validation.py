from __future__ import annotations

from dataclasses import asdict, dataclass
import logging

import numpy as np
from scipy.interpolate import RBFInterpolator
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import KFold

from .data import SampleData
from .kriging import drift_matrix, lognormal_back_transform
from .methods import (
    CONCENTRATION_METHODS,
    KRIGING_METHODS,
    KRIGING_SPECS,
    ModelSet,
    fit_models,
    idw_predict,
    predict_concentration,
    predict_indicator,
)
from .variography import FittedVariogram, covariance


LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class ConcentrationMetrics:
    method: str
    me_ci_km2: float
    rmse_ci_km2: float
    mae_ci_km2: float
    rmse_log1p: float
    ase_log1p: float | None
    rmsse_log1p: float | None


@dataclass(frozen=True)
class IndicatorMetrics:
    threshold_ci_km2: float
    brier_score: float
    roc_auc: float
    prevalence: float


@dataclass(frozen=True)
class ValidationResults:
    scheme: str
    concentration: tuple[ConcentrationMetrics, ...]
    indicator: tuple[IndicatorMetrics, ...]
    observed: np.ndarray
    predictions: dict[str, np.ndarray]


def _concentration_metrics(
    method: str, observed: np.ndarray, predicted: np.ndarray, log_mean: np.ndarray | None, log_variance: np.ndarray | None
) -> ConcentrationMetrics:
    errors = predicted - observed
    log_errors = np.log1p(np.maximum(predicted, 0.0)) - np.log1p(observed)
    ase = None
    rmsse = None
    if log_mean is not None and log_variance is not None:
        positive_variance = np.maximum(log_variance, 1e-12)
        ase = float(np.sqrt(np.mean(positive_variance)))
        standardized = (np.log1p(observed) - log_mean) ** 2 / positive_variance
        rmsse = float(np.sqrt(np.mean(standardized)))
        log_errors = log_mean - np.log1p(observed)
    return ConcentrationMetrics(
        method=method,
        me_ci_km2=float(np.mean(errors)),
        rmse_ci_km2=float(np.sqrt(np.mean(errors**2))),
        mae_ci_km2=float(np.mean(np.abs(errors))),
        rmse_log1p=float(np.sqrt(np.mean(log_errors**2))),
        ase_log1p=ase,
        rmsse_log1p=rmsse,
    )


def _summarize(scheme, samples, thresholds, predictions, log_means, log_variances, probability_predictions):
    for method in CONCENTRATION_METHODS:
        if not np.all(np.isfinite(predictions[method])):
            raise RuntimeError(f"{method} 交叉验证存在缺失预测")
    concentration = tuple(
        _concentration_metrics(
            method,
            samples.cs137_ci_km2,
            predictions[method],
            log_means[method] if method in KRIGING_METHODS else None,
            log_variances[method] if method in KRIGING_METHODS else None,
        )
        for method in CONCENTRATION_METHODS
    )
    indicator_results = []
    for threshold in thresholds:
        predicted = probability_predictions[threshold]
        observed_indicator = (samples.cs137_ci_km2 > threshold).astype(int)
        indicator_results.append(
            IndicatorMetrics(
                threshold_ci_km2=threshold,
                brier_score=float(np.mean((predicted - observed_indicator) ** 2)),
                roc_auc=float(roc_auc_score(observed_indicator, predicted)),
                prevalence=float(np.mean(observed_indicator)),
            )
        )
    return ValidationResults(scheme, concentration, tuple(indicator_results), samples.cs137_ci_km2, predictions)


def _fast_loocv_krige(
    coordinates: np.ndarray,
    values: np.ndarray,
    fitted: FittedVariogram,
    anisotropic: bool = False,
    drift: str = "ordinary",
) -> tuple[np.ndarray, np.ndarray]:
    """利用全样本逆矩阵定理（Dubrule, 1983）一次矩阵求逆完成克里金留一法交叉验证。"""
    n = len(coordinates)
    design = drift_matrix(coordinates, drift)
    drift_count = design.shape[1]
    system = np.zeros((n + drift_count, n + drift_count), dtype=float)
    system[:n, :n] = covariance(coordinates, coordinates, fitted, anisotropic)
    system[:n, :n] += np.eye(n) * max(fitted.isotropic.sill * 1e-10, 1e-12)
    system[:n, n:] = design
    system[n:, :n] = design.T
    try:
        inv_sys = np.linalg.inv(system)
    except np.linalg.LinAlgError:
        inv_sys = np.linalg.pinv(system, rcond=1e-10)
    b_block = inv_sys[:n, :n]
    diag_b = np.maximum(np.diag(b_block), 1e-12)
    # 留一法残差：(B @ y)_i = diag_b_i * (y_i - y_hat_{-i})
    by = b_block @ values
    loo_mean = values - by / diag_b
    loo_variance = np.maximum(1.0 / diag_b, 0.0)
    return loo_mean, loo_variance


def cross_validate(samples: SampleData, thresholds: tuple[float, ...], folds: int = 5, seed: int = 42) -> ValidationResults:
    """五折样本外验证：每折在训练集上重新估计变异函数与漂移（最严格）。"""
    n = len(samples.cs137_ci_km2)
    splitter = KFold(n_splits=folds, shuffle=True, random_state=seed)
    predictions = {method: np.full(n, np.nan) for method in CONCENTRATION_METHODS}
    log_means = {method: np.full(n, np.nan) for method in CONCENTRATION_METHODS}
    log_variances = {method: np.full(n, np.nan) for method in CONCENTRATION_METHODS}
    probability_predictions = {threshold: np.full(n, np.nan) for threshold in thresholds}
    for fold, (train, test) in enumerate(splitter.split(samples.coordinates), start=1):
        LOGGER.info("5-fold 折次 %d/%d", fold, folds)
        train_coordinates = samples.coordinates[train]
        test_coordinates = samples.coordinates[test]
        train_values = samples.cs137_ci_km2[train]
        models = fit_models(train_coordinates, train_values)
        for method in CONCENTRATION_METHODS:
            result = predict_concentration(method, train_coordinates, train_values, test_coordinates, models)
            predictions[method][test] = result.concentration
            if result.log_mean is not None:
                log_means[method][test] = result.log_mean
                log_variances[method][test] = result.log_variance
        for threshold in thresholds:
            probability, _, _ = predict_indicator(train_coordinates, train_values, test_coordinates, threshold, None)
            probability_predictions[threshold][test] = probability
    return _summarize("5-fold", samples, thresholds, predictions, log_means, log_variances, probability_predictions)


def leave_one_out(samples: SampleData, thresholds: tuple[float, ...], models: ModelSet, indicator_models: dict) -> ValidationResults:
    """留一法（与 ArcGIS Cross Validation 相同：变异函数固定，基于块矩阵求逆瞬间完成）。"""
    xy = samples.coordinates
    z = samples.cs137_ci_km2
    log_z = samples.log_values
    n = len(z)
    predictions = {method: np.full(n, np.nan) for method in CONCENTRATION_METHODS}
    log_means = {method: np.full(n, np.nan) for method in CONCENTRATION_METHODS}
    log_variances = {method: np.full(n, np.nan) for method in CONCENTRATION_METHODS}

    # 1. IDW 向量化留一法
    dist = np.linalg.norm(xy[:, None, :] - xy[None, :, :], axis=2)
    np.fill_diagonal(dist, np.inf)
    weights = dist ** (-2.0)
    predictions["IDW"] = (weights @ z) / np.sum(weights, axis=1)

    # 2. RBF 留一法（488 次轻量级薄板样条）
    index = np.arange(n)
    rbf_preds = np.empty(n, dtype=float)
    for i in range(n):
        keep = index != i
        interp = RBFInterpolator(xy[keep], z[keep], kernel="thin_plate_spline", smoothing=0.01)
        rbf_preds[i] = interp(xy[i : i + 1])[0]
    predictions["RBF"] = rbf_preds

    # 3. 各克里金方法解析留一法
    for method, (model_name, anisotropic, drift) in KRIGING_SPECS.items():
        fitted = getattr(models, model_name)
        mean_loo, var_loo = _fast_loocv_krige(xy, log_z, fitted, anisotropic, drift)
        conc, _ = lognormal_back_transform(mean_loo, var_loo)
        predictions[method] = conc
        log_means[method] = mean_loo
        log_variances[method] = var_loo

    # 4. 指示克里金解析留一法
    probability_predictions = {}
    for threshold in thresholds:
        indicator = (z > threshold).astype(float)
        mean_loo, _ = _fast_loocv_krige(xy, indicator, indicator_models[threshold], anisotropic=False, drift="ordinary")
        probability_predictions[threshold] = np.clip(mean_loo, 0.0, 1.0)

    return _summarize("LOOCV", samples, thresholds, predictions, log_means, log_variances, probability_predictions)


def metrics_as_dict(results: ValidationResults) -> dict[str, object]:
    return {
        "scheme": results.scheme,
        "concentration": [asdict(item) for item in results.concentration],
        "indicator": [asdict(item) for item in results.indicator],
    }
