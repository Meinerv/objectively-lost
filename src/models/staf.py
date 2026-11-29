
class Staf:
    def __init__(self, id_staf, nama, jabatan):
        self.id_staf = id_staf
        self.nama = nama
        self.jabatan = jabatan

    def tampilkan_info(self):
        return (
            f"ID Staf  : {self.id_staf}\n"
            f"Nama     : {self.nama}\n"
            f"Jabatan  : {self.jabatan}"
        )
