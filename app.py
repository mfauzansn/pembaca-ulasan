import io

import pandas as pd
import streamlit as st

from asisten import PER_PANGGILAN, TOPIK, Asisten, kelompokkan, ringkas
from umum import MODEL, baca_kunci, buat_client, catat, dengan_cadangan, kode_galat, pesan_galat

BATAS = 200  # ulasan per kunjungan
NAMA = {"rusak": "Rusak", "tidak_sesuai": "Tidak sesuai", "kurang": "Tidak lengkap", "mutu": "Mutu kurang",
        "pengiriman": "Pengiriman", "pelayanan": "Pelayanan", "harga": "Harga"}

st.set_page_config(page_title="Pembaca ulasan")
st.title("Pembaca ulasan")
st.caption("Ulasan pembeli jadi daftar keluhan yang paling sering, lengkap dengan kutipannya.")
st.info("Ulasan dikirim ke Gemini API milik Google untuk dibaca. Hapus dulu nama, nomor HP, dan alamat pembeli dari berkasmu.")

kunci = baca_kunci()
if not kunci:
    st.error("GEMINI_API_KEY belum diisi di Secrets aplikasi.")
    st.stop()


@st.cache_resource
def siapkan(kunci):
    return Asisten(buat_client(kunci), MODEL)


berkas = st.file_uploader("CSV ulasan (butuh kolom bernama ulasan)", type="csv")
if berkas:
    try:
        data = pd.read_csv(io.BytesIO(berkas.getvalue()), dtype=str)
    except Exception:
        st.error("Berkasnya tidak terbaca sebagai CSV.")
        st.stop()
    if "ulasan" not in data:
        st.error(f"Kolom ulasan tidak ditemukan. Kolom yang ada: {', '.join(data.columns)}.")
        st.stop()
else:
    contoh = pd.read_csv("data/ulasan.csv", dtype=str)
    kategori = st.selectbox("Atau pakai ulasan contoh", sorted(contoh["kategori"].unique()))
    data = contoh[contoh["kategori"] == kategori]

data = data.dropna(subset=["ulasan"]).head(BATAS)
ulasan = [{"id": f"u{i}", "ulasan": t} for i, t in enumerate(data["ulasan"], 1)]
asal = hash(tuple(u["ulasan"] for u in ulasan))
st.session_state.setdefault("terpakai", 0)

if st.session_state.get("asal") != asal and ulasan:
    if st.session_state["terpakai"] + len(ulasan) > BATAS:
        st.warning(f"Batas {BATAS} ulasan per kunjungan sudah tercapai.")
    elif st.button(f"Baca {len(ulasan)} ulasan", type="primary"):
        hasil, maju = {}, st.progress(0.0, "Membaca ulasan...")
        try:
            for i, kel in enumerate(kelompokkan(ulasan), 1):
                h, pakai = dengan_cadangan(lambda model: siapkan(kunci).baca(kel, model=model))
                hasil.update(h)
                maju.progress(min(1.0, i * PER_PANGGILAN / len(ulasan)), f"{len(hasil)} ulasan terbaca")
                catat("baca", ulasan=len(kel), terbaca=len(h), **pakai)
        except Exception as e:
            catat("galat", kode=kode_galat(e))
            st.error(pesan_galat(e))
            st.stop()
        st.session_state.update(asal=asal, hasil=hasil, terpakai=st.session_state["terpakai"] + len(ulasan))
        st.rerun()

if st.session_state.get("asal") == asal:
    hasil = st.session_state["hasil"]
    r = ringkas(ulasan, hasil)
    st.subheader(f"{r['mengeluh']} dari {r['dibaca']} ulasan memuat keluhan")
    if r["tak_terbaca"]:
        st.warning(f"{r['tak_terbaca']} ulasan tidak terbaca dan tidak ikut dihitung.")
    if r["topik"]:
        st.bar_chart(pd.DataFrame({"Keluhan": [NAMA[t["topik"]] for t in r["topik"]], "Jumlah ulasan": [t["jumlah"] for t in r["topik"]]}),
                     x="Keluhan", y="Jumlah ulasan", horizontal=True, sort="-Jumlah ulasan", color="#8f1d2c")
    for t in r["topik"]:
        with st.expander(f"{NAMA[t['topik']]}: {t['jumlah']} ulasan ({str(t['persen']).replace('.', ',')}%)"):
            st.caption(TOPIK[t["topik"]].capitalize() + ".")
            for u in [u for u in ulasan if any(k["topik"] == t["topik"] and k["cocok"] for k in hasil.get(u["id"], []))][:8]:
                st.text("- " + u["ulasan"])
    baris = [{"ulasan": u["ulasan"], "topik": NAMA[k["topik"]], "bukti": k["bukti"]} for u in ulasan for k in hasil.get(u["id"], []) if k["cocok"]]
    st.download_button("Unduh CSV", pd.DataFrame(baris).to_csv(index=False).encode("utf-8-sig"), "keluhan.csv", "text/csv")
