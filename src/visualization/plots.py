"""
Hàm vẽ biểu đồ dùng chung: chuỗi thời gian, so sánh dự báo, histogram phần dư.
Hình lưu vào outputs/figures/ (FIG_DIR được set khi gọi từ notebook với cwd = notebooks/).
"""
import os
import matplotlib.pyplot as plt
import seaborn as sns

# Thư mục lưu hình (tương đối so với nơi gọi; notebook thường chạy từ notebooks/)
FIG_DIR = "../outputs/figures/"
os.makedirs(FIG_DIR, exist_ok=True)


def plot_time_series(df, column='Close', title='Time Series Plot', ylabel='Price', save_name=None):
    """
    Vẽ đường chuỗi thời gian (index = Date, trục y = cột column).
    save_name: tên file (vd 'eda_btc_close.png') để lưu vào FIG_DIR.
    """
    plt.figure(figsize=(12, 6))
    plt.plot(df.index, df[column], label=column)
    plt.title(title)
    plt.xlabel('Date')
    plt.ylabel(ylabel)
    plt.legend()
    plt.grid(True)
    if save_name:
        plt.savefig(os.path.join(FIG_DIR, save_name))
    plt.show()


def plot_forecast(train, test, forecast_dict, title='Forecast Comparison', save_name=None):
    """
    So sánh chuỗi train, test thực tế và các dự báo (Naive, ARIMA, ETS, ...).
    forecast_dict: {'Tên mô hình': array hoặc series cùng độ dài với test}.
    """
    plt.figure(figsize=(14, 7))
    plt.plot(train.index, train, label='Train')
    plt.plot(test.index, test, label='Test (Actual)', color='black', linewidth=2)

    for name, pred in forecast_dict.items():
        plt.plot(test.index, pred, label=f'Forecast ({name})', linestyle='--')

    plt.title(title)
    plt.xlabel('Date')
    plt.ylabel('Value')
    plt.legend()
    plt.grid(True)
    if save_name:
        plt.savefig(os.path.join(FIG_DIR, save_name))
    plt.show()


def plot_residuals(residuals, title='Residuals Plot', save_name=None):
    """
    Histogram + KDE của phần dư (thực - dự báo) để kiểm tra phân phối, outlier.
    """
    plt.figure(figsize=(8, 5))
    sns.histplot(residuals, kde=True, bins=30)
    plt.title(title)
    plt.xlabel('Error')
    plt.ylabel('Frequency')
    plt.grid(True)
    if save_name:
        plt.savefig(os.path.join(FIG_DIR, save_name))
    plt.show()
