"""
Luật kết hợp (Association Rules) — tìm các coin thường xuyên biến động cùng chiều.
Dùng FPGrowth hoặc Apriori để khai phá tập phổ biến, sau đó sinh luật kết hợp (support, confidence, lift).
"""
import pandas as pd
from mlxtend.frequent_patterns import apriori, fpgrowth, association_rules


def prepare_transactions(discretized_df, target_label='Up'):
    """
    Chuẩn bị dữ liệu dạng transaction cho thuật toán luật kết hợp.
    discretized_df: df có các n-cột là coin, các dòng là index theo Date.
                    Giá trị trong df là 'Up', 'Down', ...
    Mục tiêu: Chuyển df thành True/False (One-hot encoded) cho các trạng thái.
              Ví dụ: chỉ quan tâm đến trạng thái 'Up' để xem các coin nào hay cùng tăng.
    """
    # So sánh từng ô với target_label → True nếu trạng thái là 'Up', False nếu 'Down'
    transaction_matrix = (discretized_df == target_label)
    return transaction_matrix


def mine_association_rules(transaction_df, min_support=0.05, min_confidence=0.5, metric='lift', min_metric_val=1.0, use_fpgrowth=True):
    """
    Tìm các tập phổ biến (frequent itemsets) và sinh luật kết hợp.
    - min_support: tỉ lệ giao dịch chứa tập đó (vd 0.05 = 5%).
    - min_confidence: độ tin cậy luật (antecedent → consequent).
    - use_fpgrowth: True dùng FPGrowth (nhanh), False dùng Apriori.
    """
    # Bước 1: Tìm tập phổ biến (các tổ hợp coin xuất hiện đủ thường xuyên)
    if use_fpgrowth:
        frequent_itemsets = fpgrowth(transaction_df, min_support=min_support, use_colnames=True)
    else:
        frequent_itemsets = apriori(transaction_df, min_support=min_support, use_colnames=True)

    if frequent_itemsets.empty:
        return pd.DataFrame()

    # Bước 2: Sinh luật kết hợp từ tập phổ biến (support, confidence, lift, ...)
    rules = association_rules(frequent_itemsets, metric=metric, min_threshold=min_metric_val)
    # Sắp xếp để luật quan trọng (support/confidence cao) lên trước
    if not rules.empty:
        rules.sort_values(['support', 'confidence'], ascending=[False, False], inplace=True)

    return rules


def compare_rules_by_regime(rules_high_vol, rules_low_vol):
    """
    (Tuỳ chọn) So sánh top luật giữa 2 thời kỳ biến động (High vs Low Volatility).
    Dùng khi làm nhánh thay thế / so sánh theo regime.
    """
    print(f"Number of rules in High Volatility regime: {len(rules_high_vol)}")
    print(f"Number of rules in Low Volatility regime: {len(rules_low_vol)}")
    return rules_high_vol.head(10), rules_low_vol.head(10)
