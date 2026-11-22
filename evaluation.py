import os
import kagglehub
import pandas as pd

# =========================
# 1. Download dataset
# =========================
path = kagglehub.dataset_download("stuker/league-of-legends-msi-2026")
print("Path to dataset files:", path)

# Melihat isi folder dataset
files = os.listdir(path)
print("Isi folder dataset:")
print(files)

# Ambil semua file CSV di folder dataset
csv_files = [f for f in files if f.lower().endswith(".csv")]
if not csv_files:
    raise SystemExit("Tidak ada file CSV di dataset ini.")

# =========================
# 2. Proses setiap file CSV
# =========================
for nama_file in csv_files:
    print("\n" + "=" * 60)
    print("FILE:", nama_file)
    print("=" * 60)

    # --- Input & Pembacaan Data ---
    # sep=None + engine="python" -> pandas mendeteksi pemisah (, atau ;) otomatis
    df = pd.read_csv(os.path.join(path, nama_file), sep=None, engine="python")
    print("Shape (baris, kolom):", df.shape)
    print(df.head())

    # --- Pembersihan Data (Data Cleansing) ---
    print("\nMissing values per kolom:")
    print(df.isna().sum())

    # Hapus spasi berlebih di semua kolom teks
    for kolom in df.select_dtypes(include="object").columns:
        df[kolom] = df[kolom].str.strip()

    # Hapus baris duplikat (setelah strip)
    sebelum = len(df)
    df = df.drop_duplicates()
    print(f"\nDuplikat dihapus: {sebelum - len(df)} baris")

    # Ringkasan statistik kolom numerik
    print("\nRingkasan statistik:")
    print(df.describe())

    # Simpan hasil bersih
    output = f"clean_{nama_file}"
    df.to_csv(output, index=False)
    print(f"\nData bersih disimpan ke: {output}")