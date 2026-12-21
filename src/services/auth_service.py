# services/auth_service.py

import json
import re
from datetime import datetime
from database.repository import AppsScriptRepository
from models.pelanggan import Pelanggan
from models.staf import Staf


class AuthService:
    """Registrasi pelanggan dan login multi-role (Staf & Pelanggan) via Spreadsheet."""

    POLA_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")
    PASSWORD_MINIMAL = 6

    def __init__(self, pelanggan_repo=None, staf_repo=None):
        self.repo = pelanggan_repo or AppsScriptRepository("pelanggan", pk_column="id_pelanggan")
        self.staf_repo = staf_repo or AppsScriptRepository("staf", pk_column="id_staf")
        self.daftar_pelanggan = []
        self.daftar_staf = []
        self._muat_dari_spreadsheet()

    @staticmethod
    def _normalisasi_email(email):
        return (email or "").strip().lower()

    @staticmethod
    def _ekstrak_kredensial(user_obj) -> str:
        """Mengekstrak atribut password_hash privat milik Pengguna agar bisa disimpan ke Spreadsheet."""
        cred = {}
        for k, v in vars(user_obj).items():
            if any(kata in k.lower() for kata in ("pass", "hash", "salt")):
                cred[k] = {"__bytes__": v.hex()} if isinstance(v, bytes) else v
        return json.dumps(cred, ensure_ascii=False)

    @staticmethod
    def _pulihkan_kredensial(user_obj, stored_value: str) -> None:
        """Memulihkan atribut password_hash ke objek Staf/Pelanggan saat dimuat dari Spreadsheet."""
        if not stored_value:
            return
        try:
            if stored_value.strip().startswith("{"):
                cred = json.loads(stored_value)
                for k, v in cred.items():
                    if isinstance(v, dict) and "__bytes__" in v:
                        setattr(user_obj, k, bytes.fromhex(v["__bytes__"]))
                    else:
                        setattr(user_obj, k, v)
                return
        except Exception:
            pass

        for k in vars(user_obj):
            if any(kata in k.lower() for kata in ("pass", "hash")):
                setattr(user_obj, k, stored_value)

    def _muat_dari_spreadsheet(self):
        # 1. Muat daftar akun staf dari tab 'staf'
        if self.staf_repo is not None:
            try:
                staf_rows = self.staf_repo.get_all(force_refresh=True)
                hasil_staf = []
                for r in staf_rows:
                    id_staf = str(r.get("id_staf", "")).strip()
                    nama = str(r.get("nama", "")).strip()
                    email = self._normalisasi_email(r.get("email", ""))
                    stored_pw = str(r.get("password_hash", ""))
                    jabatan = str(r.get("jabatan", "")).strip() or "Staf"
                    if not id_staf or not email:
                        continue

                    id_pengguna = str(r.get("id_pengguna") or f"USR-{id_staf}").strip()
                    staf_obj = Staf(id_pengguna, nama, email, "placeholder123", id_staf, jabatan)
                    self._pulihkan_kredensial(staf_obj, stored_pw)
                    hasil_staf.append(staf_obj)
                self.daftar_staf = hasil_staf
            except Exception as exc:
                print(f"[AuthService] Gagal memuat data staf: {exc}")

        # 2. Muat daftar akun pelanggan dari tab 'pelanggan'
        if self.repo is not None:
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
            except Exception as exc:
                print(f"[AuthService] Gagal memuat data pelanggan: {exc}")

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

        if self._cari_by_email(email) is not None or self._cari_staf_by_email(email) is not None:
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

        # 1. Cek apakah akun Staf
        staf = self._cari_staf_by_email(email_norm)
        if staf is not None and staf.login(staf.email, password):
            return staf

        # 2. Cek apakah akun Pelanggan
        pelanggan = self._cari_by_email(email_norm)
        if pelanggan is None:
            self._muat_dari_spreadsheet()
            staf = self._cari_staf_by_email(email_norm)
            if staf is not None and staf.login(staf.email, password):
                return staf
            pelanggan = self._cari_by_email(email_norm)

        if pelanggan is not None and pelanggan.login(pelanggan.email, password):
            return pelanggan

        return None

    def logout(self, user):
        if user is None:
            return False
        return user.logout()

    def _cari_by_email(self, email):
        for pelanggan in self.daftar_pelanggan:
            if pelanggan.email.lower() == email:
                return pelanggan
        return None

    def _cari_staf_by_email(self, email):
        for staf in self.daftar_staf:
            if staf.email.lower() == email:
                return staf
        return None