
# Menghapus spasi di awal dan akhir string
# pada setiap kolom bertipe object

import pandas as pd

# Membaca hasil dari Langkah 1
df = pd.read_csv(
    "hasil_pengolahan/01_data_awal.csv"
)

# Membuat salinan DataFrame
df_strip = df.copy()

# Menghapus spasi
for kolom in df_strip.select_dtypes(include="object").columns:
    df_strip[kolom] = df_strip[kolom].str.strip()

# Menyimpan hasil ke CSV baru
df_strip.to_csv(
    "hasil_pengolahan/02_data_strip.csv",
    index=False
)

print("Data setelah strip berhasil disimpan!")
print("Jumlah baris:", len(df_strip))
print(df_strip.head())
