"""Problem 2: Fourier basis, Ridge và LASSO trên dữ liệu Bike Sharing."""

import argparse
import json
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import Lasso, LinearRegression, Ridge

from .data import download_dataset
from .linear_regression import ManualStandardScaler, regression_metrics


SEED = 20260825
REPRESENTATIONS = ["raw", "onehot", "fourier_k1", "fourier_k3", "fourier_k6"]
RIDGE_ALPHAS = [0.1, 1, 10, 100, 1000]
LASSO_ALPHAS = [0.01, 0.1, 0.5, 1, 2, 5]
LEAKAGE_COLUMNS = {"instant", "casual", "registered", "cnt"}


def time_split(data):
    """Chia dữ liệu theo thứ tự thời gian với tỉ lệ 60/20/20."""
    data = data.sort_values(["dteday", "hr"]).reset_index(drop=True)
    train_end = int(0.60 * len(data))
    validation_end = int(0.80 * len(data))
    train = data.iloc[:train_end].copy()
    validation = data.iloc[train_end:validation_end].copy()
    test = data.iloc[validation_end:].copy()
    return train, validation, test


def add_fourier_terms(columns, values, period, number_of_terms, prefix):
    angle = 2 * np.pi * values / period
    for k in range(1, number_of_terms + 1):
        columns[prefix + "_sin_" + str(k)] = np.sin(k * angle)
        columns[prefix + "_cos_" + str(k)] = np.cos(k * angle)


def build_representation(data, representation):
    """Tạo ma trận đầu vào cho một cách biểu diễn dữ liệu."""
    raw_columns = [
        "season", "yr", "mnth", "hr", "holiday", "weekday",
        "workingday", "weathersit", "temp", "atemp", "hum", "windspeed",
    ]

    if representation == "raw":
        return data[raw_columns].to_numpy(dtype=float), raw_columns

    if representation == "onehot":
        numeric_columns = [
            "yr", "holiday", "workingday", "temp", "atemp", "hum", "windspeed"
        ]
        numeric = data[numeric_columns].reset_index(drop=True)
        categories = data[["season", "mnth", "hr", "weekday", "weathersit"]].copy()
        category_values = {
            "season": [1, 2, 3, 4],
            "mnth": list(range(1, 13)),
            "hr": list(range(24)),
            "weekday": list(range(7)),
            "weathersit": [1, 2, 3, 4],
        }
        for column in categories.columns:
            categories[column] = pd.Categorical(
                categories[column], categories=category_values[column]
            )
        dummies = pd.get_dummies(categories, drop_first=True, dtype=float)
        combined = pd.concat([numeric, dummies.reset_index(drop=True)], axis=1)
        return combined.to_numpy(dtype=float), list(combined.columns)

    number_of_terms = int(representation.split("k")[-1])
    columns = {}

    for column in ["yr", "holiday", "workingday", "temp", "atemp", "hum", "windspeed"]:
        columns[column] = data[column].to_numpy(dtype=float)

    weather = data["weathersit"].to_numpy()
    for value in [2, 3, 4]:
        columns["weathersit_" + str(value)] = (weather == value).astype(float)

    hour = data["hr"].to_numpy(dtype=float)
    weekday = data["weekday"].to_numpy(dtype=float)
    dates = pd.to_datetime(data["dteday"])
    day_of_year = dates.dt.dayofyear.to_numpy(dtype=float) - 1

    add_fourier_terms(columns, hour, 24, number_of_terms, "hour")
    add_fourier_terms(columns, weekday, 7, min(number_of_terms, 3), "weekday")
    add_fourier_terms(columns, day_of_year, 365.25, min(number_of_terms, 6), "annual")

    workingday = data["workingday"].to_numpy(dtype=float)
    for k in range(1, number_of_terms + 1):
        for function_name in ["sin", "cos"]:
            name = "hour_" + function_name + "_" + str(k)
            columns["workingday_x_" + name] = workingday * columns[name]

    if number_of_terms >= 3:
        temp = data["temp"].to_numpy(dtype=float)
        atemp = data["atemp"].to_numpy(dtype=float)
        humidity = data["hum"].to_numpy(dtype=float)
        windspeed = data["windspeed"].to_numpy(dtype=float)
        columns["temp_squared"] = temp ** 2
        columns["atemp_squared"] = atemp ** 2
        columns["humidity_squared"] = humidity ** 2
        columns["windspeed_squared"] = windspeed ** 2
        columns["temp_x_humidity"] = temp * humidity

    if number_of_terms >= 6:
        temp = data["temp"].to_numpy(dtype=float)
        for name in ["hour_sin_1", "hour_cos_1", "hour_sin_2", "hour_cos_2"]:
            columns["temp_x_" + name] = temp * columns[name]

    names = list(columns.keys())
    X = np.column_stack([columns[name] for name in names])
    return X, names


def make_model(model_name, alpha):
    if model_name == "OLS":
        return LinearRegression()
    if model_name == "Ridge":
        return Ridge(alpha=alpha)
    return Lasso(alpha=alpha, max_iter=50000, tol=1e-7)


def coefficient_values(model):
    coefficients = np.asarray(model.coef_)
    return {
        "coefficient_l2": float(np.linalg.norm(coefficients)),
        "nonzero_coefficients": int(np.sum(np.abs(coefficients) > 1e-8)),
    }


def evaluate_models(train, validation, quick=False):
    y_train = train["cnt"].to_numpy(dtype=float)
    y_validation = validation["cnt"].to_numpy(dtype=float)
    rows = []
    prepared_data = {}

    ridge_alphas = RIDGE_ALPHAS[::2] if quick else RIDGE_ALPHAS
    lasso_alphas = LASSO_ALPHAS[::2] if quick else LASSO_ALPHAS

    for representation in REPRESENTATIONS:
        X_train, feature_names = build_representation(train, representation)
        X_validation, _ = build_representation(validation, representation)

        scaler = ManualStandardScaler()
        X_train = scaler.fit_transform(X_train)
        X_validation = scaler.transform(X_validation)
        prepared_data[representation] = (X_train, X_validation, feature_names)

        models = [("OLS", 0)]
        models += [("Ridge", alpha) for alpha in ridge_alphas]
        models += [("LASSO", alpha) for alpha in lasso_alphas]

        for model_name, alpha in models:
            model = make_model(model_name, alpha)
            model.fit(X_train, y_train)
            prediction = model.predict(X_validation)
            score = regression_metrics(y_validation, prediction)
            row = {
                "representation": representation,
                "n_features": len(feature_names),
                "family": model_name,
                "alpha": alpha,
                "validation_rmse": score["rmse"],
                "validation_mae": score["mae"],
                "validation_r2": score["r2"],
            }
            row.update(coefficient_values(model))
            rows.append(row)

    results = pd.DataFrame(rows)
    results = results.sort_values("validation_rmse").reset_index(drop=True)
    return results, prepared_data


def bootstrap_stability(results, prepared_data, y_train, quick=False):
    """Đánh giá độ ổn định bằng cách lấy mẫu lại tập huấn luyện."""
    representation = "fourier_k6"
    X_train, X_validation, _ = prepared_data[representation]
    subset = results[results["representation"] == representation]
    repetitions = 3 if quick else 10
    rng = np.random.default_rng(SEED)
    rows = []

    for model_name in ["OLS", "Ridge", "LASSO"]:
        candidate = subset[subset["family"] == model_name].iloc[0]
        alpha = float(candidate["alpha"])
        coefficient_samples = []
        prediction_samples = []

        for repetition in range(repetitions):
            index = rng.integers(0, len(y_train), len(y_train))
            model = make_model(model_name, alpha)
            model.fit(X_train[index], y_train[index])
            coefficient_samples.append(model.coef_)
            prediction_samples.append(model.predict(X_validation))

        coefficient_samples = np.array(coefficient_samples)
        prediction_samples = np.array(prediction_samples)
        rows.append(
            {
                "representation": representation,
                "family": model_name,
                "selected_alpha": alpha,
                "bootstrap_repetitions": repetitions,
                "mean_coefficient_sd": float(coefficient_samples.std(axis=0).mean()),
                "mean_validation_prediction_sd": float(
                    prediction_samples.std(axis=0).mean()
                ),
            }
        )

    return pd.DataFrame(rows)


def run(project_root, quick=False):
    csv_path = download_dataset(project_root, "bike")
    data = pd.read_csv(csv_path)
    train, validation, test = time_split(data)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        results, prepared_data = evaluate_models(train, validation, quick)

    selected = results.iloc[0]
    representation = selected["representation"]
    model_name = selected["family"]
    alpha = float(selected["alpha"])

    development = pd.concat([train, validation], ignore_index=True)
    X_development, feature_names = build_representation(development, representation)
    X_test, _ = build_representation(test, representation)
    y_development = development["cnt"].to_numpy(dtype=float)
    y_test = test["cnt"].to_numpy(dtype=float)

    scaler = ManualStandardScaler()
    X_development = scaler.fit_transform(X_development)
    X_test = scaler.transform(X_test)

    final_model = make_model(model_name, alpha)
    final_model.fit(X_development, y_development)
    test_prediction = final_model.predict(X_test)
    residual = y_test - test_prediction
    test_score = regression_metrics(y_test, test_prediction)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        stability = bootstrap_stability(
            results,
            prepared_data,
            train["cnt"].to_numpy(dtype=float),
            quick,
        )

    residual_data = pd.DataFrame(
        {
            "dteday": test["dteday"].to_numpy(),
            "hr": test["hr"].to_numpy(),
            "observed": y_test,
            "predicted": test_prediction,
            "residual": residual,
            "absolute_error": np.abs(residual),
        }
    )
    hourly = residual_data.groupby("hr", as_index=False).agg(
        mean_residual=("residual", "mean"),
        mae=("absolute_error", "mean"),
        n=("residual", "size"),
    )

    result = {
        "dataset": {
            "rows": len(data),
            "train_rows": len(train),
            "validation_rows": len(validation),
            "test_rows": len(test),
            "train_period": [train["dteday"].iloc[0], train["dteday"].iloc[-1]],
            "validation_period": [
                validation["dteday"].iloc[0],
                validation["dteday"].iloc[-1],
            ],
            "test_period": [test["dteday"].iloc[0], test["dteday"].iloc[-1]],
            "excluded_columns": sorted(LEAKAGE_COLUMNS),
        },
        "selection": {
            "representation": representation,
            "family": model_name,
            "alpha": alpha,
            "validation_rmse": float(selected["validation_rmse"]),
            "n_features": int(selected["n_features"]),
        },
        "held_out_test": {
            "rmse": test_score["rmse"],
            "mae": test_score["mae"],
            "r2": test_score["r2"],
            "mean_residual": float(residual.mean()),
            "median_absolute_error": float(np.median(np.abs(residual))),
            "p90_absolute_error": float(np.quantile(np.abs(residual), 0.90)),
            "lag1_residual_correlation": float(
                np.corrcoef(residual[:-1], residual[1:])[0, 1]
            ),
            "negative_prediction_rate": float(np.mean(test_prediction < 0)),
        },
        "final_coefficients": coefficient_values(final_model),
    }

    table_dir = Path(project_root) / "artifacts" / "tables"
    figure_dir = Path(project_root) / "artifacts" / "figures"
    table_dir.mkdir(parents=True, exist_ok=True)
    figure_dir.mkdir(parents=True, exist_ok=True)

    results.to_csv(table_dir / "problem2_validation_grid.csv", index=False)
    best_models = results.groupby(["representation", "family"], as_index=False).first()
    best_models.to_csv(
        table_dir / "problem2_best_by_representation_and_family.csv", index=False
    )
    stability.to_csv(table_dir / "problem2_bootstrap_stability.csv", index=False)
    hourly.to_csv(table_dir / "problem2_test_residuals_by_hour.csv", index=False)
    residual_data.to_csv(table_dir / "problem2_test_predictions.csv", index=False)
    with open(table_dir / "problem2_results.json", "w", encoding="utf-8") as file:
        json.dump(result, file, indent=2, ensure_ascii=False)

    plot_model_selection(best_models, figure_dir / "problem2_model_selection.png")
    plot_residuals(residual_data, hourly, figure_dir / "problem2_residual_diagnostics.png")
    return result


def plot_model_selection(best_models, output_path):
    x = np.arange(len(REPRESENTATIONS))
    width = 0.24
    plt.figure(figsize=(9, 5.5))

    for offset, model_name in zip([-1, 0, 1], ["OLS", "Ridge", "LASSO"]):
        values = []
        for representation in REPRESENTATIONS:
            row = best_models[
                (best_models["representation"] == representation)
                & (best_models["family"] == model_name)
            ]
            values.append(row["validation_rmse"].iloc[0])
        plt.bar(x + offset * width, values, width=width, label=model_name)

    plt.xticks(x, REPRESENTATIONS, rotation=15)
    plt.ylabel("Validation RMSE (lượt thuê/giờ)")
    plt.title("So sánh mô hình trên tập validation")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=180)
    plt.close()


def plot_residuals(residual_data, hourly, output_path):
    figure, axes = plt.subplots(2, 2, figsize=(11, 8))

    axes[0, 0].scatter(residual_data["predicted"], residual_data["residual"], s=7, alpha=0.25)
    axes[0, 0].axhline(0, color="red", linestyle="--")
    axes[0, 0].set_title("Residual và giá trị dự đoán")
    axes[0, 0].set_xlabel("Giá trị dự đoán")
    axes[0, 0].set_ylabel("Residual")

    axes[0, 1].plot(residual_data["residual"].to_numpy(), linewidth=0.7)
    axes[0, 1].axhline(0, color="red", linestyle="--")
    axes[0, 1].set_title("Residual theo thời gian")

    axes[1, 0].hist(residual_data["residual"], bins=45)
    axes[1, 0].set_title("Phân phối residual")
    axes[1, 0].set_xlabel("Residual")

    axes[1, 1].bar(hourly["hr"], hourly["mean_residual"])
    axes[1, 1].axhline(0, color="red", linestyle="--")
    axes[1, 1].set_title("Residual trung bình theo giờ")
    axes[1, 1].set_xlabel("Giờ")

    figure.tight_layout()
    figure.savefig(output_path, dpi=180)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parents[2]
    result = run(project_root, quick=args.quick)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
