import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_DIR = os.path.join(BASE_DIR, "database")

os.makedirs(DB_DIR, exist_ok=True)


def is_review_file(file_path):
    """
    Kiểm tra file có phải dạng review không
    """
    try:
        preview = pd.read_excel(file_path, header=None, nrows=3)
        row0 = preview.iloc[0].astype(str).str.lower().tolist()
        row1 = preview.iloc[1].astype(str).str.lower().tolist()

        return (
            "product" in row0
            and "id" in row1
            and "reviews" in row0
        )
    except:
        return False


def fix_review_file(file_path):
    df_raw = pd.read_excel(file_path, header=None)

    # Header ở dòng 1
    columns = df_raw.iloc[1].tolist()
    columns[-1] = "responded"

    # Data từ dòng 3
    df = df_raw.iloc[3:].copy()
    df.columns = columns

    # Forward fill id
    if "id" in df.columns:
        df["id"] = df["id"].ffill().astype(str)

        # ===== TÁCH shop_id & product_id =====
        df["shop_id"] = df["id"].str.split("_").str[0]
        df["product_id"] = df["id"].str.split("_").str[1]

    # ===== CHỈ GIỮ CỘT CHUẨN =====
    STANDARD_COLS = [
        "shop_id",
        "product_id",
        "username",
        "rating",
        "review_time",
        "content",
        "seller_response",
        "responded"
    ]

    df_clean = pd.DataFrame()

    for col in STANDARD_COLS:
        if col in df.columns:
            df_clean[col] = (
                df[col].iloc[:, 0]
                if isinstance(df[col], pd.DataFrame)
                else df[col]
            )
        else:
            df_clean[col] = None

    return df_clean




excel_files = [
    f for f in os.listdir(DATA_DIR)
    if f.endswith(".xls") or f.endswith(".xlsx")
]

print(f" Tổng file Excel: {len(excel_files)}")

all_dfs = []
used_files = []

for file in excel_files:
    file_path = os.path.join(DATA_DIR, file)

    if not is_review_file(file_path):
        print(f"Bỏ qua (không phải review): {file}")
        continue

    print(f"\nFix review file: {file}")
    df = fix_review_file(file_path)

    clean_name = "clean_" + os.path.splitext(file)[0] + ".xlsx"
    clean_path = os.path.join(DB_DIR, clean_name)
    df.to_excel(clean_path, index=False)

    print(f"Đã lưu: {clean_name} | shape={df.shape}")

    all_dfs.append(df)
    used_files.append(file)


# ===== GỘP =====
if not all_dfs:
    raise ValueError(" Không có file review hợp lệ nào!")

df_all = pd.concat(all_dfs, ignore_index=True)

output_all = os.path.join(DB_DIR, "reviews_all_products.xlsx")
df_all.to_excel(output_all, index=False)

print("\n HOÀN TẤT!")
print("Số file review đã xử lý:", len(used_files))
print(" Tổng số review:", len(df_all))
print(" File gộp:", output_all)
