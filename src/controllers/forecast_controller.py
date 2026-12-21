import os
import datetime
from ml.prediction import PrediksiPenjualan
from ml.food_waste import AnalisisLimbah


class ForecastController:
    def __init__(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.__path_model = os.path.join(base_dir, "ml", "model_seblakin.joblib")
        self.__prediktor = PrediksiPenjualan(path_model=self.__path_model)
        self.hasil_terakhir = None

    def jalankan_prediksi(
        self,
        tanggal_str: str = "",
        pendapatan_kemarin_str: str = "",
        ma_3_str: str = "",
    ) -> dict:
        if tanggal_str.strip():
            tanggal_target = datetime.datetime.strptime(tanggal_str.strip(), "%Y-%m-%d").date()
        else:
            tanggal_target = datetime.date.today() + datetime.timedelta(days=1)

        pendapatan_kemarin = float(pendapatan_kemarin_str) if pendapatan_kemarin_str.strip() else None
        ma_3 = float(ma_3_str) if ma_3_str.strip() else None

        self.hasil_terakhir = self.__prediktor.prediksi_esok_hari(
            tanggal_target=tanggal_target,
            pendapatan_kemarin=pendapatan_kemarin,
            ma_3_pendapatan=ma_3,
        )
        return self.hasil_terakhir

    def jalankan_analisis_limbah(self, stok_dapur: dict) -> tuple:
        if self.hasil_terakhir is None:
            self.jalankan_prediksi()

        analisis = AnalisisLimbah(self.hasil_terakhir)
        kebutuhan_unit = analisis.hitung_kebutuhan_bahan()
        peringatan = analisis.buat_peringatan_dan_diskon(stok_dapur)
        return kebutuhan_unit, peringatan