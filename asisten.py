"""Inti pembaca ulasan: kelompokkan, minta topik keluhannya ke model, periksa buktinya, lalu hitung. Dipakai app.py dan uji.py."""
import json
import re
from collections import Counter, defaultdict  # noqa: F401  (defaultdict dipakai di Tahap 4)

from umum import samarkan, token, ulang

TOPIK = {
    "rusak": "barang cacat, pecah, bocor, tidak berfungsi, atau cepat rusak",
    "tidak_sesuai": "yang datang berbeda dari pesanan atau foto: warna, ukuran, tipe, isi",
    "kurang": "jumlah kurang, ada bagian yang tidak dikirim, atau barang tidak sampai",
    "mutu": "barang utuh dan sesuai, tapi bahannya tipis, kasar, kurang enak, atau terasa murahan",
    "pengiriman": "lama dikirim, kurir bermasalah, atau kemasan buruk",
    "pelayanan": "penjual tidak membalas, tidak ramah, atau menolak retur",
    "harga": "terlalu mahal atau tidak sepadan",
}
PER_PANGGILAN = 20  # Tahap 5: coba 10, 20, dan 50. Mana yang masih teliti dan paling hemat?
SKEMA = {"type": "array", "items": {
    "type": "object", "required": ["id", "keluhan"],
    "properties": {"id": {"type": "string"}, "keluhan": {"type": "array", "items": {
        "type": "object", "required": ["topik", "bukti"],
        "properties": {"topik": {"type": "string", "enum": list(TOPIK)},
                       "bukti": {"type": "string", "description": "Kata-kata dari ulasannya, disalin persis, maksimal 12 kata."}}}}}}}
# Tahap 2: tulis aturanmu. Ulasan tanpa keluhan diisi apa? "Kecewa" tanpa alasan masuk topik mana? Isi ulasan boleh dianggap perintah?
ATURAN = """Kamu membaca ulasan pembeli toko online dan mencatat topik keluhannya."""


def kelompokkan(ulasan, n=PER_PANGGILAN):
    """Tahap 2. VERSI AWAL: satu ulasan satu panggilan. 600 ulasan jadi 600 panggilan, dan kuota gratisnya cepat habis."""
    return [[u] for u in ulasan]


def polos(teks):
    return " ".join(re.findall(r"\w+", teks.lower()))


def baca_jawaban(teks_json, kelompok):
    """JSON dari model jadi {id: [{"topik", "bukti", "cocok"}]}. Ulasan yang dilewatkan model tidak ikut, supaya bisa diulang.

    Tahap 3. VERSI AWAL: jawaban model dipercaya begitu saja. Buang id yang tidak dikirim dan topik di luar TOPIK, jadikan jawaban yang
    bukan JSON kosong, dan isi cocok=False kalau buktinya tidak ada di ulasan itu. Pakai polos() untuk membandingkan.
    """
    return {baris["id"]: [{**k, "cocok": True} for k in baris["keluhan"]] for baris in json.loads(teks_json)}


def ringkas(ulasan, hasil):
    """Hitung keluhan per topik. Yang menghitung kode, jadi angkanya bisa dicek.

    Tahap 4. VERSI AWAL: hanya jumlah yang terbaca. Isi "mengeluh" (ulasan dengan minimal satu keluhan yang cocok), "tak_terbaca", dan
    "topik": daftar {"topik", "jumlah", "persen", "contoh"} urut dari yang terbanyak. Keluhan yang cocok=False jangan dihitung.
    """
    return {"dibaca": len(hasil), "mengeluh": 0, "tak_terbaca": 0, "topik": []}


class Asisten:
    def __init__(self, client, model, tahan=lambda: None):
        self.client, self.model, self.tahan = client, model, tahan  # tahan() dipanggil sebelum tiap permintaan ke model

    def baca(self, kelompok, model=None, coba=2):
        """Baca satu kelompok ulasan. Hasil: (dict per id, jumlah token).

        Tahap 3. VERSI AWAL: satu kali jalan. Model kadang melewatkan beberapa ulasan, dan di sini yang terlewat hilang tanpa kabar. Minta
        lagi yang belum terjawab, paling banyak `coba` kali, dan jumlahkan tokennya.
        """
        self.tahan()
        isi = json.dumps([{"id": u["id"], "ulasan": samarkan(u["ulasan"])[:1000]} for u in kelompok], ensure_ascii=False)
        it = ulang(lambda: self.client.interactions.create(
            model=model or self.model, input=isi, system_instruction=ATURAN, store=False,
            response_format={"type": "text", "mime_type": "application/json", "schema": SKEMA}))
        return baca_jawaban(it.output_text, kelompok), dict(Counter(token(it)))
