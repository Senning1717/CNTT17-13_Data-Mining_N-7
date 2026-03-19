"""
Tổng hợp kết quả cho báo cáo: liệt kê file bảng (CSV) và hình (PNG), đọc bảng vào DataFrame.
Dùng trong notebook 05 hoặc trước khi xuất reports/final_report.pdf.
"""
import os
import pandas as pd
from pathlib import Path


def get_results_summary(tables_dir="outputs/tables", figures_dir="outputs/figures"):
    """
    Liệt kê các file kết quả (bảng CSV, hình) để tổng hợp báo cáo.

    Parameters
    ----------
    tables_dir : str
        Thư mục chứa bảng (CSV).
    figures_dir : str
        Thư mục chứa hình (PNG, ...).

    Returns
    -------
    dict
        {'tables': [danh sách path], 'figures': [danh sách path], 'summary': str}
    """
    tables_path = Path(tables_dir)
    figures_path = Path(figures_dir)
    tables = list(tables_path.glob("*.csv")) if tables_path.exists() else []
    figures = (list(figures_path.glob("*.png")) + list(figures_path.glob("*.jpg"))) if figures_path.exists() else []

    summary_lines = [
        "=== Tổng hợp kết quả ===",
        f"Bảng (tables): {len(tables)} file",
        *[f"  - {p.name}" for p in sorted(tables)],
        f"Hình (figures): {len(figures)} file",
        *[f"  - {p.name}" for p in sorted(figures)],
    ]
    return {
        "tables": [str(p) for p in tables],
        "figures": [str(p) for p in figures],
        "summary": "\n".join(summary_lines),
    }


def load_tables_for_report(tables_dir="outputs/tables"):
    """
    Đọc các bảng CSV kết quả vào dict[filename -> DataFrame].
    Dùng để tổng hợp vào báo cáo (notebook 05 hoặc export PDF).
    """
    summary = get_results_summary(tables_dir=tables_dir, figures_dir="outputs/figures")
    result = {}
    for path in summary["tables"]:
        p = Path(path)
        if p.exists():
            try:
                result[p.stem] = pd.read_csv(p)
            except Exception:
                result[p.stem] = None
    return result


def report_artifacts_to_markdown(tables_dir="outputs/tables", figures_dir="outputs/figures"):
    """
    Tạo nội dung Markdown tóm tắt artifacts (để nhúng vào báo cáo hoặc README).
    """
    s = get_results_summary(tables_dir=tables_dir, figures_dir=figures_dir)
    lines = ["## Kết quả pipeline", ""]
    if s["tables"]:
        lines.append("### Bảng kết quả")
        for path in s["tables"]:
            lines.append(f"- `{path}`")
        lines.append("")
    if s["figures"]:
        lines.append("### Biểu đồ")
        for path in s["figures"]:
            name = Path(path).name
            lines.append(f"- {name}")
    return "\n".join(lines)
