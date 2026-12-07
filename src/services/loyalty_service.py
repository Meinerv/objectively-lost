# services/loyalty_service.py

from models.loyalitas import Loyalitas


class LoyaltyService:
    """Poin loyalitas per pelanggan (memakai model Loyalitas)."""

    RUPIAH_PER_POIN = 1000   # belanja Rp 1.000 -> 1 poin
    NILAI_POIN = 50          # 1 poin = potongan Rp 50
    TIER = [("Bronze", 0), ("Silver", 100), ("Gold", 300)]

    def __init__(self):
        self._akun = {}
        self._total_diperoleh = {}

    @staticmethod
    def _id(pelanggan):
        return pelanggan.tampilkan_profil()["ID Pengguna"]

    def _milik(self, pelanggan):
        id_pelanggan = self._id(pelanggan)
        if id_pelanggan not in self._akun:
            self._akun[id_pelanggan] = Loyalitas(f"LOY-{id_pelanggan}", pelanggan)
            self._total_diperoleh[id_pelanggan] = 0
        return self._akun[id_pelanggan]

    def saldo(self, pelanggan):
        return self._milik(pelanggan).cek_saldo()

    def riwayat(self, pelanggan):
        return self._milik(pelanggan).tampilkan_riwayat_poin()

    def poin_dari_total(self, total):
        return int(total) // self.RUPIAH_PER_POIN

    def nilai_rupiah(self, poin):
        return int(poin) * self.NILAI_POIN

    def tambah_dari_pesanan(self, pelanggan, total):
        poin = self.poin_dari_total(total)
        if poin > 0 and self._milik(pelanggan).tambah_poin(poin):
            self._total_diperoleh[self._id(pelanggan)] += poin
            return poin
        return 0

    def poin_maksimal(self, pelanggan, batas_rupiah):
        """Poin terbanyak yang bisa dipakai tanpa melebihi batas rupiah."""
        return max(0, min(self.saldo(pelanggan), int(batas_rupiah) // self.NILAI_POIN))

    def tukar(self, pelanggan, poin):
        return self._milik(pelanggan).tukar_poin(poin)

    def kembalikan(self, pelanggan, poin):
        """Mengembalikan poin yang dipakai pada pesanan yang dibatalkan."""
        return self._milik(pelanggan).tambah_poin(poin)

    def info_tier(self, pelanggan):
        self._milik(pelanggan)
        total = self._total_diperoleh[self._id(pelanggan)]

        tier_sekarang, batas_sekarang = self.TIER[0]
        berikutnya = None
        for i, (nama, batas) in enumerate(self.TIER):
            if total >= batas:
                tier_sekarang, batas_sekarang = nama, batas
                berikutnya = self.TIER[i + 1] if i + 1 < len(self.TIER) else None

        if berikutnya is None:
            return {"tier": tier_sekarang, "total": total, "berikutnya": None,
                    "sisa": 0, "progres": 1.0}

        nama_next, batas_next = berikutnya
        progres = (total - batas_sekarang) / (batas_next - batas_sekarang)
        return {"tier": tier_sekarang, "total": total, "berikutnya": nama_next,
                "sisa": batas_next - total, "progres": progres}
