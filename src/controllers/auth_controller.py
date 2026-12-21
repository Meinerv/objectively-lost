from models.pelanggan import Pelanggan
from models.staf import Staf
from services.auth_service import AuthService


class AuthController:
    """Menghubungkan autentikasi GUI ke AuthService (Staf & Pelanggan)."""

    def __init__(self, auth_service: AuthService | None = None):
        self._auth_service = auth_service or AuthService()
        self._active_user: Pelanggan | Staf | None = None

    def register(self, email: str, nama: str, password: str) -> tuple[bool, str, Pelanggan | None]:
        email_clean = (email or "").strip().lower()
        nama_clean = (nama or "").strip()

        sukses, pesan = self._auth_service.registrasi(
            nama=nama_clean,
            email=email_clean,
            password=password,
            alamat="-",
        )
        if not sukses:
            return False, pesan, None

        new_user = self._auth_service._cari_by_email(email_clean)
        return True, f"Akun '{nama_clean}' berhasil dibuat.", new_user

    def login(self, identifier: str, password: str) -> tuple[bool, str, Pelanggan | Staf | None]:
        key = (identifier or "").strip()
        if not key or not password:
            return False, "Username/e-mail dan password wajib diisi.", None

        # 1. Coba login langsung via e-mail (otomatis cek Staf lalu Pelanggan)
        user = self._auth_service.login(key, password)

        # 2. Jika input berupa nama/username, cari e-mail pasangannya di Staf maupun Pelanggan
        if user is None:
            semua_akun = [*self._auth_service.daftar_staf, *self._auth_service.daftar_pelanggan]
            for kandidat in semua_akun:
                profil = kandidat.tampilkan_profil()
                if profil.get("Nama", "").lower() == key.lower():
                    user = self._auth_service.login(kandidat.email, password)
                    break

        if user is not None:
            self._active_user = user
            profil = user.tampilkan_profil()
            return True, f"Selamat datang, {profil.get('Nama', user.email)}!", user

        return False, "Kredensial tidak valid.", None

    def logout(self) -> bool:
        if self._active_user is not None:
            self._auth_service.logout(self._active_user)
            self._active_user = None
            return True
        return False

    @property
    def active_user(self) -> Pelanggan | Staf | None:
        return self._active_user