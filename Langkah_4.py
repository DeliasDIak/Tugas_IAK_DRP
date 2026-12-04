
# Menghapus duplikat dan menghitung jumlah data yang dihapus

import pandas as pd

# Membaca hasil dari Langkah 3
df_title = pd.read_csv(
    "hasil_pengolahan/03_data_title.csv"
)

# Menghapus data duplikat
df_dedup = df_title.drop_duplicates().copy()

# Menyimpan hasil ke CSV baru
df_dedup.to_csv(
    "hasil_pengolahan/04_data_dedup.csv",
    index=False
)

# Menampilkan perbandingan jumlah data
print("Jumlah baris sebelum:", len(df_title))
print("Jumlah baris sesudah:", len(df_dedup))
print("Duplikat dihapus:", len(df_title) - len(df_dedup))

print("\nData setelah menghapus duplikat:")
print(df_dedup.head())

print("\nData berhasil disimpan!")
