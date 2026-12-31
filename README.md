# Pembaca ulasan

Ulasan pembeli jadi daftar keluhan yang paling sering, lengkap dengan kutipannya. Dibuat untuk pemilik toko online yang ulasannya terlalu banyak untuk
dibaca satu per satu, dan ingin tahu apa yang diperbaiki lebih dulu.

![Daftar keluhan dari 100 ulasan contoh, diurutkan dari yang paling sering](docs/aplikasi.png)

> Ini **contoh hasil jadi** untuk proyek portofolio Bootcamp AI Engineer anakdata. Kerangka untuk dikerjakan sendiri ada di branch [`main`](../../tree/main).

## Hasil uji

100 ulasan diberi kunci topik sebelum model dijalankan, lalu hasilnya dibandingkan dengan pencarian kata biasa ([HASIL-UJI.md](HASIL-UJI.md)).

| | Model | Pencarian kata |
|---|---|---|
| Keluhan yang ditemukan | 57 dari 59 (97%, rentang 88-99%) | 39 dari 59 (66%) |
| Topik yang disebut memang benar | 70 dari 71 (99%, rentang 92-100%) | 58 dari 96 (60%) |
| Ulasan tanpa keluhan dibiarkan kosong | 43 dari 43 | 24 dari 43 |

**Kegagalan yang ditemukan:** dua keluhan terlewat. Salah satunya hanya berbunyi "Kualitas produk kurang memuaskan". Selain itu, 4 dari 443 kutipan bukti
tidak persis sama dengan ulasannya, jadi tidak ikut dihitung di laporan.

**Yang sengaja tidak memakai model:** menebak ulasan positif atau negatif. Aturan "bintang 3 ke bawah berarti negatif" sudah cocok dengan label manusia di
577 dari 600 ulasan, tanpa biaya sama sekali.

## Cara kerjanya

```mermaid
flowchart LR
  C[CSV ulasan] --> K[Kelompok 20 ulasan]
  K --> G[Gemini: topik keluhan dan kutipan buktinya]
  G --> L{Semua ulasan dijawab?}
  L -->|belum| K
  L -->|sudah| B{Kutipannya ada di ulasan?}
  B -->|ya| R[Dihitung di laporan]
  B -->|tidak| X[Tidak dihitung]
```

| Keputusan | Alasannya |
|---|---|
| Tujuh topik tetap, bukan bebas | Jumlahnya bisa dibandingkan antar bulan |
| Dua puluh ulasan per panggilan | 600 ulasan cukup 30 panggilan, jadi muat di kuota gratis |
| Ulasan yang terlewat diminta ulang | Model kadang melompati satu baris di daftar panjang |
| Tiap topik wajib punya kutipan | Pemilik toko bisa memeriksa sendiri, dan karangan mudah ketahuan |

## Menjalankan

```bash
pip install -r requirements.txt
python tes_asisten.py                # tes kode, tanpa API key
export GEMINI_API_KEY=...            # key gratis dari Google AI Studio
streamlit run app.py
python uji.py                        # baca 600 ulasan dan ukur, sekitar 3 menit
```

## Batasan

- Kunci 100 ulasannya dibuat pembuat proyek ini dengan bantuan AI. Orang lain bisa menilai beberapa ulasan secara berbeda.
- Membaca ulasan yang sama dua kali bisa menggeser jumlah beberapa topik sebanyak satu atau dua ulasan.
- Datanya sampel seimbang per kategori, jadi persentasenya tidak menggambarkan seluruh toko online.
- Ulasan toko sungguhan bisa memuat nama atau nomor HP. Hapus dulu sebelum diunggah, karena isinya dikirim ke Gemini API.

## Sumber data

`data/ulasan.csv` adalah 600 ulasan dari **PRDECT-ID** (Sutoyo dkk., 2022, *Data in Brief* 44:108554), lisensi CC BY 4.0, lewat
[Hugging Face](https://huggingface.co/datasets/ZakyF/PRDECT-ID). Yang diubah: diambil 100 per kategori, nama produk dan lokasi dibuang, dan ulasan yang
memuat data pribadi tidak diikutkan. Label sentimennya dari pembuat dataset.
