"""
Đọc dữ liệu: load config YAML, load toàn bộ file coin_*.csv từ data/raw/, gộp theo cột (vd Close).
"""
import os
import pandas as pd
import glob
import yaml


def load_config(config_path="configs/params.yaml"):
    """
    Đọc file cấu hình (seed, đường dẫn, hyperparameters) từ params.yaml.
    """
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_all_coins(data_dir="data/raw/"):
    """
    Đọc mọi file coin_*.csv trong thư mục raw, trả về dict {Symbol: DataFrame}.
    Mỗi DataFrame có cột Date, Open, High, Low, Close, Volume (và có thể Symbol).
    """
    csv_files = glob.glob(os.path.join(data_dir, "coin_*.csv"))
    coins_dict = {}

    for file in csv_files:
        try:
            df = pd.read_csv(file)
            # Lấy mã coin từ cột Symbol hoặc từ tên file (vd coin_Bitcoin.csv → Bitcoin)
            if 'Symbol' in df.columns and len(df) > 0:
                symbol = df['Symbol'].iloc[0]
                coins_dict[symbol] = df
            else:
                filename = os.path.basename(file).replace("coin_", "").replace(".csv", "")
                coins_dict[filename] = df
        except Exception as e:
            print(f"Error loading {file}: {e}")

    print(f"Loaded {len(coins_dict)} coins from {data_dir}")
    return coins_dict


def merge_coins_by_column(coins_dict, column_name='Close'):
    """
    Gộp một cột (vd Close) của tất cả coin thành 1 bảng: mỗi cột = 1 coin, index = Date.
    Dùng để tính correlation, returns chung, hoặc chuẩn bị cho mining/forecasting.
    """
    merged_df = pd.DataFrame()
    for symbol, df in coins_dict.items():
        temp_df = df[['Date', column_name]].copy()
        temp_df['Date'] = pd.to_datetime(temp_df['Date'])
        temp_df['Date'] = temp_df['Date'].dt.normalize()
        temp_df.set_index('Date', inplace=True)
        temp_df.rename(columns={column_name: symbol}, inplace=True)

        if merged_df.empty:
            merged_df = temp_df
        else:
            merged_df = merged_df.join(temp_df, how='outer')

    merged_df.sort_index(inplace=True)
    return merged_df
