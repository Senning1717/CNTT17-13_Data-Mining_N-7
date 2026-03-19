"""
Làm sạch dữ liệu: xử lý missing, duplicate, và lọc coin có quá ít dữ liệu.
"""
import pandas as pd
import numpy as np


def clean_coin_data(df):
    """
    Làm sạch từng bảng 1 coin: ép kiểu Date, sắp xếp, bỏ trùng ngày, điền missing (ffill/bfill).
    """
    df = df.copy()
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'])
        df.sort_values('Date', inplace=True)
        # Một ngày chỉ giữ 1 dòng (nếu có trùng)
        df.drop_duplicates(subset=['Date'], keep='last', inplace=True)
        # Điền NaN: trước dùng giá trước đó (ffill), đầu chuỗi dùng giá sau (bfill)
        df.ffill(inplace=True)
        df.bfill(inplace=True)

    return df


def process_merged_data(merged_df):
    """
    Xử lý bảng đã gộp nhiều coin: bỏ các coin thiếu > 30% ngày, điền missing theo thời gian.
    merged_df: index = Date, mỗi cột = 1 coin.
    """
    # Chỉ giữ coin có ít nhất 70% số ngày có dữ liệu
    threshold = int(len(merged_df) * 0.7)
    merged_df = merged_df.dropna(axis=1, thresh=threshold)
    # Điền ô trống theo thời gian (forward rồi backward)
    merged_df = merged_df.ffill().bfill()

    return merged_df
