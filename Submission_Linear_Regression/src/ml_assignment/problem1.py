"""Problem 1: cài đặt hồi quy tuyến tính bằng gradient descent."""

import argparse
import json
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .data import download_dataset
from .linear_regression import (
    LinearRegressionGD,
    ManualStandardScaler,
    least_squares,
    mse_hessian_spectrum,
    regression_metrics,
)


SEED = 20260825


def split_indices(n_rows):
    rng = np.random.default_rng(SEED)
    order = rng.permutation(n_rows)
    train_end = int(0.70 * n_rows)
    validation_end = int(0.85 * n_rows)
    train = order[:train_end]
    validation = order[train_end:validation_end]
    test = order[validation_end:]
    return train, validation, test


def metrics_in_milliseconds(y_log, prediction_log):
    y = np.expm1(y_log)
    prediction = np.expm1(prediction_log)
    error = y - prediction
    return {
        "rmse_ms": float(np.sqrt(np.mean(error ** 2))),
        "mae_ms": float(np.mean(np.abs(error))),
        "median_ae_ms": float(np.median(np.abs(error))),
    }


def run(project_root, quick=False):
    csv_path = download_dataset(project_root, "sgemm")
    data = pd.read_csv(csv_path)

    run_columns = ["Run1 (ms)", "Run2 (ms)", "Run3 (ms)", "Run4 (ms)"]
    feature_columns = [column for column in data.columns if column not in run_columns]

    X = data[feature_columns].to_numpy(dtype=float)
    repeated_runs = data[run_columns].to_numpy(dtype=float)
    runtime = repeated_runs.mean(axis=1)
    y = np.log1p(runtime)

    train_index, validation_index, test_index = split_indices(len(data))
    X_train = X[train_index]
    X_validation = X[validation_index]
    X_test = X[test_index]
    y_train = y[train_index]
    y_validation = y[validation_index]
    y_test = y[test_index]

    scaler = ManualStandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_validation_scaled = scaler.transform(X_validation)
    X_test_scaled = scaler.transform(X_test)

    raw_min, raw_max = mse_hessian_spectrum(X_train)
    scaled_min, scaled_max = mse_hessian_spectrum(X_train_scaled)

    raw_learning_rate = 1.5 / raw_max
    learning_rates = [factor / scaled_max for factor in [0.25, 0.5, 1.0, 1.5]]

    tune_epochs = 6 if quick else 10
    validation_rows = []
    for learning_rate in learning_rates:
        model = LinearRegressionGD(
            learning_rate=learning_rate,
            max_epochs=tune_epochs,
            tol=0,
            patience=tune_epochs + 1,
        )
        model.fit(X_train_scaled, y_train)
        prediction = model.predict(X_validation_scaled)
        score = regression_metrics(y_validation, prediction)
        validation_rows.append(
            {
                "learning_rate": learning_rate,
                "validation_rmse_log": score["rmse"],
                "epochs": model.n_iter_,
            }
        )

    learning_rate_table = pd.DataFrame(validation_rows)
    best_row = learning_rate_table["validation_rmse_log"].idxmin()
    selected_learning_rate = float(learning_rate_table.loc[best_row, "learning_rate"])

    fixed_epochs = 30 if quick else 100
    raw_model = LinearRegressionGD(
        learning_rate=raw_learning_rate,
        max_epochs=fixed_epochs,
        tol=0,
        patience=fixed_epochs + 1,
    ).fit(X_train, y_train)

    scaled_model = LinearRegressionGD(
        learning_rate=selected_learning_rate,
        max_epochs=fixed_epochs,
        tol=0,
        patience=fixed_epochs + 1,
    ).fit(X_train_scaled, y_train)

    mini_batch_model = LinearRegressionGD(
        learning_rate=selected_learning_rate * 0.15,
        max_epochs=8 if quick else 20,
        batch_size=8192,
        random_state=SEED,
        tol=0,
        patience=100,
    ).fit(X_train_scaled, y_train)

    experiment_rows = []
    experiments = [
        ("raw_batch", raw_model, X_validation),
        ("standardized_batch", scaled_model, X_validation_scaled),
        ("standardized_minibatch", mini_batch_model, X_validation_scaled),
    ]
    for name, model, validation_data in experiments:
        prediction = model.predict(validation_data)
        score = regression_metrics(y_validation, prediction)
        experiment_rows.append(
            {
                "experiment": name,
                "learning_rate": model.learning_rate,
                "epochs": model.n_iter_,
                "final_train_mse_log": model.history_[-1],
                "validation_rmse_log": score["rmse"],
                "validation_mae_log": score["mae"],
            }
        )

    start = time.perf_counter()
    gd_model = LinearRegressionGD(
        learning_rate=selected_learning_rate,
        max_epochs=500,
        tol=1e-13,
        patience=20,
    ).fit(X_train_scaled, y_train)
    gd_time = time.perf_counter() - start

    start = time.perf_counter()
    ols_coef, ols_intercept = least_squares(X_train_scaled, y_train)
    ols_time = time.perf_counter() - start

    gd_prediction = gd_model.predict(X_test_scaled)
    ols_prediction = X_test_scaled @ ols_coef + ols_intercept
    gd_parameters = np.r_[gd_model.intercept_, gd_model.coef_]
    ols_parameters = np.r_[ols_intercept, ols_coef]

    run_cv = repeated_runs.std(axis=1, ddof=1) / repeated_runs.mean(axis=1)
    result = {
        "dataset": {
            "rows": len(data),
            "features": len(feature_columns),
            "target": "log1p(mean runtime in milliseconds)",
            "train_rows": len(train_index),
            "validation_rows": len(validation_index),
            "test_rows": len(test_index),
            "median_repeated_run_cv": float(np.median(run_cv)),
        },
        "scaling": {
            "raw_hessian_condition_number": raw_max / raw_min,
            "scaled_hessian_condition_number": scaled_max / scaled_min,
            "raw_safe_learning_rate": raw_learning_rate,
            "selected_scaled_learning_rate": selected_learning_rate,
        },
        "gradient_descent_test": {
            "log_scale": regression_metrics(y_test, gd_prediction),
            "original_scale": metrics_in_milliseconds(y_test, gd_prediction),
            "fit_seconds": gd_time,
            "epochs": gd_model.n_iter_,
        },
        "least_squares_test": {
            "log_scale": regression_metrics(y_test, ols_prediction),
            "original_scale": metrics_in_milliseconds(y_test, ols_prediction),
            "fit_seconds": ols_time,
        },
        "comparison": {
            "relative_parameter_difference": float(
                np.linalg.norm(gd_parameters - ols_parameters)
                / np.linalg.norm(ols_parameters)
            ),
            "prediction_rmse_difference": float(
                np.sqrt(np.mean((gd_prediction - ols_prediction) ** 2))
            ),
        },
    }

    table_dir = Path(project_root) / "artifacts" / "tables"
    figure_dir = Path(project_root) / "artifacts" / "figures"
    table_dir.mkdir(parents=True, exist_ok=True)
    figure_dir.mkdir(parents=True, exist_ok=True)

    learning_rate_table.to_csv(
        table_dir / "problem1_learning_rate_selection.csv", index=False
    )
    pd.DataFrame(experiment_rows).to_csv(
        table_dir / "problem1_optimization_comparison.csv", index=False
    )
    with open(table_dir / "problem1_results.json", "w", encoding="utf-8") as file:
        json.dump(result, file, indent=2, ensure_ascii=False)

    plot_learning_curves(
        raw_model,
        scaled_model,
        mini_batch_model,
        figure_dir / "problem1_learning_curves.png",
    )
    plot_predictions(y_test, gd_prediction, figure_dir / "problem1_test_predictions.png")
    return result


def plot_learning_curves(raw_model, scaled_model, mini_batch_model, output_path):
    plt.figure(figsize=(8, 5))
    plt.plot(raw_model.history_, label="Dữ liệu gốc - batch GD")
    plt.plot(scaled_model.history_, label="Dữ liệu chuẩn hóa - batch GD")
    plt.plot(mini_batch_model.history_, label="Dữ liệu chuẩn hóa - mini-batch GD")
    plt.xlabel("Epoch")
    plt.ylabel("MSE trên thang log")
    plt.title("Quá trình hội tụ của gradient descent")
    plt.yscale("log")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=180)
    plt.close()


def plot_predictions(y_true, y_pred, output_path):
    rng = np.random.default_rng(SEED)
    index = rng.choice(len(y_true), size=min(6000, len(y_true)), replace=False)
    observed = np.expm1(y_true[index])
    predicted = np.expm1(y_pred[index])
    upper = np.quantile(np.r_[observed, predicted], 0.99)

    plt.figure(figsize=(6, 6))
    plt.hexbin(observed, predicted, gridsize=55, mincnt=1, bins="log")
    plt.plot([0, upper], [0, upper], "r--", label="Dự đoán lý tưởng")
    plt.xlim(0, upper)
    plt.ylim(0, upper)
    plt.xlabel("Thời gian thực tế (ms)")
    plt.ylabel("Thời gian dự đoán (ms)")
    plt.title("Kết quả dự đoán trên tập kiểm tra")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=180)
    plt.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parents[2]
    result = run(project_root, quick=args.quick)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
