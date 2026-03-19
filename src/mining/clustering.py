"""
Phân cụm (Clustering) — gom các coin theo đặc trưng Mean Return và Mean Volatility.
Dùng KMeans + StandardScaler; có đánh giá Silhouette và Davies-Bouldin Index.
"""
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, silhouette_samples, davies_bouldin_score


def prepare_clustering_features(merged_close_df, merged_returns_df, merged_volatility_df):
    """
    Tổng hợp đặc trưng để phân cụm: mỗi dòng = 1 coin, cột = Mean_Return, Mean_Volatility.
    Dùng cho KMeans để nhóm coin theo "lợi nhuận trung bình" và "độ biến động".
    """
    # Lợi nhuận trung bình theo ngày (mỗi cột = 1 coin)
    mean_ret = merged_returns_df.mean()
    # Độ biến động trung bình (annualized) theo coin
    mean_vol = merged_volatility_df.mean()

    features_df = pd.DataFrame({
        'Mean_Return': mean_ret,
        'Mean_Volatility': mean_vol
    })
    features_df.dropna(inplace=True)
    return features_df


def cluster_coins(features_df, n_clusters=4, random_state=42):
    """
    Chạy KMeans: chuẩn hoá dữ liệu → gán nhãn cụm cho từng coin.
    Trả về dataframe có thêm cột Cluster, mô hình KMeans và scaler (để dùng lại).
    """
    # Chuẩn hoá để các đơn vị (return vs volatility) không chênh lệch quá lớn
    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(features_df)

    kmeans = KMeans(n_clusters=n_clusters, random_state=random_state, n_init='auto')
    labels = kmeans.fit_predict(scaled_data)

    result_df = features_df.copy()
    result_df['Cluster'] = labels

    return result_df, kmeans, scaler


def profile_clusters(clustered_df):
    """
    Thống kê mô tả từng cụm (mean return, mean volatility, số lượng coin) để đặt tên cụm
    (vd: High-risk/High-return, Low-volatility/Safe).
    """
    profile = clustered_df.groupby('Cluster').mean()
    profile['Count'] = clustered_df.groupby('Cluster').size()
    return profile


def evaluate_clustering(scaled_data, labels, metric='both'):
    """
    Đánh giá chất lượng phân cụm:
    - Silhouette: [-1, 1], càng cao càng tốt (cụm rõ ràng, tách biệt).
    - Davies-Bouldin: >= 0, càng thấp càng tốt (cụm gọn và tách xa nhau).
    """
    result = {}
    n_clusters = len(np.unique(labels))

    if metric in ('silhouette', 'both') and n_clusters >= 2 and n_clusters < scaled_data.shape[0]:
        result['silhouette'] = silhouette_score(scaled_data, labels, metric='euclidean')
    if metric in ('dbi', 'both') and n_clusters >= 2:
        result['davies_bouldin'] = davies_bouldin_score(scaled_data, labels)
    return result


def evaluate_clustering_silhouette_samples(scaled_data, labels):
    """
    Silhouette từng điểm dữ liệu (để vẽ biểu đồ phân bố theo cụm).
    """
    return silhouette_samples(scaled_data, labels, metric='euclidean')
