
# Standarisasi huruf pada kolom bertipe object

import pandas as pd

# Membaca hasil dari Langkah 2
df_strip = pd.read_csv(
    "hasil_pengolahan/02_data_strip.csv"
)

# Membuat salinan DataFrame
df_title = df_strip.copy()

# Mengubah format huruf menjadi Title Case
for kolom in df_title.select_dtypes(include="object").columns:
    df_title[kolom] = df_title[kolom].str.title()

# Menyimpan hasil ke CSV baru
df_title.to_csv(
    "hasil_pengolahan/03_data_title.csv",
    index=False
)

print("Data setelah standarisasi berhasil disimpan!")
print("Jumlah baris:", len(df_title))
print(df_title.head())
