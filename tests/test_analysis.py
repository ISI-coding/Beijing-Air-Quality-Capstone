import numpy as np
import pandas as pd
import pytest

from src.regression_analysis import (
    WEATHER, chronological_split, design_matrix, evaluate, fit_weather_medians,
)
from src.statistical_analysis import holm_adjust, seasonal_summary, weather_correlations


def test_seasonal_summary_ignores_missing_target():
    """
    Check that a missing PM2.5 value does not enter the seasonal mean.
    """
    data = pd.DataFrame({"season": ["Winter"] * 3, "PM2.5": [20, None, 40]})
    winter = seasonal_summary(data).loc["Winter"]
    assert winter["count"] == 2
    assert winter["mean"] == pytest.approx(30)
    assert winter["median"] == pytest.approx(30)


def test_holm_preserves_original_order():
    """
    Check the adjusted p-values and the empty input case.
    """
    np.testing.assert_allclose(holm_adjust([0.04, 0.01, 0.03]), [0.06, 0.03, 0.06])
    assert holm_adjust([]).size == 0


def test_correlations_drop_pairs_and_handle_constant_weather():
    """
    Check pair counts and undefined correlation for constant input.
    """
    data = pd.DataFrame({
        "PM2.5": [10, 20, 30, 40],
        "TEMP": [1, 2, None, 4],
        **{name: [1] * 4 for name in WEATHER if name != "TEMP"},
    })
    result = weather_correlations(data)
    assert result.loc["TEMP", "n"] == 3
    assert result.loc["TEMP", "pearson_r"] == pytest.approx(1.0)
    assert pd.isna(result.loc["RAIN", "spearman_rho"])


def test_split_keeps_same_hour_together():
    """
    Check that all observations at one timestamp stay on the same side.
    """
    dates = pd.to_datetime(["2020-01-03", "2020-01-01", "2020-01-02", "2020-01-02"])
    earlier, later = chronological_split(pd.DataFrame({"datetime": dates}), 0.5)
    assert earlier["datetime"].max() < later["datetime"].min()
    assert len(earlier) == 1
    assert len(later) == 3


def test_missing_predictors_use_training_values():
    """
    Check that a missing test value uses a training median.
    """
    train = pd.DataFrame({name: [2.0, 4.0] for name in WEATHER})
    test = pd.DataFrame({name: [np.nan, 1000.0] for name in WEATHER})
    test["datetime"] = pd.to_datetime(["2020-01-01", "2020-01-02"])
    features = design_matrix(test, fit_weather_medians(train))
    assert np.isfinite(features).all()
    assert features[0, 1] == pytest.approx(3)
    assert features[1, 1] == pytest.approx(1000)


def test_all_missing_training_predictor_raises():
    """
    Check the error when a training predictor has no observed values.
    """
    train = pd.DataFrame({name: [1.0] for name in WEATHER})
    train["RAIN"] = np.nan
    with pytest.raises(ValueError, match="RAIN"):
        fit_weather_medians(train)


def test_metrics_on_small_known_example():
    """
    Check known regression scores and undefined R² for a constant target.
    """
    result = evaluate([10, 20], [12, 18])
    assert result == pytest.approx({"R2": 0.84, "MAE": 2, "RMSE": 2})
    assert np.isnan(evaluate([10, 10], [9, 11])["R2"])
    with pytest.raises(ValueError, match="same length"):
        evaluate([10], [10, 20])
