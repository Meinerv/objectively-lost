class AnalisisLimbah:
    """Menganalisis potensi kelebihan stok bahan mudah basi & rekomendasi diskon."""

    # Daftar bahan mudah basi beserta estimasi harga beli per satuan (Rp)
    HARGA_SATUAN_BAHAN = {
        "Bakso": 1000,       # per butir
        "Telur": 2000,       # per butir
        "Otak Otak": 1500,   # per pcs
        "Sosis": 2000,       # per pcs
        "Dumpling": 2500,    # per pcs
        "Ceker": 2000,       # per pcs
        "Topping": 1500,     # rata-rata per pcs
    }

    def __init__(self, hasil_prediksi: dict):
        self.__hasil_prediksi = hasil_prediksi
        self.daftar_peringatan = []

    def hitung_kebutuhan_bahan(self) -> dict:
        """Mengonversi prediksi budget bahan (Rp) menjadi estimasi jumlah pcs/butir."""
        kebutuhan_rp = self.__hasil_prediksi.get("kebutuhan_bahan_rp", {})
        kebutuhan_unit = {}
        for bahan, harga_unit in self.HARGA_SATUAN_BAHAN.items():
            if bahan in kebutuhan_rp:
                kebutuhan_unit[bahan] = round(kebutuhan_rp[bahan] / harga_unit)
        return kebutuhan_unit

    def deteksi_stok_berlebih(self, stok_dapur_saat_ini: dict) -> list:
        """
        Membandingkan stok bahan mudah basi di dapur dengan prediksi kebutuhan besok.
        stok_dapur_saat_ini contoh: {"Bakso": 350, "Telur": 80, "Dumpling": 40}
        """
        kebutuhan_besok = self.hitung_kebutuhan_bahan()
        bahan_berlebih = []

        for bahan, stok_ada in stok_dapur_saat_ini.items():
            butuh = kebutuhan_besok.get(bahan, 0)
            # Jika stok tersisa > 120% dari prediksi kebutuhan besok, tandai berlebih
            if stok_ada > butuh * 1.2:
                selisih = stok_ada - butuh
                bahan_berlebih.append({
                    "bahan": bahan,
                    "stok_saat_ini": stok_ada,
                    "kebutuhan_besok": butuh,
                    "kelebihan_unit": selisih,
                })
        return bahan_berlebih

    def buat_peringatan_dan_diskon(self, stok_dapur_saat_ini: dict) -> list:
        """Membuat peringatan limbah sekaligus rekomendasi persentase diskon."""
        berlebih = self.deteksi_stok_berlebih(stok_dapur_saat_ini)
        self.daftar_peringatan = []

        for item in berlebih:
            rasio_lebih = item["kelebihan_unit"] / max(item["kebutuhan_besok"], 1)
            diskon = 25 if rasio_lebih >= 0.5 else 15
            self.daftar_peringatan.append({
                "bahan": item["bahan"],
                "pesan": (
                    f"[PERINGATAN LIMBAH] Stok {item['bahan']} ({item['stok_saat_ini']} pcs) "
                    f"melebihi prediksi besok ({item['kebutuhan_besok']} pcs)."
                ),
                "rekomendasi_diskon": f"Aktifkan promo diskon {diskon}% untuk topping {item['bahan']} hari ini.",
            })
        return self.daftar_peringatan

if __name__ == "__main__":
    import datetime
    from ml.prediction import PrediksiPenjualan

    # 1. Ambil hasil prediksi penjualan besok
    prediktor = PrediksiPenjualan()
    hasil = prediktor.prediksi_esok_hari(datetime.date(2023, 3, 29))

    # 2. Contoh sisa stok bahan mudah basi di dapur saat ini (dalam pcs/butir)
    # Nantinya angka ini diambil otomatis dari database SQLite (tabel bahan_baku)
    stok_dapur_saat_ini = {
        "Bakso": 450,      # sengaja dibuat berlebih agar memicu peringatan
        "Telur": 15,       # aman
        "Otak Otak": 30,   # berlebih
        "Sosis": 10,       # aman
        "Dumpling": 25,    # berlebih
        "Ceker": 5,        # aman
        "Topping": 120,    # berlebih
    }

    # 3. Jalankan analisis limbah & rekomendasi diskon
    analisis = AnalisisLimbah(hasil)
    peringatan = analisis.buat_peringatan_dan_diskon(stok_dapur_saat_ini)

    print("=== ANALISIS PENCEGAHAN FOOD WASTE ===")
    if not peringatan:
        print("Stok dapur aman, tidak ada potensi bahan berlebih.")
    else:
        for p in peringatan:
            print(p["pesan"])
            print(f"  -> {p['rekomendasi_diskon']}\n")