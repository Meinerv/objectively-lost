# services/auth_service.py

import re

from models.pelanggan import Pelanggan


class AuthService:
    """Registrasi dan login pelanggan (disimpan di memori selama aplikasi berjalan)."""

    POLA_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")
    PASSWORD_MINIMAL = 6

    def __init__(self):
        self.daftar_pelanggan = []

    @staticmethod
    def _normalisasi_email(email):
        return (email or "").strip().lower()

    def registrasi(self, nama, email, password, alamat):
        nama = (nama or "").strip()
        email = self._normalisasi_email(email)
        alamat = (alamat or "").strip()

        if not nama or not email or not password or not alamat:
            return False, "Semua data harus diisi."

        if not self.POLA_EMAIL.match(email):
            return False, "Format email tidak valid."

        if len(password) < self.PASSWORD_MINIMAL:
            return False, f"Password minimal {self.PASSWORD_MINIMAL} karakter."

        if self._cari_by_email(email) is not None:
            return False, "Email sudah terdaftar."

        id_baru = f"PLG{len(self.daftar_pelanggan) + 1:03d}"
        pelanggan_baru = Pelanggan(id_baru, nama, email, password, alamat)
        self.daftar_pelanggan.append(pelanggan_baru)

        return True, "Registrasi berhasil."

    def login(self, email, password):
        pelanggan = self._cari_by_email(self._normalisasi_email(email))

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
