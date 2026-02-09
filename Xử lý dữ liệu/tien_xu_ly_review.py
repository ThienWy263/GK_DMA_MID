import pandas as pd
import numpy as np
import os

# ==================================================
# 0. LOAD DATA
# ==================================================
INPUT_PATH = r"database\reviews_all_products.xlsx"
OUTPUT_DIR = "dataset_tienxl"
OUTPUT_FILE = "review_clean.xlsx"

df = pd.read_excel(INPUT_PATH)

print("=== SHAPE BAN ĐẦU ===")
print(df.shape)
print(df.head())

# ==================================================
# 1. CHUẨN HÓA TÊN CỘT
# ==================================================
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

print("\n=== CÁC CỘT SAU CHUẨN HÓA ===")
print(df.columns.tolist())

# ==================================================
# 2. CHUẨN HÓA KIỂU DỮ LIỆU
# ==================================================
# Thời gian
if "review_time" in df.columns:
    df["review_time"] = pd.to_datetime(df["review_time"], errors="coerce")

# Rating
if "rating" in df.columns:
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

# ==================================================
# 3. DUPLICATE
# Logic: cùng product_id + user + nội dung review
# ==================================================
subset_cols = [c for c in ["product_id", "user_id", "content"] if c in df.columns]

dup_count = df.duplicated(subset=subset_cols).sum()
print("\n=== DUPLICATE CHECK ===")
print("Số dòng trùng:", dup_count)

df = df.drop_duplicates(subset=subset_cols)
print("Shape sau khi bỏ duplicate:", df.shape)

# ==================================================
# 4. MISSING VALUE (XỬ LÝ CÓ CHỌN LỌC)
# ==================================================
print("\n=== TỶ LỆ MISSING TRƯỚC XỬ LÝ ===")
print(df.isna().mean().sort_values(ascending=False))

# Rating thiếu -> bỏ (không dùng được)
if "rating" in df.columns:
    df = df[df["rating"].notna()]

# Nội dung review thiếu -> giữ (fill rỗng)
if "content" in df.columns:
    df["content"] = df["content"].fillna("")

print("\n=== TỶ LỆ MISSING SAU XỬ LÝ ===")
print(df.isna().mean().sort_values(ascending=False))

# ==================================================
# 5. CHUẨN HÓA KIỂU THEO NGHIỆP VỤ
# ==================================================
# Rating -> int
if "rating" in df.columns:
    df["rating"] = df["rating"].astype(int)

# ==================================================
# 6. LƯU DATASET SAU TIỀN XỬ LÝ
# ==================================================
os.makedirs(OUTPUT_DIR, exist_ok=True)
output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)

df.to_excel(output_path, index=False)

print("\n HOÀN TẤT TIỀN XỬ LÝ REVIEW")
print("File đã lưu:", output_path)
print("Shape cuối:", df.shape)
