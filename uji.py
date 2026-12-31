"""Ukur pembaca ulasan dengan 100 ulasan berkunci, lalu baca ke-600 ulasan untuk laporannya. Butuh GEMINI_API_KEY, sekitar 30 panggilan model.

Jalankan: python uji.py          (yang sudah dibaca tidak dipanggil lagi; hapus hasil_uji.json untuk mengulang dari awal)
"""
import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from asisten import Asisten, kelompokkan, ringkas
from umum import MODEL, Laju, baca_kunci, buat_client, persen

CATATAN = Path("hasil_uji.json")
# Pembanding: apa yang didapat tanpa model sama sekali, cukup mencari kata.
KATA = {"rusak": ["rusak", "pecah", "bocor", "patah", "cacat", "mati", "tidak berfungsi", "penyok"], "tidak_sesuai": ["tidak sesuai", "ga sesuai", "gak sesuai", "beda", "salah"],
        "kurang": ["kurang", "tidak lengkap", "cuma", "hanya"], "mutu": ["tipis", "kasar", "jelek", "kualitas"], "pengiriman": ["lama", "lambat", "kurir", "packing", "kemasan"],
        "pelayanan": ["respon", "balas", "chat", "seller", "penjual"], "harga": ["mahal", "harga", "over price"]}


def baca_csv(nama):
    with open(nama, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def cari_kata(teks):
    return {t for t, kata in KATA.items() if any(k in teks.lower() for k in kata)}


def nilai(kunci, tebakan):
    """tebakan: {id: himpunan topik}. Topik di kolom `boleh` tidak wajib ditemukan dan tidak dianggap salah, karena bisa diperdebatkan."""
    wajib = {k["id"]: set(filter(None, k["topik"].split("|"))) for k in kunci}
    boleh = {k["id"]: set(filter(None, k["boleh"].split("|"))) for k in kunci}
    ketemu, total = sum(len(wajib[i] & tebakan[i]) for i in wajib), sum(map(len, wajib.values()))
    sebut, asing = sum(len(tebakan[i]) for i in wajib), [(i, t) for i in wajib for t in sorted(tebakan[i] - wajib[i] - boleh[i])]
    lewat = [(i, t) for i in wajib for t in sorted(wajib[i] - tebakan[i])]
    bersih = [i for i in wajib if not wajib[i] and not boleh[i]]
    return {"ditemukan": persen(ketemu, total), "benar": persen(sebut - len(asing), sebut),
            "bersih": persen(sum(not tebakan[i] for i in bersih), len(bersih)), "asing": asing, "lewat": lewat}


def laporan(ulasan, kunci, hasil):
    teks = {u["id"]: u["ulasan"] for u in ulasan}
    model = nilai(kunci, {k["id"]: {x["topik"] for x in hasil.get(k["id"], []) if x["cocok"]} for k in kunci})
    kata = nilai(kunci, {k["id"]: cari_kata(teks[k["id"]]) for k in kunci})
    semua = [k for h in hasil.values() for k in h]
    bintang = sum((int(u["bintang"]) <= 3) == (u["sentimen_manusia"] == "negatif") for u in ulasan)
    r = ringkas(ulasan, hasil)
    md = ["# Hasil uji", "", f"Model `{MODEL}`. 100 ulasan punya kunci topik di `set_uji.csv`. Kunci itu dibuat dengan bantuan AI (Claude) sebelum model yang diuji dijalankan, ",
          "jadi periksa sendiri sebagian sebelum memakainya untuk keputusan.", "", "| Ukuran | Model | Pencarian kata biasa |", "|---|---|---|",
          f"| Keluhan yang ditemukan | {model['ditemukan']} | {kata['ditemukan']} |", f"| Topik yang disebut memang benar | {model['benar']} | {kata['benar']} |",
          f"| Ulasan tanpa keluhan dibiarkan kosong | {model['bersih']} | {kata['bersih']} |", "",
          f"Bukti yang benar-benar ada di ulasannya: {persen(sum(k['cocok'] for k in semua), len(semua))}. Yang tidak cocok tidak dihitung di laporan.", "",
          f"**Sentimen tidak perlu model.** Aturan \"bintang 3 ke bawah = negatif\" sudah cocok dengan label manusia di {persen(bintang, len(ulasan))}.", "",
          "## Yang meleset", "", "Terlewat:", ""]
    md += [f"- **{i}** {t}: {teks[i][:160]}" for i, t in model["lewat"]] or ["- Tidak ada."]
    md += ["", "Disebut padahal tidak ada di kunci:", ""] + ([f"- **{i}** {t}: {teks[i][:160]}" for i, t in model["asing"]] or ["- Tidak ada."])
    md += ["", f"## Isi {r['dibaca']} ulasan", "", f"{r['mengeluh']} dari {r['dibaca']} ulasan memuat keluhan. {r['tak_terbaca']} ulasan tidak terbaca.", "",
           "| Keluhan | Ulasan | Contoh |", "|---|---|---|"]
    md += [f"| {t['topik']} | {t['jumlah']} ({str(t['persen']).replace('.', ',')}%) | {t['contoh'][:140]} |" for t in r["topik"]]
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    if not baca_kunci():
        sys.exit("Isi dulu GEMINI_API_KEY di environment variable.")
    ulasan, hasil = baca_csv("data/ulasan.csv"), {}
    if CATATAN.exists():
        hasil = json.loads(CATATAN.read_text(encoding="utf-8"))
    bot = Asisten(buat_client(baca_kunci()), MODEL, tahan=Laju().tunggu)
    with ThreadPoolExecutor(3) as kolam:
        for h, pakai in kolam.map(bot.baca, kelompokkan([u for u in ulasan if u["id"] not in hasil])):
            hasil.update(h)
            CATATAN.write_text(json.dumps(hasil, ensure_ascii=False), encoding="utf-8")
            print(len(hasil), "ulasan terbaca", pakai, flush=True)
    Path("HASIL-UJI.md").write_text(laporan(ulasan, baca_csv("set_uji.csv"), hasil), encoding="utf-8")
    print(Path("HASIL-UJI.md").read_text(encoding="utf-8"))
