
import os
import kagglehub
import pandas as pd

# ==================================
# LANGKAH 1: DOWNLOAD DATASET
# ==================================

path = kagglehub.dataset_download(
    "stuker/league-of-legends-msi-2026"
)

print("Dataset berhasil didownload!")
print("Lokasi:", path)


# ==================================
# LANGKAH 2: MEMBUAT FOLDER
# ==================================

folder_output = "hasil_pengolahan"

os.makedirs(folder_output, exist_ok=True)

print("Folder penyimpanan berhasil dibuat!")


# ==================================
# LANGKAH 3: MENCARI FILE CSV
# ==================================

files = os.listdir(path)

csv_files = [
    f for f in files
    if f.lower().endswith(".csv")
]

print("Daftar file CSV:", csv_files)

if not csv_files:
    raise SystemExit("Tidak ditemukan file CSV!")


# ==================================
# LANGKAH 4: MEMBACA DATA
# ==================================

nama_file = csv_files[0]

df = pd.read_csv(
    os.path.join(path, nama_file),
    sep=None,
    engine="python"
)

print("\nData berhasil dibaca!")
print(df.head())

print("\nUkuran data:", df.shape)


# ==================================
# LANGKAH 5: MENYIMPAN DATA SUMBER
# ==================================

output = os.path.join(
    folder_output,
    "00_data_sumber.csv"
)

df.to_csv(output, index=False)

print("\nData sumber berhasil disimpan!")
print("Lokasi file:", output)
