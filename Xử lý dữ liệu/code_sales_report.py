import pandas as pd
import os
import re

# =========================
# PATH
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_DIR = os.path.join(BASE_DIR, "database")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

INPUT_FILE = "Doanh số, doanh thu, tổng lượt thích, đánh giá.xlsx"
OUTPUT_FILE = "sales_report.xlsx"

# =========================
# 1. READ FILE
# =========================
# Đọc file từ thư mục hiện tại nếu data folder không có
if os.path.exists(os.path.join(DATA_DIR, INPUT_FILE)):
    input_path = os.path.join(DATA_DIR, INPUT_FILE)
else:
    input_path = INPUT_FILE

df_raw = pd.read_excel(input_path, header=None)

# Bỏ dòng header (dòng 0)
df = df_raw.iloc[1:].reset_index(drop=True)

# =========================
# 2. ĐẶT TÊN CỘT
# =========================
df.columns = [
    "product_id",
    "shop_id",
    "date",
    "price",
    "sales",
    "revenue",
    "likes_or_reviews_day",
    "likes_or_reviews_7d",
    "total_likes_or_reviews"
]

# =========================
# 3a. CLEAN PRODUCT ID
# =========================
df["product_id"] = (
    df["product_id"]
    .astype(str)
    .str.replace("nan", "", regex=False)
    .str.strip()
)
# =========================
# 3b. CLEAN SHOP ID
# =========================
df["shop_id"] = (
    df["shop_id"]
    .astype(str)
    .str.replace("nan", "", regex=False)
    .str.strip()
)


# =========================
# 4. CLEAN NUMBERS
# =========================
def clean_num(x):
    """Xóa ký tự không phải số, giữ dấu chấm và số"""
    if pd.isna(x):
        return None
    x = str(x)
    # Xóa ₫, ￥, dấu phẩy, khoảng trắng
    x = re.sub(r"[₫￥,\s]", "", x)
    # Giữ số và dấu chấm
    x = re.sub(r"[^\d.]", "", x)
    try:
        return float(x) if x else None
    except:
        return None


num_cols = [
    "price", "sales", "revenue",
    "likes_or_reviews_day",
    "likes_or_reviews_7d",
    "total_likes_or_reviews"
]

for col in num_cols:
    df[col] = df[col].apply(clean_num)

# =========================
# 5. RESHAPE 3 ROWS → 1 ROW
# =========================
# Cấu trúc:
# Dòng i: product_id, date, price_VND, sales_day, revenue_day, likes_day, likes_7d, total_likes
# Dòng i+1: NaN, NaN, price_CNY, sales_week, revenue_week, reviews_day, reviews_7d, total_reviews
# Dòng i+2: NaN, NaN, NaN, sales_month, revenue_month, NaN, NaN, NaN

records = []

for i in range(0, len(df), 3):
    if i + 2 >= len(df):
        break

    day_row = df.iloc[i]
    week_row = df.iloc[i + 1]
    month_row = df.iloc[i + 2]

    # Product ID và Date chỉ có ở dòng đầu
    product_id = day_row["product_id"]
    shop_id = day_row["shop_id"]
    date = day_row["date"]

    # Giá: VND ở dòng 1, CNY ở dòng 2
    price_vnd = day_row["price"]
    price_cny = week_row["price"]

    # Sales: day, week, month
    sales_day = day_row["sales"]
    sales_week = week_row["sales"]
    sales_month = month_row["sales"]

    # Revenue: day, week, month
    revenue_day = day_row["revenue"]
    revenue_week = week_row["revenue"]
    revenue_month = month_row["revenue"]

    # Likes và Reviews
    likes_day = day_row["likes_or_reviews_day"]
    reviews_day = week_row["likes_or_reviews_day"]

    likes_7d = day_row["likes_or_reviews_7d"]
    reviews_7d = week_row["likes_or_reviews_7d"]

    total_likes = day_row["total_likes_or_reviews"]
    total_reviews = week_row["total_likes_or_reviews"]

    records.append({
        "product_id": product_id,
        "shop_id": shop_id,
        "date": pd.to_datetime(date),

        "price_vnd": price_vnd,
        "price_cny": price_cny,

        "sales_day": sales_day,
        "sales_week": sales_week,
        "sales_month": sales_month,

        "revenue_day": revenue_day,
        "revenue_week": revenue_week,
        "revenue_month": revenue_month,

        "likes_day": likes_day,
        "reviews_day": reviews_day,

        "likes_7d": likes_7d,
        "reviews_7d": reviews_7d,

        "total_likes": total_likes,
        "total_reviews": total_reviews
    })

df_final = pd.DataFrame(records)

# =========================
# 6. SAVE
# =========================
out_path = os.path.join(OUT_DIR, OUTPUT_FILE)
df_final.to_excel(out_path, index=False)

print("CLEAN DỮ LIỆU THÀNH CÔNG!")
print(f"File đã lưu tại: {out_path}")
print(f"Tổng số bản ghi: {len(df_final)}")
print("\n=== 5 DÒNG ĐẦU TIÊN ===")
print(df_final.head())
print("\n=== THÔNG TIN CÁC CỘT ===")
print(df_final.info())