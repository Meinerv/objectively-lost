# services/loyalty_service.py

from models.loyalitas import Loyalitas


class LoyaltyService:
    """Poin loyalitas per pelanggan yang tersinkron dengan riwayat pesanan."""

    RUPIAH_PER_POIN = 1000   # belanja Rp 1.000 -> 1 poin
    NILAI_POIN = 50          # 1 poin = potongan Rp 50
    TIER = [("Bronze", 0), ("Silver", 100), ("Gold", 300)]

    def __init__(self, order_service=None):
        self.order_service = order_service
        self._akun = {}
        self._total_diperoleh = {}
        self._pesanan_earned = {}
        self._pesanan_spent = {}
        self._pending_spent = {}

    @staticmethod
    def _id(pelanggan):
        return pelanggan.tampilkan_profil()["ID Pengguna"]

    def _milik(self, pelanggan):
        id_pelanggan = self._id(pelanggan)
        if id_pelanggan not in self._akun:
            self._akun[id_pelanggan] = Loyalitas(f"LOY-{id_pelanggan}", pelanggan)
            self._total_diperoleh[id_pelanggan] = 0
            self._pesanan_earned[id_pelanggan] = set()
            self._pesanan_spent[id_pelanggan] = set()
            self._pending_spent[id_pelanggan] = 0
        self._sinkron_dari_pesanan(id_pelanggan)
        return self._akun[id_pelanggan]

    def _sinkron_dari_pesanan(self, id_pelanggan: str) -> None:
        """Menarik poin dari pesanan berstatus 'Selesai' agar saldo tidak reset saat restart."""
        if self.order_service is None:
            return

        akun = self._akun[id_pelanggan]
        earned_set = self._pesanan_earned[id_pelanggan]
        spent_set = self._pesanan_spent[id_pelanggan]

        daftar = list(reversed(self.order_service.semua_pesanan(id_pelanggan)))
        for o in daftar:
            nomor = str(o.get("nomor") or "").strip()
            if not nomor:
                continue

            status = str(o.get("status") or "").strip()

            # 1. Poin yang diperoleh dari pesanan selesai
            if status == "Selesai" and nomor not in earned_set:
                poin_dapat = int(float(o.get("poin_diperoleh") or 0))
                if poin_dapat <= 0:
                    poin_dapat = self.poin_dari_total(o.get("total") or 0)
                    if poin_dapat > 0 and hasattr(self.order_service, "catat_poin"):
                        self.order_service.catat_poin(nomor, poin_dapat)

                if poin_dapat > 0 and akun.tambah_poin(poin_dapat):
                    self._total_diperoleh[id_pelanggan] += poin_dapat
                earned_set.add(nomor)

            # 2. Poin yang ditukar saat checkout (selain pesanan dibatalkan)
            if status != "Dibatalkan" and nomor not in spent_set:
                poin_pakai = int(float(o.get("poin_dipakai") or 0))
                if poin_pakai > 0:
                    if self._pending_spent[id_pelanggan] >= poin_pakai:
                        self._pending_spent[id_pelanggan] -= poin_pakai
                    else:
                        akun.tukar_poin(poin_pakai)
                spent_set.add(nomor)

    def saldo(self, pelanggan):
        return self._milik(pelanggan).cek_saldo()

    def riwayat(self, pelanggan):
        return self._milik(pelanggan).tampilkan_riwayat_poin()

    def poin_dari_total(self, total):
        return int(float(total or 0)) // self.RUPIAH_PER_POIN

    def nilai_rupiah(self, poin):
        return int(poin) * self.NILAI_POIN

    def tambah_dari_pesanan(self, pelanggan, total, nomor=None):
        akun = self._milik(pelanggan)
        id_pelanggan = self._id(pelanggan)
        if nomor and str(nomor) in self._pesanan_earned[id_pelanggan]:
            return 0

        poin = self.poin_dari_total(total)
        if poin > 0 and akun.tambah_poin(poin):
            self._total_diperoleh[id_pelanggan] += poin
            if nomor:
                self._pesanan_earned[id_pelanggan].add(str(nomor))
            return poin
        return 0

    def poin_maksimal(self, pelanggan, batas_rupiah):
        """Poin terbanyak yang bisa dipakai tanpa melebihi batas rupiah."""
        return max(0, min(self.saldo(pelanggan), int(batas_rupiah) // self.NILAI_POIN))

    def tukar(self, pelanggan, poin):
        akun = self._milik(pelanggan)
        if akun.tukar_poin(poin):
            id_pelanggan = self._id(pelanggan)
            self._pending_spent[id_pelanggan] += int(poin)
            return True
        return False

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