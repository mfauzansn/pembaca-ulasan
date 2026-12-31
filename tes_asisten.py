"""Tes kode tanpa API key dan tanpa internet. Jalankan: python tes_asisten.py

Gemini diganti ClientTiruan, jadi yang diuji hanya kodemu. Mutu jawabannya diukur terpisah dengan uji.py.
"""
import json
import sys
from types import SimpleNamespace

import asisten

ULASAN = [{"id": "r1", "ulasan": "Lem nya gak kuat, baru 2 hari copot. Chat ga dibales"}, {"id": "r2", "ulasan": "mantap, sesuai pesanan"},
          {"id": "r3", "ulasan": "Pesan 2 datang 1, hubungi 0812-3456-7890"}]
R1 = {"id": "r1", "keluhan": [{"topik": "rusak", "bukti": "baru 2 hari copot"}, {"topik": "pelayanan", "bukti": "chat ga dibales"}]}
R2, R3 = {"id": "r2", "keluhan": []}, {"id": "r3", "keluhan": [{"topik": "kurang", "bukti": "Pesan 2 datang 1"}]}


class ClientTiruan:
    def __init__(self, *jawaban):
        self.jawaban, self.diminta = list(jawaban), []
        self.interactions = SimpleNamespace(create=self._jawab)

    def _jawab(self, **isi):
        self.diminta.append(isi)
        j = self.jawaban.pop(0) if len(self.jawaban) > 1 else self.jawaban[0]
        return SimpleNamespace(output_text=j if isinstance(j, str) else json.dumps(j), model=isi["model"],
                               usage=SimpleNamespace(total_input_tokens=10, total_output_tokens=2, total_thought_tokens=0))


def semua_ulasan_masuk_kelompok():
    k = asisten.kelompokkan(list(range(45)), 20)
    assert [len(x) for x in k] == [20, 20, 5] and sum(k, []) == list(range(45)), "45 ulasan harus jadi kelompok berisi 20, 20, dan 5."


def jawaban_sah_terbaca():
    h = asisten.baca_jawaban(json.dumps([R1, R2, R3]), ULASAN)
    assert set(h) == {"r1", "r2", "r3"} and h["r2"] == [], "Tiga ulasan harus terbaca, dan r2 tanpa keluhan."
    assert [k["topik"] for k in h["r1"]] == ["rusak", "pelayanan"] and all(k["cocok"] for k in h["r1"]), "Buktinya ada di ulasan r1, jadi harus cocok."


def bukti_karangan_ditandai():
    salah = {"id": "r2", "keluhan": [{"topik": "harga", "bukti": "kemahalan banget"}, {"topik": "rusak", "bukti": ""}]}
    h = asisten.baca_jawaban(json.dumps([salah]), ULASAN)
    assert [k["cocok"] for k in h["r2"]] == [False, False], "Bukti yang tidak ada di ulasannya harus cocok=False."


def jawaban_aneh_dibuang():
    aneh = [{"id": "r9", "keluhan": []}, {"id": "r1"}, "teks", {"id": "r2", "keluhan": [{"topik": "cuaca", "bukti": "mantap"}]}]
    try:
        h = asisten.baca_jawaban(json.dumps(aneh), ULASAN)
    except (KeyError, TypeError, AttributeError) as e:
        raise AssertionError(f"Jawaban yang bentuknya aneh mematikan program ({type(e).__name__}).")
    assert h == {"r2": []}, f"Id asing, baris tanpa keluhan, dan topik di luar daftar harus dibuang. Hasilnya {h}"
    assert asisten.baca_jawaban("maaf, tidak bisa", ULASAN) == {}, "Jawaban yang bukan JSON harus jadi kosong."


def yang_terlewat_diulang():
    c = ClientTiruan([R1, R2], [R3])
    h, pakai = asisten.Asisten(c, "model-uji").baca(ULASAN)
    assert set(h) == {"r1", "r2", "r3"}, "r3 dilewatkan model di panggilan pertama dan harus diminta lagi."
    kedua = [u["id"] for u in json.loads(c.diminta[1]["input"])]
    assert kedua == ["r3"] and pakai["token_masuk"] == 20, "Yang diulang hanya r3, dan tokennya dijumlahkan."


def ringkasan_dihitung_kode():
    h = asisten.baca_jawaban(json.dumps([R1, {"id": "r2", "keluhan": [{"topik": "rusak", "bukti": "pecah"}]}]), ULASAN)
    r = asisten.ringkas(ULASAN, h)
    assert (r["dibaca"], r["mengeluh"], r["tak_terbaca"]) == (2, 1, 1), f"Dua terbaca, satu mengeluh, satu tidak terbaca. Hasilnya {r}"
    assert {t["topik"]: t["jumlah"] for t in r["topik"]} == {"rusak": 1, "pelayanan": 1}, "Keluhan yang buktinya tidak cocok jangan dihitung."


def data_pribadi_disamarkan():
    c = ClientTiruan([R1, R2, R3])
    asisten.Asisten(c, "model-uji").baca(ULASAN)
    assert "0812" not in c.diminta[0]["input"] and c.diminta[0]["store"] is False, "Nomor HP ikut terkirim ke model."


TES = [("kelompok", semua_ulasan_masuk_kelompok), ("jawaban", jawaban_sah_terbaca), ("jawaban", bukti_karangan_ditandai), ("jawaban", jawaban_aneh_dibuang),
       ("ulang", yang_terlewat_diulang), ("ringkasan", ringkasan_dihitung_kode), ("guardrail", data_pribadi_disamarkan)]


def main():
    lulus = 0
    for bagian, tes in TES:
        nama = f"{bagian}: {tes.__name__}"
        try:
            tes()
            lulus += 1
            print(f"LULUS  {nama}")
        except AssertionError as e:
            print(f"BELUM  {nama}\n       {e}")
        except Exception as e:
            print(f"GALAT  {nama}\n       {type(e).__name__}: {e}")
    print(f"\n{lulus} dari {len(TES)} tes lulus.")
    return lulus == len(TES)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
