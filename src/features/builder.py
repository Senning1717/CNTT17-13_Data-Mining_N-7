"""
Feature engineering: tính returns, volatility, MA/EMA, và rời rạc hoá (Up/Down) cho luật kết hợp.
"""
import pandas as pd
import numpy as np


def calculate_returns(df, price_col='Close', periods=1):
    """Tỉ suất lợi nhuận (pct_change) theo số kỳ periods."""
    return df[price_col].pct_change(periods=periods)


def calculate_log_returns(df, price_col='Close'):
    """Log return: log(price_t / price_{t-1}), thường dùng trong tài chính."""
    return np.log(df[price_col] / df[price_col].shift(1))


def calculate_volatility(returns_series, window=30):
    """Độ biến động (annualized): độ lệch chuẩn rolling nhân sqrt(365)."""
    return returns_series.rolling(window=window).std() * np.sqrt(365)


def build_technical_features(df):
    """
    Thêm đặc trưng kỹ thuật: Daily_Return, Log_Return, SMA 7/30, EMA 14, Volatility 30.
    Dùng cho EDA hoặc mô hình nếu cần.
    """
    df = df.copy()
    close = df['Close']

    df['Daily_Return'] = calculate_returns(df, 'Close')
    df['Log_Return'] = calculate_log_returns(df, 'Close')
    df['SMA_7'] = close.rolling(window=7).mean()
    df['SMA_30'] = close.rolling(window=30).mean()
    df['EMA_14'] = close.ewm(span=14, adjust=False).mean()
    df['Volatility_30'] = calculate_volatility(df['Daily_Return'], window=30)

    return df


def discretize_returns(returns_series, num_bins=3, labels=['Down', 'Flat', 'Up']):
    """
    Chuyển returns liên tục thành nhãn rời rạc (Up/Down hoặc Down/Flat/Up) cho Association Rules.
    num_bins=2: > 0 → Up, <= 0 → Down. num_bins=3: chia theo phân vị.
    """
    if num_bins == 2:
        return np.where(returns_series > 0, 'Up', 'Down')
    elif num_bins == 3:
        return pd.qcut(returns_series, q=3, labels=labels, duplicates='drop')
    return returns_series


def discretize_column_by_bins(series, bins, labels):
    """Rời rạc hoá cột số theo các khoảng bins (vd volatility: low/med/high)."""
    return pd.cut(series, bins=bins, labels=labels, include_lowest=True)
