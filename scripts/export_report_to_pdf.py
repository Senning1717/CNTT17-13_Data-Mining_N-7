"""
Xuất báo cáo từ executed_05_evaluation_report.ipynb ra HTML.
Cách chạy: python scripts/export_report_to_pdf.py

Sau khi có HTML, mở bằng Chrome/Edge → Ctrl+P → Lưu dưới dạng PDF.
"""
import os
import sys
import io

# Fix encoding trên Windows
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ('utf-8', 'utf8'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def main():
    script_dir   = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, ".."))

    notebook_path = os.path.join(project_root, "outputs", "executed_notebooks",
                                 "executed_05_evaluation_report.ipynb")
    reports_dir   = os.path.join(project_root, "reports")
    output_html   = os.path.join(reports_dir, "final_report.html")

    if not os.path.exists(notebook_path):
        print(f"[!] Khong tim thay notebook: {notebook_path}")
        print("    Chay pipeline truoc: python scripts/run_pipeline.py")
        sys.exit(1)

    os.makedirs(reports_dir, exist_ok=True)

    try:
        import nbformat
        from nbconvert import HTMLExporter
        from nbconvert.writers import FilesWriter
    except ImportError as e:
        print(f"[!] Thieu thu vien: {e}")
        print("    Cai dat: pip install nbconvert nbformat")
        sys.exit(1)

    print("[*] Dang doc notebook da chay...")
    with open(notebook_path, "r", encoding="utf-8") as f:
        nb = nbformat.read(f, as_version=4)

    print("[*] Dang xuat ra HTML...")
    exporter = HTMLExporter()
    exporter.template_name = "classic"

    # Nhúng CSS in ấn để PDF đẹp hơn khi dùng Ctrl+P
    extra_css = """
<style>
  @media print {
    .jp-CodeCell .jp-Cell-inputWrapper { display: none !important; }
    body { font-size: 11pt; }
    h1 { font-size: 18pt; page-break-before: always; }
    h2 { font-size: 14pt; }
    pre, .jp-OutputArea-output { font-size: 9pt; }
    img { max-width: 100%; page-break-inside: avoid; }
    table { page-break-inside: avoid; font-size: 9pt; }
  }
  /* Giao dien dep hon khi xem HTML */
  body { font-family: 'Segoe UI', Arial, sans-serif; }
  h1 { color: #1a237e; border-bottom: 2px solid #1a237e; padding-bottom: 6px; }
  h2 { color: #283593; margin-top: 30px; }
  .jp-MarkdownCell { background: #f8f9ff; border-left: 4px solid #3f51b5;
                     padding: 8px 16px; margin: 8px 0; border-radius: 4px; }
  pre { background: #f5f5f5; padding: 10px; border-radius: 4px;
        border: 1px solid #e0e0e0; overflow-x: auto; }
</style>
"""

    (body, resources) = exporter.from_notebook_node(nb)

    # Chèn CSS tùy chỉnh vào <head>
    body = body.replace("</head>", extra_css + "\n</head>", 1)

    with open(output_html, "w", encoding="utf-8") as f:
        f.write(body)

    print(f"[+] Da tao: {output_html}")



if __name__ == "__main__":
    main()
