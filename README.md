# Pembaca ulasan (kerangka)

Proyek portofolio AI Engineer dengan **600 ulasan pembeli asli** berbahasa Indonesia. Kamu mengubah ulasan yang berantakan menjadi daftar keluhan yang bisa
ditindaklanjuti, lalu membuktikan bahwa hasilnya lebih baik daripada pencarian kata biasa. Kasus yang sama ada di tiket bantuan, survei karyawan, dan
komentar media sosial.

## Mulai

1. Klik **Use this template → Create a new repository**.
2. Buka di Codespaces atau laptop (Python 3.12), lalu jalankan:

   ```bash
   pip install -r requirements.txt
   python tes_asisten.py
   ```

3. Isi `GEMINI_API_KEY` di environment variable, lalu `streamlit run app.py`.

`tes_asisten.py` menulis `LULUS` atau `BELUM` untuk tujuh syarat, tanpa API key. Di awal dua yang lulus.

Tab **Actions** menjalankan tes yang sama tiap kali kamu push. Tandanya merah sampai semua tes lulus, dan itu wajar selama tahapnya belum selesai.

## Tahapnya

| Tahap | Yang jadi | Tes yang jadi LULUS |
|---|---|---|
| 1. Kenali datanya | baca 30 ulasan di `data/ulasan.csv`, tulis keluhan yang menurutmu paling sering | - |
| 2. Tanya per kelompok | `kelompokkan()` dan `ATURAN` | kelompok |
| 3. Jangan ada yang terlewat | `baca_jawaban()` dan permintaan ulang di `baca()` | jawaban, ulang |
| 4. Laporan | `ringkas()`: urutan keluhan, persen, dan kutipan | ringkasan |
| 5. Hemat kuota | bandingkan 5, 20, dan 50 ulasan per panggilan, lalu pilih | - |
| 6. Ukur | `python uji.py`, dibandingkan dengan pencarian kata, `HASIL-UJI.md` | - |
| 7. Tayang dan README | Streamlit Community Cloud, README dengan hasil uji dan satu kegagalan | - |

Panduan tiap tahap ada di LMS, kelas Bootcamp AI Engineer, sesi **Proyek data asli**.

## Yang membuat proyek ini milikmu

Tambahkan minimal satu: topik untuk usaha tertentu (misalnya kedai kopi atau klinik), 50 ulasan yang kamu beri kunci sendiri, atau perbandingan keluhan
dua kategori.

## Contoh hasil jadi

Branch [`contoh-jadi`](https://github.com/mfauzansn/pembaca-ulasan/tree/contoh-jadi) berisi satu cara menyelesaikannya. Buka sesudah kamu mencoba tiap tahap sendiri. Kalau dipakai untuk
portofolio, tulis bagian mana yang kamu kerjakan dan apa yang kamu ubah, karena itulah yang ditanyakan saat interview.

## Sumber data

`data/ulasan.csv` adalah 600 ulasan dari **PRDECT-ID** (Sutoyo dkk., 2022, *Data in Brief* 44:108554), lisensi CC BY 4.0, lewat
[Hugging Face](https://huggingface.co/datasets/ZakyF/PRDECT-ID). Yang diubah: diambil 100 per kategori, nama produk dan lokasi dibuang, dan ulasan yang
memuat data pribadi tidak diikutkan. Tulis sumber ini di README-mu juga.
