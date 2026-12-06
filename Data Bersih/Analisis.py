"""
analisis.py - Analisis Data MSI 2026 (League of Legends)
=========================================================
TUJUAN ANALISIS (ditentukan sebelum mulai, untuk dashboard):
  1. Tim mana yang paling dominan di MSI 2026?   (win rate, KD, gold diff @15)
  2. Apa pola permainan tim: kuat di early game atau mid/late game?
  3. Siapa pemain terbaik di tiap role?          (KDA, kill participation, damage share)
  4. Champion apa yang mendominasi meta?         (pick+ban rate, win rate)

Cara pakai:
  - Taruh analisis.py sejajar dengan 3 file CSV (msi_26_teams.csv,
    msi_26_players.csv, msi_26_champions.csv), atau ubah DATA_DIR di bawah.
  - Jalankan:  python analisis.py
  - Semua hasil tersimpan sebagai CSV di folder  hasil_analisis/
"""

from pathlib import Path
import pandas as pd

# ----------------------------------------------------------------------
# 0. KONFIGURASI
BASE_DIR = Path(__file__).resolve().parent

# cari folder "Data Mentah" yang berisi CSV
_kandidat = [BASE_DIR, BASE_DIR / "Data Mentah", BASE_DIR.parent / "Data Mentah"]
DATA_DIR = next((p for p in _kandidat if (p / "msi_26_teams.csv").exists()),
                BASE_DIR / "Data Mentah")

# semua hasil CSV masuk ke satu folder khusus: KPI
ROOT_DIR = DATA_DIR.parent if DATA_DIR.name == "Data Mentah" else BASE_DIR
OUT_DIR = ROOT_DIR / "KPI"
OUT_DIR.mkdir(exist_ok=True)

def simpan(df: pd.DataFrame, nama: str) -> None:
    """Simpan tabel hasil ke folder hasil_analisis dalam format CSV."""
    df.to_csv(OUT_DIR / nama, index=False, encoding="utf-8-sig")
    print(f"  [OK] {nama:<45} ({len(df)} baris)")


# ----------------------------------------------------------------------
# 1. PERSIAPAN DATA (load + cleaning)
# ----------------------------------------------------------------------
def bersihkan_persen(df: pd.DataFrame) -> pd.DataFrame:
    """Ubah kolom teks berformat '65%' menjadi angka 65.0."""
    df = df.copy()
    for col in df.columns:
        if not pd.api.types.is_numeric_dtype(df[col]):
            s = df[col].astype(str).str.strip()
            if s.str.endswith("%").any():
                df[col] = pd.to_numeric(s.str.replace("%", "", regex=False),
                                        errors="coerce")
    return df


def muat_data():
    teams = pd.read_csv(DATA_DIR / "msi_26_teams.csv")
    players = pd.read_csv(DATA_DIR / "msi_26_players.csv")
    champs = pd.read_csv(DATA_DIR / "msi_26_champions.csv")

    for df in (teams, players, champs):
        # rapikan spasi pada kolom teks (nama tim, pemain, dll.)
        for c in df.columns:
            if not pd.api.types.is_numeric_dtype(df[c]):
                df[c] = df[c].astype(str).str.strip().replace("nan", pd.NA)

    teams = bersihkan_persen(teams)
    players = bersihkan_persen(players)
    champs = bersihkan_persen(champs)

    # buang duplikat bila ada
    teams = teams.drop_duplicates()
    players = players.drop_duplicates()
    champs = champs.drop_duplicates()
    return teams, players, champs


print("=" * 60)
print("1. PERSIAPAN DATA")
print("=" * 60)
teams, players, champs = muat_data()
print(f"  teams   : {teams.shape}")
print(f"  players : {players.shape}")
print(f"  champs  : {champs.shape}")

# laporan kualitas data (missing value)
kualitas = pd.DataFrame({
    "dataset": ["teams", "players", "champions"],
    "jumlah_baris": [len(teams), len(players), len(champs)],
    "jumlah_kolom": [teams.shape[1], players.shape[1], champs.shape[1]],
    "total_missing": [int(teams.isna().sum().sum()),
                      int(players.isna().sum().sum()),
                      int(champs.isna().sum().sum())],
})
simpan(kualitas, "00_kualitas_data.csv")


# ----------------------------------------------------------------------
# 2. PEMETAAN KOLOM -> Waktu / Angka / Kategori / Identitas
# ----------------------------------------------------------------------
print("\n" + "=" * 60)
print("2. PEMETAAN KOLOM")
print("=" * 60)

IDENTITAS = {"team", "player", "champion"}
KATEGORI = {"position"}
WAKTU = set()   # dataset ini tidak memiliki kolom tanggal/waktu


def peran_kolom(col: str, df: pd.DataFrame) -> str:
    if col in WAKTU:
        return "Waktu"
    if col in IDENTITAS:
        return "Identitas"
    if col in KATEGORI:
        return "Kategori"
    if pd.api.types.is_numeric_dtype(df[col]):
        return "Angka"
    return "Kategori"


peta = []
for nama, df in (("teams", teams), ("players", players), ("champions", champs)):
    for col in df.columns:
        peta.append({"dataset": nama, "kolom": col,
                     "tipe_data": str(df[col].dtype),
                     "peran": peran_kolom(col, df)})
peta = pd.DataFrame(peta)
simpan(peta, "01_pemetaan_kolom.csv")
print(peta.groupby(["dataset", "peran"]).size().unstack(fill_value=0))
print("  Catatan: tidak ada kolom Waktu pada dataset ini.")


# ----------------------------------------------------------------------
# 3. KOLOM TURUNAN
# ----------------------------------------------------------------------
# Dataset tidak punya kolom Waktu, sehingga Tahun/Bulan/Kuartal tidak dapat
# dibuat. Sebagai gantinya dibuat kolom turunan lain yang bermanfaat untuk
# analisis per kelompok.
print("\n" + "=" * 60)
print("3. KOLOM TURUNAN")
print("=" * 60)

# --- teams ---
teams["win_rate"] = (teams["wins"] / teams["games_played"] * 100).round(1)
teams["kills_per_game"] = (teams["kills"] / teams["games_played"]).round(2)
teams["deaths_per_game"] = (teams["deaths"] / teams["games_played"]).round(2)
# early_game_rating & mid_late_rating punya skala berbeda, jadi dibandingkan
# lewat z-score (posisi relatif tim terhadap rata-rata turnamen).
z_early = ((teams["early_game_rating"] - teams["early_game_rating"].mean())
           / teams["early_game_rating"].std())
z_late = ((teams["mid_late_rating"] - teams["mid_late_rating"].mean())
          / teams["mid_late_rating"].std())
teams["selisih_fase"] = (z_early - z_late).round(2)   # >0 : lebih kuat di early
teams["gaya_main"] = pd.cut(
    teams["selisih_fase"],
    bins=[-1e9, -0.5, 0.5, 1e9],
    labels=["Late Game", "Seimbang", "Early Game"])
teams["objective_control_index"] = teams[
    ["first_dragon_rate", "dragon_control_rate", "first_baron_rate",
     "baron_control_rate", "grub_control_rate", "rift_herald_rate"]
].mean(axis=1).round(1)

# --- players ---
players["damage_efficiency"] = (players["damage_share"]
                                / players["gold_share"]).round(2)
players["risk_index"] = (players["team_deaths_share"]
                         / players["teams_kill_share"]).round(2)

# --- champions ---
champs["win_pick_ban_score"] = (champs["pick_ban_rate"]
                                * champs["winrate"] / 100).round(2)
champs["kategori_meta"] = pd.cut(
    champs["pick_ban_rate"],
    bins=[-1, 20, 50, 1000],
    labels=["Low (<20%)", "Medium (20-50%)", "High (>50%)"])

print("  teams    : win_rate, kills_per_game, deaths_per_game, selisih_fase,")
print("             gaya_main, objective_control_index")
print("  players  : damage_efficiency, risk_index")
print("  champions: win_pick_ban_score, kategori_meta")
print("  (Tahun/Bulan/Kuartal tidak dibuat: dataset tanpa kolom waktu)")


# ----------------------------------------------------------------------
# 4. PERHITUNGAN KPI
# ----------------------------------------------------------------------
print("\n" + "=" * 60)
print("4. PERHITUNGAN KPI")
print("=" * 60)

total_game_turnamen = int(teams["games_played"].sum() / 2)  # tiap game = 2 tim
tim_layak = teams[teams["games_played"] >= 10]
pemain_layak = players[players["games_played"] >= MIN_GAME_PEMAIN]
champ_top = champs.sort_values("pick_ban_rate", ascending=False).iloc[0]

kpi = pd.DataFrame([
    {"kpi": "Total tim peserta", "nilai": len(teams), "keterangan": "jumlah tim"},
    {"kpi": "Total game dimainkan", "nilai": total_game_turnamen,
     "keterangan": "jumlah game (game_played tim / 2)"},
    {"kpi": "Rata-rata durasi game (menit)",
     "nilai": round(teams["average_game_duration"].mean(), 1),
     "keterangan": "rata-rata antar tim"},
    {"kpi": "Rata-rata kills per menit (kedua tim)",
     "nilai": round(teams["combined_kills_per_minute"].mean(), 2),
     "keterangan": "tingkat agresivitas turnamen"},
    {"kpi": "Tim dengan win rate tertinggi (min 10 game)",
     "nilai": tim_layak.sort_values("win_rate", ascending=False).iloc[0]["team"],
     "keterangan": f"{tim_layak['win_rate'].max()}% win rate"},
    {"kpi": "Pemain dengan KDA tertinggi (min 5 game)",
     "nilai": pemain_layak.sort_values("kda", ascending=False).iloc[0]["player"],
     "keterangan": f"KDA {pemain_layak['kda'].max()}"},
    {"kpi": "Champion dengan pick+ban rate tertinggi",
     "nilai": champ_top["champion"],
     "keterangan": f"{champ_top['pick_ban_rate']}% pick+ban"},
])
simpan(kpi, "02_kpi_utama.csv")
print(kpi.to_string(index=False))


# ----------------------------------------------------------------------
# 5. PENGELOMPOKAN (GROUPING) - total & rata-rata, urut terbesar
# ----------------------------------------------------------------------
print("\n" + "=" * 60)
print("5. PENGELOMPOKAN")
print("=" * 60)

# 5a. Pemain per ROLE (kategori: position)
per_role = (players.groupby("position")
            .agg(jumlah_pemain=("player", "count"),
                 total_game=("games_played", "sum"),
                 total_kills=("kills", "sum"),
                 total_deaths=("deaths", "sum"),
                 total_assists=("assists", "sum"),
                 rata_kda=("kda", "mean"),
                 rata_kill_participation=("kill_participation", "mean"),
                 rata_damage_per_minute=("damage_per_minute", "mean"),
                 rata_damage_share=("damage_share", "mean"),
                 rata_gold_per_minute=("average_gold_per_minute", "mean"),
                 rata_cspm=("cspm", "mean"),
                 rata_winrate=("winrate", "mean"))
            .round(2).reset_index()
            .sort_values("total_kills", ascending=False))
simpan(per_role, "03_grouping_pemain_per_role.csv")

# 5b. Pemain per TIM (kategori: team)
per_tim_pemain = (players.groupby("team")
                  .agg(jumlah_pemain=("player", "count"),
                       total_kills=("kills", "sum"),
                       total_deaths=("deaths", "sum"),
                       total_assists=("assists", "sum"),
                       rata_kda=("kda", "mean"),
                       rata_damage_per_minute=("damage_per_minute", "mean"),
                       rata_gold_per_minute=("average_gold_per_minute", "mean"))
                  .round(2).reset_index()
                  .sort_values("total_kills", ascending=False))
simpan(per_tim_pemain, "04_grouping_pemain_per_tim.csv")

# 5c. Tim per GAYA MAIN (kategori turunan)
per_gaya = (teams.groupby("gaya_main", observed=True)
            .agg(jumlah_tim=("team", "count"),
                 total_wins=("wins", "sum"),
                 total_game=("games_played", "sum"),
                 rata_win_rate=("win_rate", "mean"),
                 rata_kd=("kd", "mean"),
                 rata_gold_diff_15=("gold_diff_15", "mean"),
                 rata_durasi_game=("average_game_duration", "mean"))
            .round(2).reset_index()
            .sort_values("total_wins", ascending=False))
simpan(per_gaya, "05_grouping_tim_per_gaya_main.csv")

# 5d. Champion per KATEGORI META (kategori turunan)
per_meta = (champs.groupby("kategori_meta", observed=True)
            .agg(jumlah_champion=("champion", "count"),
                 total_game=("games_played", "sum"),
                 total_kills=("kills", "sum"),
                 rata_pick_rate=("pick_rate", "mean"),
                 rata_ban_rate=("ban_rate", "mean"),
                 rata_winrate=("winrate", "mean"),
                 rata_kda=("kda", "mean"))
            .round(2).reset_index()
            .sort_values("total_game", ascending=False))
simpan(per_meta, "06_grouping_champion_per_kategori_meta.csv")


# ----------------------------------------------------------------------
# 6. ANALISIS TREN & PERINGKAT
# ----------------------------------------------------------------------
print("\n" + "=" * 60)
print("6. ANALISIS TREN & PERINGKAT")
print("=" * 60)
print("  Catatan: dataset tidak memiliki dimensi waktu, sehingga tabel per")
print("  bulan & pertumbuhan per tahun tidak dapat dibuat. Sebagai pengganti")
print("  'tren', dianalisis perbandingan FASE PERMAINAN (early vs mid/late).")

# 6a. Pengganti tren: kekuatan per fase permainan
fase = teams[["team", "games_played", "win_rate", "early_game_rating",
              "mid_late_rating", "selisih_fase", "gaya_main",
              "gold_diff_15", "first_blood_rate", "first_tower_rate"]]
fase = fase.sort_values("selisih_fase", ascending=False)
simpan(fase, "07_tren_fase_permainan_tim.csv")

# 6b. Peringkat tim
kolom_tim = ["team", "games_played", "wins", "loses", "win_rate", "kd",
             "gold_diff_15", "first_tower_rate", "first_blood_rate",
             "objective_control_index", "early_game_rating",
             "mid_late_rating", "average_game_duration"]
rank_tim = teams[kolom_tim].sort_values(
    ["win_rate", "kd"], ascending=False).reset_index(drop=True)
rank_tim.insert(0, "peringkat", rank_tim.index + 1)
simpan(rank_tim, "08_peringkat_tim.csv")

# 6c. Porsi tim terhadap total kills turnamen
porsi_tim = teams[["team", "kills", "deaths", "games_played"]].copy()
porsi_tim["porsi_kills_%"] = (porsi_tim["kills"] / porsi_tim["kills"].sum()
                              * 100).round(2)
porsi_tim["porsi_game_%"] = (porsi_tim["games_played"]
                             / porsi_tim["games_played"].sum() * 100).round(2)
porsi_tim = porsi_tim.sort_values("porsi_kills_%", ascending=False)
simpan(porsi_tim, "09_porsi_kills_per_tim.csv")

# 6d. Peringkat pemain per role (top 3 tiap role, min game)
kolom_pemain = ["position", "player", "team", "games_played", "winrate", "kda",
                "kill_participation", "damage_per_minute", "damage_share",
                "gold_diff_10", "cspm", "damage_efficiency", "risk_index"]
top_pemain = (pemain_layak[kolom_pemain]
              .sort_values(["position", "kda"], ascending=[True, False])
              .groupby("position").head(3).reset_index(drop=True))
simpan(top_pemain, "10_top3_pemain_per_role.csv")

# 6e. Peringkat seluruh pemain berdasarkan KDA
rank_pemain = pemain_layak[kolom_pemain].sort_values(
    "kda", ascending=False).reset_index(drop=True)
rank_pemain.insert(0, "peringkat", rank_pemain.index + 1)
simpan(rank_pemain, "11_peringkat_pemain_kda.csv")

# 6f. Champion: peringkat pick+ban & porsi pick
rank_champ = champs[["champion", "games_played", "pick_rate", "ban_rate",
                     "pick_ban_rate", "winrate", "kda", "kategori_meta",
                     "win_pick_ban_score"]].sort_values(
    "pick_ban_rate", ascending=False).reset_index(drop=True)
rank_champ.insert(0, "peringkat", rank_champ.index + 1)
rank_champ["porsi_game_%"] = (rank_champ["games_played"]
                              / rank_champ["games_played"].sum()
                              * 100).round(2)
simpan(rank_champ.head(20), "12_top20_champion_pick_ban.csv")

# 6g. Champion dengan win rate tertinggi (min game)
champ_wr = (champs[champs["games_played"] >= MIN_GAME_CHAMP]
            [["champion", "games_played", "winrate", "pick_ban_rate", "kda"]]
            .sort_values("winrate", ascending=False).head(10)
            .reset_index(drop=True))
champ_wr.insert(0, "peringkat", champ_wr.index + 1)
simpan(champ_wr, "13_top10_champion_winrate.csv")

# 6h. Nilai tertinggi per metrik tim ("juara" tiap kategori)
metrik = ["win_rate", "kd", "gold_diff_15", "first_blood_rate",
          "first_tower_rate", "first_dragon_rate", "first_baron_rate",
          "grub_control_rate", "lane_control", "jungle_control",
          "wards_per_minute", "wards_cleared_per_minute"]
juara = []
for m in metrik:
    baris = teams.loc[teams[m].idxmax()]
    juara.append({"metrik": m, "tim_tertinggi": baris["team"],
                  "nilai": baris[m], "games_played": baris["games_played"]})
simpan(pd.DataFrame(juara), "14_juara_per_metrik_tim.csv")

print("\n" + "=" * 60)
print(f"SELESAI. Semua tabel CSV tersimpan di folder: {OUT_DIR.name}/")
print("=" * 60)