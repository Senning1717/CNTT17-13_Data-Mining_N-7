"""
Dự báo chuỗi thời gian: chia train/test theo thời gian, baseline naive, ARIMA (auto), ETS, walk-forward.
"""
import pandas as pd
import numpy as np
from pmdarima import auto_arima
from statsmodels.tsa.exponential_smoothing.ets import ETSModel


def temporal_train_test_split(df, test_size=0.2):
    """
    Chia train/test theo thời gian (phần đầu = train, phần cuối = test).
    Tránh shuffle để không bị data leakage.
    """
    split_idx = int(len(df) * (1 - test_size))
    train = df.iloc[:split_idx]
    test = df.iloc[split_idx:]
    return train, test


def baseline_naive_forecast(train_series, test_steps):
    """
    Baseline đơn giản: dự báo tất cả các bước tương lai bằng giá trị cuối cùng của train.
    Dùng để so sánh với ARIMA/ETS.
    """
    last_val = train_series.iloc[-1]
    return np.array([last_val] * test_steps)


def run_auto_arima(train_series, test_steps, m=1, seasonal=False):
    """
    Tự động chọn tham số (p,d,q) và fit ARIMA, sau đó dự báo test_steps bước.
    Trả về (mảng dự báo, mô hình đã fit).
    """
    model = auto_arima(train_series, seasonal=seasonal, m=m, trace=True, error_action='ignore', suppress_warnings=True)
    forecast = model.predict(n_periods=test_steps)
    if isinstance(forecast, np.ndarray):
        forecast = pd.Series(forecast)
    return forecast.to_numpy(), model


def run_ets_model(train_series, test_steps, trend='add', seasonal=None, seasonal_periods=None):
    """
    Mô hình ETS (Error, Trend, Seasonal) của statsmodels; trend='add' hoặc 'mul'.
    Trả về (mảng dự báo, mô hình đã fit) hoặc (zeros, None) nếu lỗi.
    """
    try:
        model = ETSModel(train_series.values, error='add', trend=trend, seasonal=seasonal, seasonal_periods=seasonal_periods)
        fit_model = model.fit(disp=False)
        forecast = fit_model.forecast(steps=test_steps)
        if isinstance(forecast, pd.Series):
            forecast = forecast.to_numpy()
    except Exception as e:
        print(f"ETS Model failed: {e}")
        forecast = np.zeros(test_steps)
        fit_model = None

    return forecast, fit_model


def walk_forward_validation(series, n_test, train_window, model_func, **kwargs):
    """
    Walk-forward: tại mỗi bước dùng cửa sổ train_window gần nhất để train và dự báo 1 bước;
    lặp n_test lần để có n_test dự báo (sát với cách dùng thực tế, tránh leakage).
    model_func: hàm (train_series, test_steps, **kwargs) → forecast hoặc (forecast, model).
    """
    predictions = []
    total_len = len(series)

    for i in range(n_test):
        start_idx = total_len - n_test - train_window + i
        end_idx = total_len - n_test + i
        train_slice = series.iloc[start_idx:end_idx]

        if model_func.__name__ == 'baseline_naive_forecast':
            yhat = model_func(train_slice, 1)
            pred_val = yhat[0]
        else:
            yhat, _ = model_func(train_slice, 1, **kwargs)
            pred_val = yhat[0]

        predictions.append(pred_val)

    return np.array(predictions)
