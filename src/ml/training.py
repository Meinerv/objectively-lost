import os
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error
from ml.preprocessing import muat_dan_bersihkan_data, hitung_rasio_bahan, FITUR_MODEL


def latih_dan_simpan_model(
    path_excel: str,
    path_output_model: str = "ml/model_seblakin.joblib",
) -> dict:
    """Melatih model Random Forest untuk pendapatan & pengeluaran lalu menyimpannya."""
    df = muat_dan_bersihkan_data(path_excel)

    X = df[FITUR_MODEL]
    y_pendapatan = df["pendapatan_rp"]
    y_pengeluaran = df["total_pengeluaran_rp"]

    # Split kronologis 80% latih, 20% uji (tidak diacak karena data time-series)
    split_idx = int(len(df) * 0.8)
    X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
    y_rev_train, y_rev_test = y_pendapatan.iloc[:split_idx], y_pendapatan.iloc[split_idx:]

    # Hyperparameter ringan agar tidak overfitting pada dataset 24 hari
    rf_params = {
        "n_estimators": 50,
        "max_depth": 3,
        "min_samples_leaf": 2,
        "random_state": 42,
    }

    # Evaluasi performa pada data uji
    model_eval = RandomForestRegressor(**rf_params)
    model_eval.fit(X_train, y_rev_train)
    pred_test = model_eval.predict(X_test)

    mae = mean_absolute_error(y_rev_test, pred_test)
    mape = mean_absolute_percentage_error(y_rev_test, pred_test) * 100

    # Latih ulang pada 100% data historis untuk dipakai di aplikasi
    model_pendapatan = RandomForestRegressor(**rf_params)
    model_pendapatan.fit(X, y_pendapatan)

    model_pengeluaran = RandomForestRegressor(**rf_params)
    model_pengeluaran.fit(X, y_pengeluaran)

    # Simpan artefak model, rasio bahan, dan referensi data terakhir
    paket_model = {
        "model_pendapatan": model_pendapatan,
        "model_pengeluaran": model_pengeluaran,
        "rasio_bahan": hitung_rasio_bahan(df),
        "pendapatan_terakhir": float(df["pendapatan_rp"].iloc[-1]),
        "ma_3_terakhir": float(df["pendapatan_rp"].iloc[-3:].mean()),
        "riwayat_pendapatan_terakhir": [float(x) for x in df["pendapatan_rp"].iloc[-7:].tolist()],
        "riwayat_pengeluaran_terakhir": [float(x) for x in df["total_pengeluaran_rp"].iloc[-7:].tolist()],
        "fitur_model": list(FITUR_MODEL),
        "tanggal_terakhir": str(df["tanggal"].iloc[-1].date()),
        "evaluasi": {"mae_rp": round(mae, 0), "mape_persen": round(mape, 2)},
    }

    os.makedirs(os.path.dirname(path_output_model), exist_ok=True)
    joblib.dump(paket_model, path_output_model)

    print(f"[OK] Model tersimpan di: {path_output_model}")
    print(f"[EVAL] MAE: Rp {mae:,.0f} | MAPE: {mape:.2f}%")
    return paket_model


if __name__ == "__main__":
    latih_dan_simpan_model("ml/Dataset_Penjualan_Seblak_Maret2023-v4 (1).xlsx")