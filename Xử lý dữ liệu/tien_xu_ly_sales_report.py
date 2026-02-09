import pandas as pd
import numpy as np
import os

# ==================================================
# 0. LOAD DATA
# ==================================================
INPUT_PATH = r"database\sales_report.xlsx"
OUTPUT_DIR = "dataset_tienxl"
OUTPUT_FILE = "sales_report_clean.xlsx"

if not os.path.exists(INPUT_PATH):
    print(f"Lỗi: Không tìm thấy file tại {INPUT_PATH}")
    exit()

df = pd.read_excel(INPUT_PATH)

print("=== SHAPE BAN ĐẦU ===")
print(df.shape)
print("\n=== 5 DÒNG ĐẦU ===")
print(df.head())

# ==================================================
# 1. CHUẨN HÓA KIỂU DỮ LIỆU
# ==================================================
# Date
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["date"]) # Loại bỏ dòng không có ngày hợp lệ

# Numeric columns
num_cols = [
    "price_vnd", "price_cny",
    "sales_day", "sales_week", "sales_month",
    "revenue_day", "revenue_week", "revenue_month",
    "likes_day", "likes_7d",
    "reviews_day", "reviews_7d",
    "total_likes", "total_reviews"
]

for col in num_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("\n=== KIỂU DỮ LIỆU SAU CHUẨN HÓA ===")
print(df.dtypes)

# ==================================================
# 2. DUPLICATE
# ==================================================
dup_count = df.duplicated(subset=["shop_id", "product_id", "date"]).sum()
print("\n=== DUPLICATE CHECK ===")
print("Số dòng trùng (shop_id, product_id, date):", dup_count)

df = df.drop_duplicates(subset=["shop_id", "product_id", "date"], keep="last")
print("Shape sau khi bỏ duplicate:", df.shape)

# ==================================================
# 3. MISSING VALUE
# ==================================================
print("\n=== TỶ LỆ MISSING TRƯỚC XỬ LÝ ===")
print(df.isna().mean().sort_values(ascending=False))

# Các nhóm cột cần fill 0
fill_zero_cols = [
    "sales_day", "sales_week", "sales_month",
    "revenue_day", "revenue_week", "revenue_month",
    "likes_day", "likes_7d", "reviews_day", "reviews_7d",
    "total_likes", "total_reviews"
]

df[fill_zero_cols] = df[fill_zero_cols].fillna(0)

# Xử lý giá (Price) bằng trung vị để tránh giá bằng 0 làm sai lệch thống kê
df["price_vnd"] = df["price_vnd"].fillna(df["price_vnd"].median())
df["price_cny"] = df["price_cny"].fillna(df["price_cny"].median())

print("\n=== TỶ LỆ MISSING SAU XỬ LÝ ===")
print(df.isna().mean().sort_values(ascending=False))

# ==================================================
# 4. ÉP KIỂU DỮ LIỆU (OPTIMIZE)
# ==================================================
# Ép kiểu số nguyên cho các cột đếm
int_cols = [
    "sales_day", "sales_week", "sales_month",
    "likes_day", "likes_7d", "reviews_day", "reviews_7d",
    "total_likes", "total_reviews"
]
df[int_cols] = df[int_cols].astype(int)

# Ép kiểu float cho doanh thu và giá
float_cols = ["revenue_day", "revenue_week", "revenue_month", "price_vnd", "price_cny"]
df[float_cols] = df[float_cols].astype(float)

# ==================================================
# 5. LƯU DATASET SAU TIỀN XỬ LÝ
# ==================================================
os.makedirs(OUTPUT_DIR, exist_ok=True)
output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)

df.to_excel(output_path, index=False)

print("\n=== HOÀN TẤT TIỀN XỬ LÝ ===")
print("File đã lưu:", output_path)
print("Shape cuối:", df.shape)
print("\n=== 5 DÒNG DỮ LIỆU SẠCH ĐẦU TIÊN ===")
print(df.head())