import datetime
import joblib
import pandas as pd


class PrediksiPenjualan:
    """Class OOP untuk prediksi penjualan (estafet H+1 s.d. H+7), keuntungan, pelanggan, dan bahan baku."""

    MAX_HORIZON_HARI = 7

    def __init__(self, path_model: str = "ml/model_seblakin.joblib", harga_rata2_porsi: int = 20000):
        self.__paket = joblib.load(path_model)
        self.__model_pendapatan = self.__paket["model_pendapatan"]
        self.__model_pengeluaran = self.__paket["model_pengeluaran"]
        self.__rasio_bahan = self.__paket["rasio_bahan"]
        self.harga_rata2_porsi = harga_rata2_porsi
        self.hasil_prediksi = None

    def _siapkan_buffer_awal(
        self,
        pendapatan_kemarin: float | None,
        ma_3_pendapatan: float | None,
    ) -> tuple[list[float], float, float]:
        """Menyiapkan buffer 3 hari terakhir beserta lag_1 dan ma_3 untuk langkah H+1."""
        riwayat_awal = self.__paket.get("riwayat_pendapatan_terakhir")
        if riwayat_awal and len(riwayat_awal) >= 3:
            buffer = [float(x) for x in riwayat_awal[-3:]]
        else:
            lag_def = float(self.__paket["pendapatan_terakhir"])
            ma3_def = float(self.__paket["ma_3_terakhir"])
            pengisi = max(0.0, (3.0 * ma3_def - lag_def) / 2.0)
            buffer = [pengisi, pengisi, lag_def]

        # Default: otomatis dari data historis terakhir di file .joblib
        if pendapatan_kemarin is None and ma_3_pendapatan is None:
            return buffer, buffer[-1], sum(buffer[-3:]) / 3.0

        # Jika hanya pendapatan kemarin yang diisi manual
        if pendapatan_kemarin is not None and ma_3_pendapatan is None:
            lag_1_awal = float(pendapatan_kemarin)
            buffer[-1] = lag_1_awal
            ma_3_awal = sum(buffer[-3:]) / 3.0
            return buffer, lag_1_awal, ma_3_awal

        # Jika ma_3 diisi manual (dengan atau tanpa pendapatan kemarin)
        lag_1_awal = float(pendapatan_kemarin) if pendapatan_kemarin is not None else buffer[-1]
        ma_3_awal = float(ma_3_pendapatan)
        pengisi = max(0.0, (3.0 * ma_3_awal - lag_1_awal) / 2.0)
        buffer = [pengisi, pengisi, lag_1_awal]
        return buffer, lag_1_awal, ma_3_awal

    def _buat_data_uji(
        self,
        tanggal: datetime.date,
        lag_1_pendapatan: float,
        ma_3_pendapatan: float,
    ) -> pd.DataFrame:
        """Menyusun satu baris fitur sesuai urutan FITUR_MODEL saat training."""
        hari_ke = tanggal.weekday()
        baris = {
            "hari_ke": hari_ke,
            "is_weekend": 1 if hari_ke >= 5 else 0,
            "tanggal_bulan": tanggal.day,
            "is_tanggal_muda": 1 if tanggal.day <= 10 else 0,
            "lag_1_pendapatan_rp": lag_1_pendapatan,
            "ma_3_pendapatan_rp": ma_3_pendapatan,
        }

        fitur_model = self.__paket.get("fitur_model")
        if fitur_model:
            kolom_hilang = [k for k in fitur_model if k not in baris]
            if kolom_hilang:
                raise ValueError(
                    f"Fitur model belum tersedia di prediction.py: {kolom_hilang}. "
                    "Periksa daftar FITUR_MODEL di preprocessing.py."
                )
            return pd.DataFrame([baris])[fitur_model]

        return pd.DataFrame([baris])

    def prediksi_esok_hari(
        self,
        tanggal_target: datetime.date = None,
        pendapatan_kemarin: float = None,
        ma_3_pendapatan: float = None,
    ) -> dict:
        """Menghasilkan prediksi lengkap untuk 1 hingga 7 hari ke depan (metode estafet rekursif)."""
        hari_ini = datetime.date.today()
        if tanggal_target is None:
            tanggal_target = hari_ini + datetime.timedelta(days=1)

        horizon_hari = (tanggal_target - hari_ini).days
        if not (1 <= horizon_hari <= self.MAX_HORIZON_HARI):
            raise ValueError(
                f"Rentang prediksi dibatasi 1 sampai {self.MAX_HORIZON_HARI} hari dari hari ini "
                f"(tanggal target: {tanggal_target}, selisih: {horizon_hari} hari)."
            )

        buffer_pendapatan, lag_1_awal, ma_3_awal = self._siapkan_buffer_awal(
            pendapatan_kemarin, ma_3_pendapatan
        )

        rincian_harian = []
        pred_pendapatan = 0.0
        pred_pengeluaran = 0.0

        # Loop estafet: prediksi H+1 -> dipakai sebagai lag_1 & ma_3 untuk H+2 -> dst.
        for langkah in range(1, horizon_hari + 1):
            tgl_langkah = hari_ini + datetime.timedelta(days=langkah)

            if langkah == 1:
                lag_1_kini = lag_1_awal
                ma_3_kini = ma_3_awal
            else:
                lag_1_kini = buffer_pendapatan[-1]
                ma_3_kini = sum(buffer_pendapatan[-3:]) / 3.0

            data_uji = self._buat_data_uji(tgl_langkah, lag_1_kini, ma_3_kini)
            pred_pendapatan = max(0.0, float(self.__model_pendapatan.predict(data_uji)[0]))
            pred_pengeluaran = max(0.0, float(self.__model_pengeluaran.predict(data_uji)[0]))

            rincian_harian.append({
                "hari_ke_n": langkah,
                "tanggal_prediksi": str(tgl_langkah),
                "prediksi_pendapatan_rp": round(pred_pendapatan),
                "prediksi_pengeluaran_rp": round(pred_pengeluaran),
            })
            # Hanya disimpan di memori sementara, tidak mengubah dataset asli
            buffer_pendapatan.append(pred_pendapatan)

        pred_laba = pred_pendapatan - pred_pengeluaran
        estimasi_porsi = round(pred_pendapatan / self.harga_rata2_porsi)

        # Estimasi alokasi bahan baku berdasarkan prediksi pendapatan tanggal target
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
            "horizon_hari": horizon_hari,
            "metode": "langsung" if horizon_hari == 1 else "estafet_rekursif",
            "prediksi_pendapatan_rp": round(pred_pendapatan),
            "prediksi_pengeluaran_rp": round(pred_pengeluaran),
            "prediksi_laba_bersih_rp": round(pred_laba),
            "estimasi_pelanggan_porsi": estimasi_porsi,
            "kebutuhan_bahan_rp": kebutuhan_bahan,
            "rincian_harian": rincian_harian,
        }
        return self.hasil_prediksi

    def tampilkan_hasil(self) -> str:
        """Mengembalikan ringkasan teks siap tampil di konsol atau GUI Tkinter."""
        if not self.hasil_prediksi:
            return "Belum ada hasil prediksi. Jalankan prediksi_esok_hari() terlebih dahulu."

        h = self.hasil_prediksi
        label_metode = "Langsung (H+1)" if h["horizon_hari"] == 1 else f"Estafet Rekursif (H+{h['horizon_hari']})"
        baris = [
            f"=== PREDIKSI PENJUALAN ({h['tanggal_prediksi']} | {label_metode}) ===",
            f"Prediksi Pendapatan : Rp {h['prediksi_pendapatan_rp']:,}",
            f"Prediksi Pengeluaran: Rp {h['prediksi_pengeluaran_rp']:,}",
            f"Prediksi Keuntungan : Rp {h['prediksi_laba_bersih_rp']:,}",
            f"Estimasi Pelanggan  : ~{h['estimasi_pelanggan_porsi']} porsi",
        ]

        if h["horizon_hari"] > 1:
            baris.append("\n--- Rincian Estafet Harian ---")
            for step in h["rincian_harian"]:
                baris.append(
                    f"H+{step['hari_ke_n']} ({step['tanggal_prediksi']}): "
                    f"Rp {step['prediksi_pendapatan_rp']:,}"
                )

        baris.append("\n--- Minimal Bahan yang Perlu Disiapkan (Estimasi Belanja) ---")
        for bahan, nominal in h["kebutuhan_bahan_rp"].items():
            baris.append(f"- {bahan:<18}: Rp {nominal:,}")
        return "\n".join(baris)


if __name__ == "__main__":
    prediktor = PrediksiPenjualan()
    hari_ini = datetime.date.today()
    for h in [1, 3, 7]:
        target = hari_ini + datetime.timedelta(days=h)
        prediktor.prediksi_esok_hari(target)
        print(prediktor.tampilkan_hasil())
        print()