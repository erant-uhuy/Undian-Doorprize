"""
Undian Doorprize - Random Picker
Dibuat dengan Python + Streamlit.

Jalankan lokal:  streamlit run app.py
"""

import csv
import html
import io
import random
import time
from datetime import datetime

import streamlit as st

try:
    from zoneinfo import ZoneInfo
    ZONA = ZoneInfo("Asia/Jakarta")
except Exception:  # fallback kalau tzdata tidak ada
    ZONA = None

st.set_page_config(
    page_title="Undian Doorprize",
    page_icon="🎟️",
    layout="centered",
)

# ---------------------------------------------------------------------------
# Tampilan
# ---------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=Instrument+Sans:wght@400;500;600&display=swap');

:root{
  --kertas:#F5F6F8;
  --tinta:#1B2A41;
  --abu:#667085;
  --garis:#D8DDE5;
  --merah:#C8372D;
}

body, .stApp, p, label, li, textarea, input, button,
[data-testid="stMarkdownContainer"], [data-baseweb="tab"]{
  font-family:'Instrument Sans', system-ui, sans-serif;
}
.stApp{ background:var(--kertas); }
.block-container{ max-width:640px; padding:2rem 1.1rem 4rem; }
header[data-testid="stHeader"]{ background:transparent; }
footer, [data-testid="stToolbar"], #MainMenu{ display:none !important; }

/* Hero */
.hero{
  background:var(--tinta); border-radius:14px; padding:22px 20px 18px;
  margin:0 0 1.4rem;
}
h1.judul{
  font-family:'Bricolage Grotesque', sans-serif;
  font-weight:700; font-size:2.2rem; line-height:1.05;
  letter-spacing:-0.02em; color:#fff; margin:0 0 .5rem; padding:0;
}
p.sub{ color:#B8C2D3; font-size:1rem; line-height:1.5; margin:0 0 1.1rem; max-width:34ch; }
.stat-baris{
  display:flex; gap:10px; padding-top:1rem;
  border-top:2px dashed rgba(255,255,255,.22);
}
.stat{
  flex:1; background:rgba(255,255,255,.08); border-radius:10px; padding:10px 12px;
}
.stat .angka{
  font-family:'Bricolage Grotesque', sans-serif; font-weight:700;
  font-size:1.7rem; line-height:1.1; color:#fff;
}
.stat .ket{ font-size:.8rem; color:#B8C2D3; margin-top:2px; }

/* Kartu isi tab */
[data-baseweb="tab-panel"]{
  background:#fff; border:1px solid var(--garis); border-radius:12px;
  padding:1.1rem 1rem 1.2rem !important; margin-top:1rem;
}
[data-testid="stVerticalBlockBorderWrapper"]{
  background:#fff; border-color:var(--garis) !important; border-radius:12px;
}

/* Tab */
.stTabs [data-baseweb="tab-list"]{ gap:1.4rem; border-bottom:1px solid var(--garis); }
.stTabs [data-baseweb="tab"]{ padding:.7rem 0; font-weight:600; font-size:1rem; }

/* Tombol */
.stButton, .stDownloadButton,
[data-testid="stButton"], [data-testid="stDownloadButton"]{ width:100%; }
.stButton > button, .stDownloadButton > button,
[data-testid="stButton"] > button, [data-testid="stDownloadButton"] > button{
  width:100%; min-height:3rem; border-radius:8px; font-weight:600; font-size:1rem;
}
.stButton > button[kind="primary"]{ background:var(--merah); border-color:var(--merah); color:#fff; }
.stButton > button[kind="primary"]:hover{ background:#AE2F26; border-color:#AE2F26; }

/* Input */
.stTextArea textarea{ font-size:1rem; border-radius:8px; }

/* Ringkasan kecil */
.ringkas{ color:var(--abu); font-size:.92rem; margin:.4rem 0 1rem; }
.ringkas b{ color:var(--tinta); }

/* Tiket pemenang */
.tiket{
  display:flex; position:relative; overflow:hidden;
  background:#fff; border:1px solid var(--garis); border-radius:10px;
  margin:0 0 12px;
}
.tiket::before, .tiket::after{
  content:""; position:absolute; right:75px; width:16px; height:16px;
  background:var(--kertas); border:1px solid var(--garis); border-radius:50%;
}
.tiket::before{ top:-9px; }
.tiket::after{ bottom:-9px; }
.tiket .isi{ flex:1; min-width:0; padding:20px 18px 22px; }
.tiket .label{ font-size:.85rem; color:var(--abu); margin-bottom:2px; }
.tiket .nama{
  font-family:'Bricolage Grotesque', sans-serif; font-weight:700;
  font-size:1.9rem; line-height:1.15; letter-spacing:-0.01em;
  color:var(--tinta); overflow-wrap:anywhere;
}
.tiket .stub{
  width:84px; flex:none; border-left:2px dashed var(--garis);
  display:flex; align-items:center; justify-content:center;
  font-family:'Bricolage Grotesque', sans-serif; font-weight:700;
  font-size:1.6rem; color:#fff; background:var(--merah);
}
.tiket.rolling .nama{ color:#98A2B3; }
.tiket.rolling .stub{ background:#98A2B3; }
.tiket.baru{ animation:muncul .35s ease-out both; }
@keyframes muncul{ from{ opacity:0; transform:translateY(8px);} to{ opacity:1; transform:none;} }
@media (prefers-reduced-motion: reduce){ .tiket.baru{ animation:none; } }

/* Riwayat */
.ronde{ margin:1.2rem 0 .4rem; font-weight:600; color:var(--tinta); }
.ronde span{ color:var(--abu); font-weight:400; font-size:.9rem; margin-left:.4rem; }
.baris{
  display:flex; justify-content:space-between; gap:1rem;
  padding:.65rem 0; border-bottom:1px solid var(--garis);
}
.baris .n{ overflow-wrap:anywhere; }
.baris .w{ color:var(--abu); font-size:.9rem; flex:none; }

@media (max-width: 480px){
  h1.judul{ font-size:2rem; }
  .tiket .nama{ font-size:1.5rem; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Data & state
# ---------------------------------------------------------------------------
CONTOH = [
    "Aditya Pratama", "Bunga Lestari", "Cahyo Nugroho", "Dewi Anggraini",
    "Eko Saputra", "Fitri Handayani", "Gilang Ramadhan", "Hana Permata",
    "Indra Wijaya", "Jihan Safitri", "Kevin Maulana", "Laras Wulandari",
]

if "daftar_nama" not in st.session_state:
    st.session_state.daftar_nama = ""
if "riwayat" not in st.session_state:
    st.session_state.riwayat = []      # list of dict: ronde, nama, waktu
if "hasil_terakhir" not in st.session_state:
    st.session_state.hasil_terakhir = None  # dict: ronde, nama (list)
if "ronde" not in st.session_state:
    st.session_state.ronde = 0


def bersihkan(daftar):
    """Hapus baris kosong dan nama dobel (tidak peduli huruf besar/kecil)."""
    terlihat, hasil = set(), []
    for n in daftar:
        n = " ".join(n.split())
        kunci = n.casefold()
        if n and kunci not in terlihat:
            terlihat.add(kunci)
            hasil.append(n)
    return hasil


def ambil_peserta():
    mentah = st.session_state.daftar_nama.splitlines()
    return bersihkan(mentah), len([x for x in mentah if x.strip()])


def sekarang():
    return datetime.now(ZONA) if ZONA else datetime.now()


# Callback tombol
def isi_contoh():
    st.session_state.daftar_nama = "\n".join(CONTOH)


def kosongkan():
    st.session_state.daftar_nama = ""


def baca_file():
    f = st.session_state.get("berkas")
    if f is None:
        return
    teks = f.getvalue().decode("utf-8-sig", errors="ignore")
    if f.name.lower().endswith(".csv"):
        baris = [r[0] for r in csv.reader(io.StringIO(teks)) if r]
    else:
        baris = teks.splitlines()
    st.session_state.daftar_nama = "\n".join(bersihkan(baris))


def hapus_riwayat():
    st.session_state.riwayat = []
    st.session_state.hasil_terakhir = None
    st.session_state.ronde = 0


def tiket(label, nama, nomor, kelas=""):
    return (
        f'<div class="tiket {kelas}">'
        f'<div class="isi"><div class="label">{html.escape(label)}</div>'
        f'<div class="nama">{html.escape(nama)}</div></div>'
        f'<div class="stub">{html.escape(str(nomor))}</div></div>'
    )


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
peserta, jumlah_baris = ambil_peserta()
pemenang_sebelumnya = {r["nama"] for r in st.session_state.riwayat}

st.markdown(
    '<div class="hero">'
    '<h1 class="judul">Undian Doorprize</h1>'
    '<p class="sub">Masukkan nama peserta, pilih jumlah pemenang, lalu acak.</p>'
    '<div class="stat-baris">'
    f'<div class="stat"><div class="angka">{len(peserta)}</div><div class="ket">Peserta</div></div>'
    f'<div class="stat"><div class="angka">{len(pemenang_sebelumnya)}</div><div class="ket">Sudah menang</div></div>'
    f'<div class="stat"><div class="angka">{st.session_state.ronde}</div><div class="ket">Undian</div></div>'
    '</div></div>',
    unsafe_allow_html=True,
)

tab_peserta, tab_undi, tab_riwayat = st.tabs(["Peserta", "Undi", "Riwayat"])

# ---------------------------------------------------------------------------
# Tab 1: Peserta
# ---------------------------------------------------------------------------
with tab_peserta:
    st.text_area(
        "Daftar peserta (satu nama per baris)",
        key="daftar_nama",
        height=260,
        placeholder="Contoh:\nAditya Pratama\nBunga Lestari\nCahyo Nugroho",
    )

    dobel = jumlah_baris - len(peserta)
    ket = f"<b>{len(peserta)}</b> peserta terdaftar"
    if dobel > 0:
        ket += f", {dobel} nama dobel diabaikan"
    st.markdown(f'<div class="ringkas">{ket}</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    c1.button("Isi contoh", on_click=isi_contoh)
    c2.button("Kosongkan", on_click=kosongkan)

    st.file_uploader(
        "Atau unggah file .txt / .csv",
        type=["txt", "csv"],
        key="berkas",
        on_change=baca_file,
        help="Satu nama per baris. Untuk CSV, kolom pertama yang dipakai.",
    )

# ---------------------------------------------------------------------------
# Tab 2: Undi
# ---------------------------------------------------------------------------
with tab_undi:
    sekali_menang = st.toggle(
        "Satu orang hanya bisa menang sekali",
        value=True,
        help="Kalau aktif, pemenang dari ronde sebelumnya tidak ikut diundi lagi.",
    )

    if sekali_menang:
        kandidat = [n for n in peserta if n not in pemenang_sebelumnya]
    else:
        kandidat = list(peserta)

    if not peserta:
        st.info("Belum ada peserta. Isi dulu di tab Peserta.")
    elif not kandidat:
        st.warning("Semua peserta sudah pernah menang. Matikan opsi di atas atau hapus riwayat.")
    else:
        st.markdown(
            f'<div class="ringkas"><b>{len(kandidat)}</b> dari {len(peserta)} peserta masih ikut diundi</div>',
            unsafe_allow_html=True,
        )
        jumlah = st.number_input(
            "Jumlah pemenang",
            min_value=1,
            max_value=len(kandidat),
            value=1,
            step=1,
        )
        acak = st.button("Acak sekarang", type="primary")

        layar = st.empty()

        if acak:
            # animasi singkat: nama berganti-ganti lalu melambat
            for i in range(16):
                layar.markdown(
                    tiket("Mengacak…", random.choice(kandidat), "?", "rolling"),
                    unsafe_allow_html=True,
                )
                time.sleep(0.05 + i * 0.012)

            terpilih = random.SystemRandom().sample(kandidat, int(jumlah))
            st.session_state.ronde += 1
            waktu = sekarang().strftime("%H:%M:%S")
            for n in terpilih:
                st.session_state.riwayat.append(
                    {"ronde": st.session_state.ronde, "nama": n, "waktu": waktu}
                )
            st.session_state.hasil_terakhir = {
                "ronde": st.session_state.ronde,
                "nama": terpilih,
                "baru": True,
            }

        hasil = st.session_state.hasil_terakhir
        if hasil:
            semua = "".join(
                tiket(
                    "Pemenang" if len(hasil["nama"]) == 1 else f"Pemenang {i}",
                    n,
                    i,
                    "baru" if hasil.get("baru") else "",
                )
                for i, n in enumerate(hasil["nama"], start=1)
            )
            layar.markdown(semua, unsafe_allow_html=True)
            hasil["baru"] = False

# ---------------------------------------------------------------------------
# Tab 3: Riwayat
# ---------------------------------------------------------------------------
with tab_riwayat:
    if not st.session_state.riwayat:
        st.info("Belum ada undian. Hasil akan muncul di sini setelah kamu mengacak.")
    else:
        per_ronde = {}
        for r in st.session_state.riwayat:
            per_ronde.setdefault(r["ronde"], []).append(r)

        for no in sorted(per_ronde, reverse=True):
            baris = per_ronde[no]
            st.markdown(
                f'<div class="ronde">Undian ke-{no}<span>{html.escape(baris[0]["waktu"])}</span></div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                "".join(
                    f'<div class="baris"><div class="n">{html.escape(b["nama"])}</div></div>'
                    for b in baris
                ),
                unsafe_allow_html=True,
            )

        st.write("")
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["undian_ke", "nama", "waktu"])
        for r in st.session_state.riwayat:
            w.writerow([r["ronde"], r["nama"], r["waktu"]])

        st.download_button(
            "Unduh hasil (CSV)",
            data=buf.getvalue().encode("utf-8-sig"),
            file_name="hasil_undian.csv",
            mime="text/csv",
        )
        st.button("Hapus riwayat", on_click=hapus_riwayat)
