
import hashlib
import secrets
import hmac


class Pengguna:
    def __init__(self, id_pengguna, nama, email, password):
        self._id_pengguna = id_pengguna
        self._nama = nama
        self.email = email

        self.__password_hash = self.__buat_hash(password)

        self.__status_login = False

    def __buat_hash(self, password):
        salt = secrets.token_bytes(16)

        hasil_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt,
            100000
        )

        return salt.hex() + "$" + hasil_hash.hex()

    def __verifikasi_password(self, password):
        salt_hex, hash_asli = self.__password_hash.split("$")

        salt = bytes.fromhex(salt_hex)

        hash_baru = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt,
            100000
        )

        return hmac.compare_digest(
            hash_baru.hex(),
            hash_asli
        )

    def login(self, email, password):
        if email == self.email and self.__verifikasi_password(password):
            self.__status_login = True
            return True

        return False

    def logout(self):
        if self.__status_login:
            self.__status_login = False
            return True

        return False

    def tampilkan_profil(self):
        return {
            "ID Pengguna": self._id_pengguna,
            "Nama": self._nama,
            "Email": self.email
        }

    def cek_status_login(self):
        return self.__status_login
