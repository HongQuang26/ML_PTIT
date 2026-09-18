"""Các hàm hồi quy tuyến tính dùng trong Problem 1."""

import numpy as np


class ManualStandardScaler:
    """Chuẩn hóa dữ liệu bằng trung bình và độ lệch chuẩn của tập huấn luyện."""

    def fit(self, X):
        X = np.asarray(X, dtype=float)
        self.mean_ = X.mean(axis=0)
        self.scale_ = X.std(axis=0)
        self.scale_[self.scale_ == 0] = 1.0
        return self

    def transform(self, X):
        X = np.asarray(X, dtype=float)
        return (X - self.mean_) / self.scale_

    def fit_transform(self, X):
        self.fit(X)
        return self.transform(X)


class LinearRegressionGD:
    """Hồi quy tuyến tính được huấn luyện bằng gradient descent."""

    def __init__(
        self,
        learning_rate=0.05,
        max_epochs=500,
        batch_size=None,
        shuffle=True,
        random_state=42,
        tol=1e-12,
        patience=30,
    ):
        self.learning_rate = learning_rate
        self.max_epochs = max_epochs
        self.batch_size = batch_size
        self.shuffle = shuffle
        self.random_state = random_state
        self.tol = tol
        self.patience = patience

    @staticmethod
    def loss_and_gradient(X, y, theta):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        X_bias = np.column_stack([np.ones(len(X)), X])
        error = X_bias @ theta - y
        loss = np.mean(error ** 2)
        gradient = (2 / len(y)) * X_bias.T @ error
        return float(loss), gradient

    def fit(self, X, y):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        X_bias = np.column_stack([np.ones(len(X)), X])

        n_rows, n_columns = X_bias.shape
        batch_size = n_rows if self.batch_size is None else self.batch_size
        theta = np.zeros(n_columns)
        rng = np.random.default_rng(self.random_state)
        self.history_ = []

        previous_loss = np.inf
        unchanged_epochs = 0

        for epoch in range(self.max_epochs):
            if batch_size >= n_rows:
                batches = [slice(None)]
            else:
                if self.shuffle:
                    order = rng.permutation(n_rows)
                else:
                    order = np.arange(n_rows)
                batches = []
                for start in range(0, n_rows, batch_size):
                    batches.append(order[start:start + batch_size])

            for index in batches:
                X_batch = X_bias[index]
                y_batch = y[index]
                error = X_batch @ theta - y_batch
                gradient = (2 / len(y_batch)) * X_batch.T @ error
                theta = theta - self.learning_rate * gradient

            prediction = X_bias @ theta
            loss = np.mean((prediction - y) ** 2)
            self.history_.append(float(loss))

            if abs(previous_loss - loss) < self.tol:
                unchanged_epochs += 1
            else:
                unchanged_epochs = 0
            if unchanged_epochs >= self.patience:
                break
            previous_loss = loss

        self.intercept_ = float(theta[0])
        self.coef_ = theta[1:]
        self.n_iter_ = len(self.history_)
        return self

    def predict(self, X):
        X = np.asarray(X, dtype=float)
        return X @ self.coef_ + self.intercept_


def least_squares(X, y):
    """Nghiệm least squares tính bằng numpy.linalg.lstsq."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    X_bias = np.column_stack([np.ones(len(X)), X])
    theta = np.linalg.lstsq(X_bias, y, rcond=None)[0]
    return theta[1:], float(theta[0])


def mse_hessian_spectrum(X):
    """Trả về trị riêng nhỏ nhất và lớn nhất của Hessian."""
    X = np.asarray(X, dtype=float)
    X_bias = np.column_stack([np.ones(len(X)), X])
    hessian = (2 / len(X)) * X_bias.T @ X_bias
    eigenvalues = np.linalg.eigvalsh(hessian)
    eigenvalues = eigenvalues[eigenvalues > 1e-12]
    return float(eigenvalues.min()), float(eigenvalues.max())


def regression_metrics(y_true, y_pred):
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    error = y_true - y_pred
    rmse = np.sqrt(np.mean(error ** 2))
    mae = np.mean(np.abs(error))
    r2 = 1 - np.sum(error ** 2) / np.sum((y_true - y_true.mean()) ** 2)
    return {"rmse": float(rmse), "mae": float(mae), "r2": float(r2)}
