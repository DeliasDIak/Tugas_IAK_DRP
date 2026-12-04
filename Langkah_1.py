import pandas as pd

# Membaca hasil dari Langkah 0
df = pd.read_csv(
    "hasil_pengolahan/00_data_sumber.csv"
)

# Menyimpan data awal
df.to_csv(
    "hasil_pengolahan/01_data_awal.csv",
    index=False
)

print("Data awal berhasil disimpan!")