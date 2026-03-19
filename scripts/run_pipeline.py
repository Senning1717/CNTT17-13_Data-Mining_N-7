"""
Chạy toàn bộ pipeline: thực thi các notebook 01 -> 05 bằng Papermill.
Cách chạy: python scripts/run_pipeline.py
"""
import papermill as pm
import os
import sys
import io

# Tránh UnicodeEncodeError khi in tiếng Việt trên Windows (cp1252)
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ('utf-8', 'utf8'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
if sys.stderr.encoding and sys.stderr.encoding.lower() not in ('utf-8', 'utf8'):
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def run_pipeline():
    """
    Thực thi toàn bộ các Jupyter Notebooks trong thư mục `notebooks`
    theo thứ tự (01 -> 05). Kết quả notebook đã chạy lưu ở `outputs/executed_notebooks/`.
    Báo cáo PDF (nếu có) đặt trong `outputs/reports/`.
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, ".."))
    notebook_dir = os.path.join(script_dir, "..", "notebooks")
    output_dir = os.path.join(script_dir, "..", "outputs", "executed_notebooks")

    os.makedirs(output_dir, exist_ok=True)

    notebooks = [
        "01_eda.ipynb",
        "02_preprocess_feature.ipynb",
        "03_mining_or_clustering.ipynb",
        "04_modeling.ipynb",
        "05_evaluation_report.ipynb",
    ]

    print("=" * 60)
    print("BẮT ĐẦU CHẠY PIPELINE (notebooks 01 -> 05)")
    print("=" * 60)

    for nb in notebooks:
        input_path = os.path.join(notebook_dir, nb)
        output_path = os.path.join(output_dir, f"executed_{nb}")

        if not os.path.exists(input_path):
            print(f"[!] Không tìm thấy {input_path}. Bỏ qua...")
            continue

        print(f"[*] Đang thực thi {nb}...")
        try:
            pm.execute_notebook(
                input_path,
                output_path,
                cwd=os.path.abspath(notebook_dir),
                log_output=True,
            )
            print(f"[+] Thành công: {output_path}\n")
        except Exception as e:
            print(f"[-] LỖI tại {nb}:\n{e}")
            sys.exit(1)

    print("=" * 60)
    print("HOÀN TẤT! Notebook đã chạy: outputs/executed_notebooks/")
    print("=" * 60)

    # Tự động xuất báo cáo HTML
    print("\n[*] Dang xuat bao cao HTML...")
    export_script = os.path.join(script_dir, "export_report_to_pdf.py")
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, export_script],
            capture_output=True, text=True, encoding="utf-8"
        )
        if result.returncode == 0:
            print(result.stdout)
        else:
            print(f"[!] Export HTML gap loi:\n{result.stderr}")
    except Exception as e:
        print(f"[!] Khong the chay export script: {e}")


if __name__ == "__main__":
    run_pipeline()
