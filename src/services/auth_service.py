# services/auth_service.py

import json
import re
from datetime import datetime
from database.repository import AppsScriptRepository
from models.pelanggan import Pelanggan


class AuthService:
    """Registrasi dan login pelanggan tersinkron ke Google Spreadsheet."""

    POLA_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")
    PASSWORD_MINIMAL = 6

    def __init__(self, pelanggan_repo=None):
        self.repo = pelanggan_repo or AppsScriptRepository("pelanggan", pk_column="id_pelanggan")
        self.daftar_pelanggan = []
        self._muat_dari_spreadsheet()

    @staticmethod
    def _normalisasi_email(email):
        return (email or "").strip().lower()

    @staticmethod
    def _ekstrak_kredensial(pelanggan_obj) -> str:
        """Mengambil semua atribut password/hash/salt milik objek Pelanggan."""
        cred = {}
        for k, v in vars(pelanggan_obj).items():
            if any(kata in k.lower() for kata in ("pass", "hash", "salt")):
                if isinstance(v, bytes):
                    cred[k] = {"__bytes__": v.hex()}
                else:
                    cred[k] = v
        return json.dumps(cred, ensure_ascii=False)

    @staticmethod
    def _pulihkan_kredensial(pelanggan_obj, stored_value: str) -> None:
        """Memulihkan atribut password/hash/salt ke objek Pelanggan saat dimuat ulang."""
        if not stored_value:
            return
        try:
            if stored_value.strip().startswith("{"):
                cred = json.loads(stored_value)
                for k, v in cred.items():
                    if isinstance(v, dict) and "__bytes__" in v:
                        setattr(pelanggan_obj, k, bytes.fromhex(v["__bytes__"]))
                    else:
                        setattr(pelanggan_obj, k, v)
                return
        except Exception:
            pass

        # Fallback jika data lama berupa string biasa
        for k in vars(pelanggan_obj):
            if any(kata in k.lower() for kata in ("pass", "hash")):
                setattr(pelanggan_obj, k, stored_value)

    def _muat_dari_spreadsheet(self):
        if self.repo is None:
            return
        try:
            rows = self.repo.get_all(force_refresh=True)
            hasil = []
            for r in rows:
                id_plg = str(r.get("id_pelanggan", "")).strip()
                nama = str(r.get("nama", "")).strip()
                email = self._normalisasi_email(r.get("email", ""))
                stored_pw = str(r.get("password_hash", ""))
                alamat = str(r.get("alamat", "")).strip() or "-"
                if not id_plg or not email:
                    continue

                plg = Pelanggan(id_plg, nama, email, "placeholder123", alamat)
                self._pulihkan_kredensial(plg, stored_pw)
                hasil.append(plg)
            self.daftar_pelanggan = hasil
            print(f"[AuthService] Berhasil memuat {len(hasil)} akun pelanggan dari Spreadsheet.")
        except Exception as exc:
            print(f"[AuthService] Gagal memuat data pelanggan dari Spreadsheet: {exc}")

    def registrasi(self, nama, email, password, alamat="-"):
        nama = (nama or "").strip()
        email = self._normalisasi_email(email)
        alamat = (alamat or "").strip() or "-"

        if not nama or not email or not password:
            return False, "Nama, email, dan password wajib diisi."

        if not self.POLA_EMAIL.match(email):
            return False, "Format email tidak valid."

        if len(password) < self.PASSWORD_MINIMAL:
            return False, f"Password minimal {self.PASSWORD_MINIMAL} karakter."

        if self._cari_by_email(email) is not None:
            return False, "Email sudah terdaftar."

        id_baru = f"PLG{len(self.daftar_pelanggan) + 1:03d}"
        pelanggan_baru = Pelanggan(id_baru, nama, email, password, alamat)

        if self.repo is not None:
            try:
                self.repo.insert({
                    "id_pelanggan": id_baru,
                    "nama": nama,
                    "email": email,
                    "password_hash": self._ekstrak_kredensial(pelanggan_baru),
                    "alamat": alamat,
                    "created_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
                })
            except Exception as exc:
                return False, f"Gagal menyimpan ke Spreadsheet: {exc}"

        self.daftar_pelanggan.append(pelanggan_baru)
        return True, "Registrasi berhasil."

    def login(self, email, password):
        email_norm = self._normalisasi_email(email)
        pelanggan = self._cari_by_email(email_norm)

        if pelanggan is None and self.repo is not None:
            self._muat_dari_spreadsheet()
            pelanggan = self._cari_by_email(email_norm)

        if pelanggan is not None and pelanggan.login(pelanggan.email, password):
            return pelanggan

        return None

    def logout(self, pelanggan):
        if pelanggan is None:
            return False
        return pelanggan.logout()

    def _cari_by_email(self, email):
        for pelanggan in self.daftar_pelanggan:
            if pelanggan.email.lower() == email:
                return pelanggan
        return None