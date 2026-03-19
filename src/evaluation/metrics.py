"""
Độ đo đánh giá: MAE, RMSE, MAPE cho dự báo chuỗi thời gian; và phần dư (residuals) để phân tích lỗi.
"""
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error


def evaluate_forecast(y_true, y_pred):
    """
    Tính MAE, RMSE, MAPE (%) cho cặp giá trị thực / dự báo.
    MAPE tránh chia cho 0 bằng cách thay 0 bằng 1e-10.
    """
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)

    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))

    safe_y_true = y_true.copy()
    safe_y_true[safe_y_true == 0] = 1e-10
    mape = np.mean(np.abs((y_true - y_pred) / safe_y_true)) * 100

    return {'MAE': mae, 'RMSE': rmse, 'MAPE (%)': mape}


def analyze_residuals(y_true, y_pred):
    """
    Phần dư = thực - dự báo. Dùng để vẽ histogram, kiểm tra autocorrelation, phát hiện outlier.
    """
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    return y_true - y_pred
