
# Menyimpan hasil data yang sudah diolah,
# bersih, dan rapi ke file CSV baru.

import pandas as pd

# Membaca hasil dari Langkah 4
df_dedup = pd.read_csv(
    "hasil_pengolahan/04_data_dedup.csv"
)

# Membuat salinan data final
df_final = df_dedup.copy()

# Menyimpan hasil akhir
df_final.to_csv(
    "hasil_pengolahan/05_data_final.csv",
    index=False
)

print("Data final berhasil disimpan!")

# Menampilkan informasi data final
print("\nJumlah baris:", len(df_final))
print("Jumlah kolom:", len(df_final.columns))

print("\nPreview data final:")
print(df_final.head())
