# 🍲 Seblakin — Aplikasi Pemesanan & Manajemen Kedai Seblak

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter-EA580C?style=for-the-badge)
![Database](https://img.shields.io/badge/Backend-Google_Apps_Script_%26_Sheets-34A853?style=for-the-badge&logo=google-sheets&logoColor=white)
![Machine Learning](https://img.shields.io/badge/ML-Scikit--Learn_%26_Pandas-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)

**Seblakin** adalah aplikasi desktop berbasis Python yang dirancang untuk mendigitalisasi operasional kedai seblak, mulai dari pemesanan mandiri oleh pelanggan, manajemen operasional staf, hingga analitik berbasis *Machine Learning* untuk peramalan penjualan dan pengendalian limbah bahan baku (*food waste*).

Proyek ini dibangun dengan pendekatan **Pemrograman Berorientasi Objek (PBO)** menggunakan pola arsitektur berlapis (*Model–View–Controller*, *Service Layer*, dan *Repository Pattern*) serta memanfaatkan **Google Apps Script** dan **Google Spreadsheet** sebagai basis data *cloud* terpusat.

---

## ✨ Fitur Utama

### 1. Modul Pelanggan (*Customer App*)
* **Autentikasi & Keamanan Akun:** Registrasi dan login pelanggan dengan penyimpanan kredensial terenkripsi (*password hashing* PBKDF2-HMAC) yang tersinkronisasi ke Google Spreadsheet.
* **Katalog & Racik Seblak Kustom:** Jelajahi menu seblak, minuman, *add-on*, serta fitur kustomisasi tingkat kepedasan, jenis kuah, dan pilihan berbagai *topping*.
* **Keranjang, Promo & Loyalitas:** Perhitungan otomatis subtotal, penerapan kode promo, penukaran poin loyalitas, serta perolehan poin dari setiap transaksi.
* **Checkout, Pembayaran & Pelacakan:** Pembuatan pesanan (*multi-item*), pemilihan metode pembayaran, pelacakan status pesanan secara berkala, riwayat transaksi, struk digital, daftar favorit, dan ulasan pelanggan.

### 2. Modul Staf & Operasional (*Staff Dashboard*)
* **Ringkasan Operasional:** Pemantauan metrik pesanan, status transaksi, dan aktivitas kedai dari *dashboard* staf.
* **Manajemen Antrean & Menu:** Kerangka pengelolaan status pesanan dapur, ketersediaan menu/*topping*, pencetakan struk, serta rekap laporan penjualan.

### 3. Modul Analitik & Machine Learning (`src/ml/`)
* **Peramalan Penjualan (*Sales Forecasting*):** Prediksi kebutuhan dan tren penjualan menggunakan model terlatih (`model_seblakin.joblib`).
* **Analisis *Food Waste* & Gudang:** Pemantauan stok bahan baku, komposisi resep per menu, dan analisis potensi limbah bahan makanan.

---

## 🏗️ Arsitektur & Struktur Direktori

```text
Object-Oriented-Programming/
├── src/
│   ├── assets/                 # Aset gambar produk (.jpeg), ikon makanan (.png), dan ikon UI
│   │   ├── food/               # 41 ikon visual topping & bahan baku
│   │   ├── icons/              # Ikon navigasi dan antarmuka
│   │   └── images/             # Foto katalog produk (SBL, TOP, DRK, ADD)
│   ├── controllers/            # Pengendali alur interaksi antara View dan Service
│   │   ├── auth_controller.py
│   │   ├── cart_controller.py
│   │   ├── customer_controller.py
│   │   ├── forecast_controller.py
│   │   ├── menu_controller.py
│   │   ├── order_controller.py
│   │   └── payment_controller.py
│   ├── database/               # Lapisan koneksi & persistensi data ke Google Spreadsheet
│   │   ├── async_helper.py     # Helper threading agar GUI tetap responsif (non-blocking)
│   │   ├── connection.py       # Klien HTTP GET/POST & manajemen sesi ke Apps Script
│   │   ├── repository.py       # Implementasi CRUD, bulk insert/update, & TTL caching
│   │   ├── schema.py           # Definisi skema 16 tabel/sheet & auto-generator header
│   │   └── seeder.py           # Pengisian data awal katalog produk & akun demo
│   ├── ml/                     # Pipeline preprocessing, training, prediksi, & food waste
│   │   ├── food_assets.py
│   │   ├── food_waste.py
│   │   ├── gudang_service.py
│   │   ├── model_seblakin.joblib
│   │   ├── prediction.py
│   │   ├── preprocessing.py
│   │   └── training.py
│   ├── models/                 # 16 kelas entitas domain (OOP Models)
│   │   ├── pengguna.py         # Superclass akun pengguna
│   │   ├── pelanggan.py        # Subclass pengguna (pelanggan)
│   │   ├── staf.py             # Subclass pengguna (staf)
│   │   ├── produk.py           # Entitas dasar produk
│   │   ├── menu_seblak.py      # Subclass produk seblak
│   │   ├── topping.py          # Subclass produk topping
│   │   ├── pesanan.py          # Header transaksi pesanan
│   │   ├── item_pesanan.py     # Detail item dalam pesanan
│   │   ├── transaksi.py        # Catatan pembayaran
│   │   └── ...                 # bahan_baku, komposisi_bahan, promo, loyalitas, favorit, ulasan, laporan_penjualan
│   ├── services/               # Logika bisnis utama aplikasi
│   │   ├── app_services.py     # Service container terpusat
│   │   ├── auth_service.py
│   │   ├── backup_service.py
│   │   ├── cart_service.py
│   │   ├── customer_service.py
│   │   ├── favorite_service.py
│   │   ├── loyalty_service.py
│   │   ├── menu_service.py
│   │   ├── order_service.py
│   │   ├── payment_service.py
│   │   ├── promo_service.py
│   │   ├── receipt_service.py
│   │   └── review_service.py
│   ├── views/                  # Antarmuka pengguna berbasis CustomTkinter
│   │   ├── app.py              # Root window & manajemen navigasi rute
│   │   ├── login_view.py
│   │   ├── register_view.py
│   │   ├── components/         # Komponen UI reusable (theme, navbar, sidebar, loader)
│   │   ├── customer/           # Halaman lengkap alur pelanggan (home, catalog, racik, cart, checkout, tracking, dll.)
│   │   ├── ml/                 # Halaman visualisasi forecast & food waste
│   │   └── staff/              # Halaman operasional staf
│   └── main.py                 # Titik masuk utama (entry point) aplikasi
└── README.md
```

---

## 🧠 Penerapan Konsep PBO (OOP)

* **Encapsulation:** Pembungkusan atribut sensitif (seperti kredensial dan *password hash* pada kelas `Pengguna`) dengan metode validasi akses.
* **Inheritance:** Pewarisan atribut dan perilaku dari kelas induk `Pengguna` ke kelas turunan `Pelanggan` dan `Staf`, serta dari `Produk` ke `MenuSeblak` dan `Topping`.
* **Abstraction & Separation of Concerns:** Pemisahan tegas antara representasi data (`models/`), logika bisnis (`services/`), pengendali alur (`controllers/`), akses penyimpanan (`database/`), dan antarmuka grafis (`views/`).
* **Repository Pattern & Caching:** Abstraksi komunikasi HTTP/JSON melalui `AppsScriptRepository` dilengkapi *Time-To-Live (TTL) cache* untuk meminimalkan latensi jaringan.

---

## 🚀 Panduan Instalasi & Konfigurasi

### 1. Prasyarat
* **Python 3.11** atau lebih baru
* Koneksi internet aktif (untuk komunikasi dengan Google Apps Script API)
* Akun Google (untuk Google Spreadsheet & Google Apps Script)

### 2. Clone Repositori & Install Dependensi
```bash
git clone [https://github.com/USERNAME_KAMU/NAMA_REPO_KAMU.git](https://github.com/USERNAME_KAMU/NAMA_REPO_KAMU.git)
cd NAMA_REPO_KAMU
pip install customtkinter pillow requests pandas scikit-learn joblib openpyxl
```

### 3. Konfigurasi Database (Google Spreadsheet & Apps Script)
1. Buat file **Google Spreadsheet** baru di Google Drive.
2. Buka menu **Extensions → Apps Script**, lalu tempel kode backend `Code.gs` yang menangani endpoint `doGet` dan `doPost` (lengkap dengan `LockService` dan `API_KEY`).
3. Klik **Deploy → New deployment**, pilih tipe **Web app**:
   * **Execute as:** `Me`
   * **Who has access:** `Anyone`
4. Salin **Web App URL** (`/exec`) yang dihasilkan.
5. Buka berkas `src/database/connection.py` dan sesuaikan konfigurasi berikut (atau atur melalui *environment variables* `SEBLAKIN_GAS_URL` dan `SEBLAKIN_GAS_KEY`):
   ```python
   APPS_SCRIPT_URL = "[https://script.google.com/macros/s/URL_DEPLOY_KAMU/exec](https://script.google.com/macros/s/URL_DEPLOY_KAMU/exec)"
   API_KEY = "SEBLAKIN_SECRET_2026"
   ```

### 4. Inisialisasi Skema Tabel & Data Awal (*Seeder*)
Jalankan perintah berikut satu kali dari direktori utama proyek untuk membuat 16 tab *sheet* beserta *header* dan katalog produk awal secara otomatis di Spreadsheet:
```bash
python -c "import sys; sys.path.insert(0, 'src'); from database.schema import init_db; from database.seeder import seed_initial_data; init_db(); seed_initial_data(); print('Database siap!')"
```

### 5. Menjalankan Aplikasi
```bash
python src/main.py
```

---

## 🗄️ Daftar Entitas Spreadsheet

Aplikasi secara otomatis mengelola 16 tab *sheet* pada Google Spreadsheet:
`pengguna`, `pelanggan`, `staf`, `produk`, `menu_seblak`, `topping`, `bahan_baku`, `komposisi_bahan`, `pesanan`, `item_pesanan`, `transaksi`, `promo`, `loyalitas`, `favorit`, `ulasan`, dan `laporan_penjualan`.

---

## 📝 Catatan Pengembangan
* Pastikan seluruh pemanggilan jaringan di lapisan antarmuka menggunakan `run_async` (`src/database/async_helper.py`) agar jendela GUI tidak membeku saat menunggu respons server.
* Saat memperbarui kode `Code.gs` di Google Apps Script, selalu pilih **Deploy → Manage deployments → Edit → New version** agar perubahan aktif pada URL `/exec` yang sama.
