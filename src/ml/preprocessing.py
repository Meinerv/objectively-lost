import pandas as pd

# Daftar seluruh kolom pengeluaran bahan & operasional dari Excel
KOLOM_PENGELUARAN = [
    "kerupuk_rp", "mie_telur_rp", "kwetiaw_rp", "makaroni_rp",
    "bakso_rp", "topping_rp", "telur_rp", "otak_otak_rp",
    "sosis_rp", "dumpling_rp", "ceker_rp", "bubuk_cabe_rp",
    "minyak_rp", "penyedap_rasa_rp", "minuman_kemasan_rp",
    "cup_kemasan_rp", "perlengkapan_lain_rp", "gas_rp",
    "gaji_karyawan_rp", "utilitas_lainnya_rp"
]

# Khusus bahan baku & kemasan yang perlu disiapkan dapur setiap hari
KOLOM_BAHAN_DAPUR = [
    "kerupuk_rp", "mie_telur_rp", "kwetiaw_rp", "makaroni_rp",
    "bakso_rp", "topping_rp", "telur_rp", "otak_otak_rp",
    "sosis_rp", "dumpling_rp", "ceker_rp", "bubuk_cabe_rp",
    "minyak_rp", "penyedap_rasa_rp", "minuman_kemasan_rp",
    "cup_kemasan_rp", "gas_rp"
]

# Fitur input (X) untuk melatih Random Forest (tanpa data leakage hari yang sama)
FITUR_MODEL = [
    "hari_ke",
    "is_weekend",
    "tanggal_bulan",
    "is_tanggal_muda",
    "lag_1_pendapatan_rp",
    "ma_3_pendapatan_rp",
]


def muat_dan_bersihkan_data(path_excel: str) -> pd.DataFrame:
    """Membaca dataset Excel dan menyiapkan fitur siap latih."""
    df = pd.read_excel(path_excel)

    # Konversi tanggal; baris 'TOTAL' dan 'RATA-RATA HARIAN' otomatis jadi NaT lalu dibuang
    df["tanggal"] = pd.to_datetime(df["tanggal"], errors="coerce")
    df = df.dropna(subset=["tanggal"]).sort_values("tanggal").reset_index(drop=True)

    # Hitung ulang fitur kalender langsung di pandas
    df["hari_ke"] = df["tanggal"].dt.dayofweek            # 0=Senin .. 6=Minggu
    df["is_weekend"] = (df["hari_ke"] >= 5).astype(int)   # 1 jika Sabtu/Minggu
    df["tanggal_bulan"] = df["tanggal"].dt.day
    df["is_tanggal_muda"] = (df["tanggal_bulan"] <= 10).astype(int)

    # Hitung fitur lag (pendapatan kemarin & rata-rata 3 hari sebelumnya)
    df["lag_1_pendapatan_rp"] = df["pendapatan_rp"].shift(1).bfill()
    df["ma_3_pendapatan_rp"] = (
        df["pendapatan_rp"].shift(1).rolling(window=3, min_periods=1).mean().bfill()
    )

    # Pastikan kolom pengeluaran bertipe numerik & hitung total pengeluaran + laba bersih
    for col in KOLOM_PENGELUARAN:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["total_pengeluaran_rp"] = df[KOLOM_PENGELUARAN].sum(axis=1)
    df["laba_bersih_rp"] = df["pendapatan_rp"] - df["total_pengeluaran_rp"]

    return df


def hitung_rasio_bahan(df: pd.DataFrame) -> dict:
    """Menghitung proporsi biaya setiap bahan terhadap total pendapatan historis."""
    total_pendapatan = df["pendapatan_rp"].sum()
    rasio = {}
    for col in KOLOM_BAHAN_DAPUR:
        nama_bahan = col.replace("_rp", "").replace("_", " ").title()
        rasio[nama_bahan] = float(df[col].sum() / total_pendapatan)
    return rasio