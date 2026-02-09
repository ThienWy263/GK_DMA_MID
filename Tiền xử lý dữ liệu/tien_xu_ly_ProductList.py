import pandas as pd
import numpy as np
import os

# ==================== CẤU HÌNH ====================
INPUT_DIR = 'database/'
OUTPUT_DIR = 'dataset_tienxl/'
INPUT_FILE = 'ProductList.xlsx'
OUTPUT_FILE = 'ProductList_clean.xlsx'

# ==================== 1. LOAD DATA ====================
print("=" * 60)
print("1. ĐANG TẢI DỮ LIỆU...")
print("=" * 60)

file_path = os.path.join(INPUT_DIR, INPUT_FILE)
df = pd.read_excel(file_path)

print(f" Đã tải: {INPUT_FILE}")
print(f"  Số dòng: {df.shape[0]}")
print(f"  Số cột: {df.shape[1]}")
print(f"  Các cột: {df.columns.tolist()}\n")

# ==================== 2. KIỂM TRA MISSING VALUES ====================
print("=" * 60)
print("2. KIỂM TRA MISSING VALUES")
print("=" * 60)

missing = df.isnull().sum()
missing_pct = (missing / len(df) * 100).round(2)

missing_info = pd.DataFrame({
    'Cột': missing.index,
    'Số lượng thiếu': missing.values,
    'Tỷ lệ %': missing_pct.values
})

missing_info = missing_info[missing_info['Số lượng thiếu'] > 0]

if len(missing_info) > 0:
    print(missing_info.to_string(index=False))
else:
    print(" Không có giá trị thiếu!")

print()

# ==================== 3. XỬ LÝ MISSING VALUES ====================
print("=" * 60)
print("3. XỬ LÝ MISSING VALUES")
print("=" * 60)

for col in df.columns:
    missing_count = df[col].isnull().sum()

    if missing_count > 0:
        if df[col].dtype in ['int64', 'float64']:
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            print(f" {col}: Điền {missing_count} giá trị bằng median = {median_val}")
        else:
            mode_val = df[col].mode()[0] if not df[col].mode().empty else 'Unknown'
            df[col] = df[col].fillna(mode_val)
            print(f" {col}: Điền {missing_count} giá trị bằng '{mode_val}'")

print(f"\n Tổng missing sau xử lý: {df.isnull().sum().sum()}\n")

# ==================== 4. PHÂN LOẠI NHÓM BÁNH (CUSTOM) ====================
print("=" * 60)
print("4. PHÂN LOẠI NHÓM BÁNH")
print("=" * 60)

def classify_product_type(product_name):
    if not isinstance(product_name, str):
        return 999

    name = product_name.lower()

    if 'cốm' in name:
        return 101
    elif 'chả' in name:
        return 102
    elif 'khảo' in name:
        return 103
    elif 'phu thê' in name or 'xu xê' in name:
        return 104
    elif 'kẹo' in name:
        return 105
    else:
        return 999

# Tạo mã nhóm bánh
df['product_type_code'] = df['Product Name'].apply(classify_product_type)

# Map tên nhóm bánh
product_type_labels = {
    101: 'Bánh cốm',
    102: 'Bánh chả',
    103: 'Bánh khảo',
    104: 'Bánh phu thê',
    105: 'Kẹo dồi lạc',
    999: 'Khác'
}

df['product_type_name'] = df['product_type_code'].map(product_type_labels)

# Phân bố nhóm bánh
print("Phân bố sản phẩm theo nhóm bánh:")
dist = df['product_type_code'].value_counts().sort_index()
for code, count in dist.items():
    pct = count / len(df) * 100
    print(f"  {code} - {product_type_labels[code]}: {count} sản phẩm ({pct:.1f}%)")

print()

# ==================== 5. LƯU DỮ LIỆU ====================
print("=" * 60)
print("5. LƯU DỮ LIỆU")
print("=" * 60)

os.makedirs(OUTPUT_DIR, exist_ok=True)
output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)

df.to_excel(output_path, index=False)

print(f" Đã lưu file: {output_path}")
print(f"  Số dòng: {df.shape[0]}")
print(f"  Số cột: {df.shape[1]}\n")

# ==================== TỔNG KẾT ====================
print("=" * 60)
print("TỔNG KẾT TIỀN XỬ LÝ")
print("=" * 60)
print(f"Tổng số sản phẩm: {len(df)}")
print(f"Tổng số cột: {len(df.columns)}")
print("Cột mới thêm:")
print("  - product_type_code")
print("  - product_type_name")
print(f"Missing values còn lại: {df.isnull().sum().sum()}")

print("\n" + "=" * 60)
print(" HOÀN THÀNH TIỀN XỬ LÝ DỮ LIỆU!")
print("=" * 60)

print("\n5 dòng đầu dữ liệu sau tiền xử lý:")
print(df[['product_id', 'Product Name',
          'product_type_code', 'product_type_name',
          'Rating Star', 'Rating Count']].head())
