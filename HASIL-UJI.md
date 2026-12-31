# Hasil uji

Model `gemini-3.5-flash-lite`. 100 ulasan punya kunci topik di `set_uji.csv`. Kunci itu dibuat dengan bantuan AI (Claude) sebelum model yang diuji dijalankan, 
jadi periksa sendiri sebagian sebelum memakainya untuk keputusan.

| Ukuran | Model | Pencarian kata biasa |
|---|---|---|
| Keluhan yang ditemukan | 57 dari 59 (97%, rentang 88-99%) | 39 dari 59 (66%, rentang 53-77%) |
| Topik yang disebut memang benar | 70 dari 71 (99%, rentang 92-100%) | 58 dari 96 (60%, rentang 50-70%) |
| Ulasan tanpa keluhan dibiarkan kosong | 43 dari 43 (100%, rentang 92-100%) | 24 dari 43 (56%, rentang 41-70%) |

Bukti yang benar-benar ada di ulasannya: 439 dari 443 (99%, rentang 98-100%). Yang tidak cocok tidak dihitung di laporan.

**Sentimen tidak perlu model.** Aturan "bintang 3 ke bawah = negatif" sudah cocok dengan label manusia di 577 dari 600 (96%, rentang 94-97%).

## Yang meleset

Terlewat:

- **r072** mutu: Kualitas produk kurang memuaskan
- **r396** tidak_sesuai: Beratnya tidak sesuai.. Katanya dirubah kok ga ada perbaikan dalam hal berat produk dan packing.. Pdhl sy mau blanja banyak.. Tapi mhl diongkir.. Pdhl berat rii

Disebut padahal tidak ada di kunci:

- **r443** tidak_sesuai: Bagus banget, hasilnya matte dan ga kering di bibir, di kulit gelap juga cocok. Dan tadi dicoba pake masker ga nyeplak lipstiknya. Cuma sayang warnya merahnya k

## Isi 600 ulasan

336 dari 600 ulasan memuat keluhan. 0 ulasan tidak terbaca.

| Keluhan | Ulasan | Contoh |
|---|---|---|
| rusak | 125 (20,8%) | Udah sampenya lama bgd semingguan trs pas barangnya di coba malah patah. Sialan kan! |
| mutu | 88 (14,7%) | bahan adem tapi tipis sekali, terawang klo dipakai. sesuai dg harga lah... Bahannya adem. |
| tidak_sesuai | 72 (12,0%) | Beli 3 kg minta dimix pisang yg msh hijau & kuning eh dikirim kuning semua... Hadeeehh |
| pengiriman | 56 (9,3%) | saya sarankan jangan transaksi sama toko ini, pesanan saya sampai saat ini belum dikirim... selalu bohong klo ditanya... |
| pelayanan | 47 (7,8%) | Gak guna dibeli, aplikasi semua gabisa. Moka Cashlez semua gabisa. dulu beli apa juga ga connect. no recomended. harga mahal. support jelek |
| kurang | 39 (6,5%) | status pesanan sudah selesai dati kemarin sore tapi ternyata produknya belum saya terima sampai hari ini |
| harga | 12 (2,0%) | Mic Speakernya Rusak, suaranya terlampau kecil banget, nyaris gak bisa dengar. hmm not worth it. gak di cek dulu sebelum kirim! |
