import re

from models.pelanggan import Pelanggan


class AuthController:
    """Registrasi dan login pelanggan (disimpan di memori selama aplikasi berjalan)."""

    POLA_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")
    PASSWORD_MINIMAL = 6

    def __init__(self, users: list[Pelanggan] | None = None):
        self._users: list[Pelanggan] = list(users) if users else []
        self._counter = len(self._users) + 1
        self._active_user: Pelanggan | None = None

    def register(self, email: str, nama: str, password: str) -> tuple[bool, str, Pelanggan | None]:
        email_clean = email.strip().lower()
        nama_clean = nama.strip()

        if not email_clean or not nama_clean or not password:
            return False, "E-mail, nama, dan password wajib diisi.", None

        if not self.POLA_EMAIL.match(email_clean):
            return False, "Format e-mail tidak valid.", None

        if len(password) < self.PASSWORD_MINIMAL:
            return False, f"Password minimal {self.PASSWORD_MINIMAL} karakter.", None

        for user in self._users:
            if user.email.lower() == email_clean:
                return False, "E-mail sudah terdaftar.", None

        user_id = f"PLG{self._counter:03d}"
        self._counter += 1

        # Alamat dikosongkan dulu; pelanggan mengisinya dari halaman Profile.
        new_user = Pelanggan(
            id_pengguna=user_id,
            nama=nama_clean,
            email=email_clean,
            password=password,
            alamat="",
        )
        self._users.append(new_user)
        return True, f"Akun '{nama_clean}' berhasil dibuat.", new_user

    def login(self, identifier: str, password: str) -> tuple[bool, str, Pelanggan | None]:
        key = identifier.strip()
        if not key or not password:
            return False, "Username/e-mail dan password wajib diisi.", None

        # Cocokkan berdasarkan e-mail atau nama
        for user in self._users:
            profil = user.tampilkan_profil()
            cocok_identitas = (
                user.email.lower() == key.lower()
                or profil.get("Nama", "").lower() == key.lower()
            )
            if cocok_identitas and user.login(user.email, password):
                self._active_user = user
                return True, f"Selamat datang, {profil.get('Nama', user.email)}!", user

        return False, "Kredensial tidak valid.", None

    def logout(self) -> bool:
        if self._active_user is not None:
            self._active_user.logout()
            self._active_user = None
            return True
        return False

    @property
    def active_user(self) -> Pelanggan | None:
        return self._active_user
