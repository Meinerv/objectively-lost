class AnalisisLimbah:
    """Menganalisis potensi kelebihan stok bahan mudah basi & rekomendasi diskon."""

    HARGA_SATUAN_BAHAN = {
        "Bakso": 1000,
        "Telur": 2000,
        "Otak Otak": 1500,
        "Sosis": 2000,
        "Dumpling": 2500,
        "Ceker": 2000,
        "Topping": 1500,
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
        """Membandingkan stok bahan mudah basi di dapur dengan prediksi kebutuhan besok."""
        kebutuhan_besok = self.hitung_kebutuhan_bahan()
        bahan_berlebih = []

        for bahan, stok_ada in stok_dapur_saat_ini.items():
            butuh = kebutuhan_besok.get(bahan, 0)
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
        """Membuat peringatan limbah sekaligus rekomendasi persentase diskon bertingkat."""
        berlebih = self.deteksi_stok_berlebih(stok_dapur_saat_ini)
        self.daftar_peringatan = []

        for item in berlebih:
            rasio_lebih = item["kelebihan_unit"] / max(item["kebutuhan_besok"], 1)

            if rasio_lebih >= 5.0:
                diskon = 50
            elif rasio_lebih >= 3.0:
                diskon = 40
            elif rasio_lebih >= 1.5:
                diskon = 30
            elif rasio_lebih >= 0.8:
                diskon = 20
            elif rasio_lebih >= 0.4:
                diskon = 15
            else:
                diskon = 10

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

    prediktor = PrediksiPenjualan()
    hasil = prediktor.prediksi_esok_hari(datetime.date(2023, 3, 29))

    stok_dapur_saat_ini = {
        "Bakso": 450,
        "Telur": 15,
        "Otak Otak": 30,
        "Sosis": 10,
        "Dumpling": 25,
        "Ceker": 5,
        "Topping": 120,
    }

    analisis = AnalisisLimbah(hasil)
    peringatan = analisis.buat_peringatan_dan_diskon(stok_dapur_saat_ini)

    print("=== ANALISIS PENCEGAHAN FOOD WASTE ===")
    if not peringatan:
        print("Stok dapur aman, tidak ada potensi bahan berlebih.")
    else:
        for p in peringatan:
            print(p["pesan"])
            print(f"  -> {p['rekomendasi_diskon']}\n")