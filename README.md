# Dự báo giá/biến động crypto (Đề tài 14)

## Mục tiêu
Dự báo giá và biến động của thị trường tiền điện tử dựa trên dữ liệu lịch sử: luật kết hợp (coin biến động cùng chiều), phân cụm theo risk/return, và mô hình chuỗi thời gian (ARIMA/ETS) với baseline naive.

---

## Nguồn dữ liệu

- **Dataset:** [Cryptocurrency Historical Prices](https://www.kaggle.com/datasets/sudalairajkumar/cryptocurrencypricehistory) (Kaggle, SRK / CoinMarketCap).
- **Cách tải:** Đăng nhập Kaggle → vào link trên → bấm **Download**. Giải nén và đặt các file CSV (dạng `coin_*.csv`, ví dụ `coin_Bitcoin.csv`, `coin_Ethereum.csv`) vào thư mục **`data/raw/`**.
- **Lưu ý:** Pipeline đọc mọi file `coin_*.csv` trong `data/raw/`. Nếu tên file khác (vd. `bitcoin.csv`), đổi thành `coin_<Tên>.csv` hoặc chỉ copy đúng các file `coin_*.csv` từ bộ dữ liệu Kaggle.

---

## Data dictionary (bảng dữ liệu gốc)

| Cột      | Ý nghĩa                         | Đơn vị / Ghi chú                    |
|----------|----------------------------------|-------------------------------------|
| `Date`   | Ngày giao dịch                   | YYYY-MM-DD                          |
| `Open`   | Giá mở cửa                       | USD                                 |
| `High`   | Giá cao nhất trong ngày          | USD                                 |
| `Low`    | Giá thấp nhất trong ngày        | USD                                 |
| `Close`  | Giá đóng cửa                     | USD — **biến mục tiêu dự báo**      |
| `Volume` | Khối lượng giao dịch             | USD (hoặc đơn vị theo dataset)      |
| `Symbol` | Mã coin (nếu có trong file)      | VD: BTC, ETH                        |

- **Target / biến dự báo:** Giá đóng cửa (`Close`) hoặc lợi nhuận (return) suy ra từ `Close` (dùng cho forecasting và phân tích).
- **Rủi ro cần lưu ý:** Chuỗi thời gian — cần **split theo thời gian** và **walk-forward** để tránh data leakage; không shuffle ngẫu nhiên.

---

## Yêu cầu đề tài 14 (tóm tắt)

| Thành phần              | Nội dung |
|--------------------------|----------|
| **Luật kết hợp**         | Rời rạc hoá trạng thái (up/down). Tìm coin biến động cùng; top luật + (khuyến nghị: so sánh theo regime). |
| **Phân cụm**             | Phân cụm coin theo volatility/return/indicators; chuẩn hoá; profiling cụm (majors, high-risk...). |
| **Chuỗi thời gian**      | Dự báo price/return; split theo thời gian, walk-forward; baseline naive; ARIMA/ETS; metric MAE/RMSE + residual. |
| **Phân lớp / Bán giám sát** | Không yêu cầu (đã loại bỏ). |

---

## Cấu trúc thư mục

```
├── configs/params.yaml      # Seed, đường dẫn, hyperparameters
├── data/
│   ├── raw/                 # CSV gốc (coin_*.csv) — không commit nếu quá lớn
│   └── processed/           # Parquet sau tiền xử lý
├── notebooks/               # 01_eda → 05_evaluation_report
├── src/                     # Code chính (data, features, mining, models, evaluation, visualization)
├── scripts/run_pipeline.py  # Chạy toàn bộ pipeline
├── outputs/
│   ├── figures/             # Biểu đồ
│   ├── tables/              # Bảng kết quả (CSV)
│   ├── models/              # Mô hình lưu (nếu có)
│   └── executed_notebooks/  # Notebook đã chạy (kết quả pipeline)
├── reports/                 # Báo cáo cuối (vd. final_report.pdf), cùng cấp với outputs/
├── requirements.txt
└── README.md
```

---

## Hướng dẫn chạy (reproducible)

### 0. Yêu cầu môi trường

- **Python:** 3.8 trở lên (đã test trên 3.10).  
- **Hệ điều hành:** Windows / Linux / macOS đều chạy được.  
- Khuyến nghị tạo **virtualenv/conda env riêng** cho project.

Ví dụ tạo môi trường ảo và kích hoạt:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate
```

### 1. Cài đặt phụ thuộc

Đứng ở thư mục gốc (nơi có `requirements.txt`):

```bash
pip install -r requirements.txt
```

Nếu dùng conda:

```bash
conda create -n crypto-mining python=3.10
conda activate crypto-mining
pip install -r requirements.txt
```

### 2. Chuẩn bị dữ liệu

1. Tải dataset từ [Kaggle](https://www.kaggle.com/datasets/sudalairajkumar/cryptocurrencypricehistory).  
2. Giải nén, copy các file `coin_*.csv` (vd. `coin_Bitcoin.csv`, `coin_Ethereum.csv`, …) vào thư mục **`data/raw/`**.  
3. Mở `configs/params.yaml` để kiểm tra:
   - Đường dẫn tới `data/raw/`, `data/processed/`, `outputs/` đã đúng (mặc định là thư mục con trong project).

> Lưu ý: các thư mục `data/` và `outputs/` **không được commit lên GitHub**. Khi người khác clone repo, họ cần lặp lại bước chuẩn bị dữ liệu này rồi mới chạy được.

### 3. Chạy toàn bộ pipeline

Từ thư mục gốc của project:

```bash
python scripts/run_pipeline.py
```

Pipeline sẽ:

- Thực thi lần lượt các notebook:
  - `01_eda.ipynb` – EDA và kiểm tra dữ liệu.  
  - `02_preprocess_feature.ipynb` – tiền xử lý, tạo biến, rời rạc hóa Up/Down.  
  - `03_mining_or_clustering.ipynb` – luật kết hợp + phân cụm.  
  - `04_modeling.ipynb` – mô hình chuỗi thời gian (Naive, ARIMA, ETS, Walk-Forward).  
  - `05_evaluation_report.ipynb` – tổng hợp kết quả và insight.  
- Lưu notebook đã chạy vào **`outputs/executed_notebooks/`**.  
- Sinh biểu đồ vào **`outputs/figures/`** và bảng số liệu vào **`outputs/tables/`**.

Nếu lệnh báo lỗi tại notebook nào, có thể mở trực tiếp notebook đó trong thư mục `notebooks/`, chạy và sửa lỗi, sau đó chạy lại `python scripts/run_pipeline.py`.

### 4. Chạy từng phần (tuỳ chọn)

Trong trường hợp chỉ muốn thử một phần:

- Bước 1: chạy `01_eda.ipynb` và `02_preprocess_feature.ipynb` để tạo `data/processed/*.parquet`.  
- Bước 2: chạy `03_mining_or_clustering.ipynb` để sinh luật kết hợp, phân cụm và các file trong `outputs/tables`, `outputs/figures`.  
- Bước 3: chạy `04_modeling.ipynb` (forecasting) rồi `05_evaluation_report.ipynb` (báo cáo).

Kết quả cuối vẫn được lưu trữ trong `outputs/` giống như khi chạy pipeline.

### 5. Báo cáo PDF

- Sau khi chạy xong pipeline, chuyển báo cáo thành PDF và đặt vào **`reports/`** (vd. `reports/final_report.pdf`).  
- Xem chi tiết mục **"Chuyển kết quả thành PDF"** bên dưới.

---

## Chuyển kết quả thành PDF và đặt vào `reports/`

Sau khi đã có kết quả trong `outputs/` và notebook đã chạy trong `outputs/executed_notebooks/`, làm một trong các cách sau để có file PDF trong **`reports/`**.

### Cách 1: Tự động xuất HTML rồi in PDF (khuyến nghị, không cần cài LaTeX)

1. Cài thêm (nếu chưa có): `pip install nbconvert`
2. Chạy script xuất báo cáo:
   ```bash
   python scripts/export_report_to_pdf.py
   ```
   Script sẽ tạo **`reports/final_report.html`** từ notebook đánh giá đã chạy.
3. Mở file **`reports/final_report.html`** bằng trình duyệt (Chrome hoặc Edge).
4. Trong trình duyệt: **Ctrl + P** (hoặc Cmd + P trên Mac) → chọn **"Lưu dưới dạng PDF"** / **"Save as PDF"** → chọn thư mục **`reports/`**, đặt tên **`final_report.pdf`** → Lưu.

---

## Tái lập kết quả

Sau khi cài đặt, cấu hình đường dẫn trong `configs/params.yaml` và đặt dữ liệu vào `data/raw/`, chạy `python scripts/run_pipeline.py` sẽ tạo lại các file trong `outputs/` và notebook đã chạy trong `outputs/executed_notebooks/`, tương ứng với nội dung báo cáo.
