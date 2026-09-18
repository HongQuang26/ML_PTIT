import numpy as np

from ml_assignment.linear_regression import LinearRegressionGD, ManualStandardScaler, least_squares


def test_gradient():
    rng = np.random.default_rng(7)
    x = rng.normal(size=(23, 4))
    y = rng.normal(size=23)
    params = rng.normal(size=5)
    _, analytical = LinearRegressionGD.loss_and_gradient(x, y, params)
    numerical = np.empty_like(params)
    epsilon = 1e-6
    for index in range(params.size):
        plus = params.copy()
        minus = params.copy()
        plus[index] += epsilon
        minus[index] -= epsilon
        loss_plus, _ = LinearRegressionGD.loss_and_gradient(x, y, plus)
        loss_minus, _ = LinearRegressionGD.loss_and_gradient(x, y, minus)
        numerical[index] = (loss_plus - loss_minus) / (2.0 * epsilon)
    np.testing.assert_allclose(analytical, numerical, rtol=1e-6, atol=1e-7)


def test_gd_and_lstsq():
    rng = np.random.default_rng(11)
    x = rng.normal(size=(800, 5))
    true_coef = np.array([1.5, -2.0, 0.0, 3.25, -0.75])
    y = x @ true_coef + 4.2 + rng.normal(scale=0.02, size=len(x))
    scaler = ManualStandardScaler()
    x_scaled = scaler.fit_transform(x)
    gd = LinearRegressionGD(
        learning_rate=0.2, max_epochs=2000, patience=100, tol=1e-14
    ).fit(x_scaled, y)
    ols_coef, ols_intercept = least_squares(x_scaled, y)
    np.testing.assert_allclose(gd.coef_, ols_coef, rtol=1e-7, atol=1e-7)
    np.testing.assert_allclose(gd.intercept_, ols_intercept, rtol=1e-7, atol=1e-7)


def test_scaler():
    x = np.array([[1.0, 8.0], [3.0, 8.0], [5.0, 8.0]])
    scaler = ManualStandardScaler()
    transformed = scaler.fit_transform(x)
    np.testing.assert_allclose(transformed[:, 0].mean(), 0.0, atol=1e-12)
    np.testing.assert_allclose(transformed[:, 0].std(), 1.0, atol=1e-12)
    np.testing.assert_allclose(transformed[:, 1], 0.0)
