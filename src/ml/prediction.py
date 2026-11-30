import datetime
import joblib
import pandas as pd


class PrediksiPenjualan:
    """Class OOP untuk prediksi penjualan, keuntungan, pelanggan, dan bahan baku."""

    def __init__(self, path_model: str = "ml/model_seblakin.joblib", harga_rata2_porsi: int = 20000):
        self.__paket = joblib.load(path_model)
        self.__model_pendapatan = self.__paket["model_pendapatan"]
        self.__model_pengeluaran = self.__paket["model_pengeluaran"]
        self.__rasio_bahan = self.__paket["rasio_bahan"]
        self.harga_rata2_porsi = harga_rata2_porsi
        self.hasil_prediksi = None

    def prediksi_esok_hari(
        self,
        tanggal_target: datetime.date = None,
        pendapatan_kemarin: float = None,
        ma_3_pendapatan: float = None,
    ) -> dict:
        """Menghasilkan prediksi lengkap untuk hari esok."""
        if tanggal_target is None:
            tanggal_target = datetime.date.today() + datetime.timedelta(days=1)

        if pendapatan_kemarin is None:
            pendapatan_kemarin = self.__paket["pendapatan_terakhir"]
        if ma_3_pendapatan is None:
            ma_3_pendapatan = self.__paket["ma_3_terakhir"]

        hari_ke = tanggal_target.weekday()
        data_uji = pd.DataFrame([{
            "hari_ke": hari_ke,
            "is_weekend": 1 if hari_ke >= 5 else 0,
            "tanggal_bulan": tanggal_target.day,
            "is_tanggal_muda": 1 if tanggal_target.day <= 10 else 0,
            "lag_1_pendapatan_rp": pendapatan_kemarin,
            "ma_3_pendapatan_rp": ma_3_pendapatan,
        }])

        pred_pendapatan = float(self.__model_pendapatan.predict(data_uji)[0])
        pred_pengeluaran = float(self.__model_pengeluaran.predict(data_uji)[0])
        pred_laba = pred_pendapatan - pred_pengeluaran
        estimasi_porsi = round(pred_pendapatan / self.harga_rata2_porsi)

        # Estimasi alokasi bahan baku yang setidaknya harus disiapkan besok
        kebutuhan_bahan = {}
        for nama_bahan, rasio in self.__rasio_bahan.items():
            budget_bahan = round(pred_pendapatan * rasio)
            if budget_bahan > 0:
                kebutuhan_bahan[nama_bahan] = budget_bahan

        # Urutkan dari bahan dengan prioritas anggaran terbesar
        kebutuhan_bahan = dict(
            sorted(kebutuhan_bahan.items(), key=lambda item: item[1], reverse=True)
        )

        self.hasil_prediksi = {
            "tanggal_prediksi": str(tanggal_target),
            "prediksi_pendapatan_rp": round(pred_pendapatan),
            "prediksi_pengeluaran_rp": round(pred_pengeluaran),
            "prediksi_laba_bersih_rp": round(pred_laba),
            "estimasi_pelanggan_porsi": estimasi_porsi,
            "kebutuhan_bahan_rp": kebutuhan_bahan,
        }
        return self.hasil_prediksi

    def tampilkan_hasil(self) -> str:
        """Mengembalikan ringkasan teks siap tampil di konsol atau GUI Tkinter."""
        if not self.hasil_prediksi:
            return "Belum ada hasil prediksi. Jalankan prediksi_esok_hari() terlebih dahulu."

        h = self.hasil_prediksi
        baris = [
            f"=== PREDIKSI PENJUALAN ({h['tanggal_prediksi']}) ===",
            f"Prediksi Pendapatan : Rp {h['prediksi_pendapatan_rp']:,}",
            f"Prediksi Pengeluaran: Rp {h['prediksi_pengeluaran_rp']:,}",
            f"Prediksi Keuntungan : Rp {h['prediksi_laba_bersih_rp']:,}",
            f"Estimasi Pelanggan  : ~{h['estimasi_pelanggan_porsi']} porsi",
            "\n--- Minimal Bahan yang Perlu Disiapkan (Estimasi Belanja) ---",
        ]
        for bahan, nominal in h["kebutuhan_bahan_rp"].items():
            baris.append(f"- {bahan:<18}: Rp {nominal:,}")
        return "\n".join(baris)


if __name__ == "__main__":
    prediktor = PrediksiPenjualan()
    prediktor.prediksi_esok_hari(datetime.date(2023, 3, 29))
    print(prediktor.tampilkan_hasil())