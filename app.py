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
  --kertas:#F1F3F7;
  --tinta:#172036;
  --abu:#5F6B7E;
  --garis:#DDE1E8;
  --merah:#D13B2F;
  --kuning:#F6C04A;
  --kuning-tua:#E0A92E;
  --kuning-muda:#FDF0CC;
}

body, .stApp, p, label, li, textarea, input, button,
[data-testid="stMarkdownContainer"], [data-baseweb="tab"]{
  font-family:'Instrument Sans', system-ui, sans-serif;
}
.stApp{ background:var(--kertas); }
.block-container{ max-width:640px; padding:1.4rem 1rem 4rem; }
header[data-testid="stHeader"]{ background:transparent; }
footer, [data-testid="stToolbar"], #MainMenu{ display:none !important; }

/* ---------- Hero ---------- */
.hero{
  position:relative; overflow:hidden;
  background-color:var(--tinta);
  background-image:radial-gradient(rgba(255,255,255,.08) 1px, transparent 1.5px);
  background-size:14px 14px;
  border-radius:16px; padding:24px 20px 18px; margin:0 0 1.2rem;
}
.hero::after{
  content:""; position:absolute; right:6px; top:12px; width:140px; height:120px;
  background:no-repeat center/contain url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 140 120'><g transform='rotate(10 70 60)'><rect x='22' y='34' width='104' height='56' rx='8' fill='%23D13B2F'/></g><g transform='rotate(-10 70 60)'><rect x='12' y='30' width='104' height='58' rx='8' fill='%23F6C04A'/><line x1='86' y1='30' x2='86' y2='88' stroke='%23172036' stroke-width='2' stroke-dasharray='4 4'/><circle cx='86' cy='30' r='6' fill='%23172036'/><circle cx='86' cy='88' r='6' fill='%23172036'/><text x='49' y='71' text-anchor='middle' font-family='Arial,sans-serif' font-weight='bold' font-size='36' fill='%23172036'>?</text><circle cx='101' cy='59' r='5' fill='%23D13B2F'/></g></svg>");
}
h1.judul{
  position:relative; z-index:1;
  font-family:'Bricolage Grotesque', sans-serif; font-weight:700;
  font-size:2.5rem; line-height:1; letter-spacing:-0.02em;
  color:#fff; margin:0 0 .7rem; padding:0;
}
p.sub{
  position:relative; z-index:1;
  color:#B8C2D3; font-size:1rem; line-height:1.5; margin:0 0 1.3rem; max-width:26ch;
}
.stat-baris{
  position:relative; z-index:1; display:flex; gap:8px; padding-top:1rem;
  border-top:2px dashed rgba(255,255,255,.22);
}
.stat{ flex:1; background:rgba(255,255,255,.09); border-radius:10px; padding:10px 12px; }
.stat .angka{
  font-family:'Bricolage Grotesque', sans-serif; font-weight:700;
  font-size:1.8rem; line-height:1.1; color:#fff;
}
.stat:nth-child(2) .angka{ color:var(--kuning); }
.stat .ket{ font-size:.8rem; color:#B8C2D3; margin-top:2px; }

/* ---------- Tab ---------- */
.stTabs [data-baseweb="tab-list"]{ gap:.4rem; border-bottom:none; }
.stTabs [data-baseweb="tab"]{
  padding:.55rem 1.1rem; font-weight:600; font-size:1rem; height:auto;
  border-radius:999px; background:#E3E7EE; color:var(--abu);
}
.stTabs [aria-selected="true"]{ background:var(--tinta); color:#fff; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"]{ display:none; }
[data-baseweb="tab-panel"]{
  background:#fff; border:1px solid var(--garis); border-radius:14px;
  padding:1.1rem 1rem 1.2rem !important; margin-top:.9rem;
}

/* ---------- Tombol ---------- */
.stButton, .stDownloadButton,
[data-testid="stButton"], [data-testid="stDownloadButton"]{ width:100%; }
.stButton > button, .stDownloadButton > button,
[data-testid="stButton"] > button, [data-testid="stDownloadButton"] > button{
  width:100%; min-height:3rem; border-radius:10px; font-weight:600; font-size:1rem;
}
.stButton > button[kind="primary"]{
  background:var(--merah); border-color:var(--merah); color:#fff;
  min-height:3.4rem; font-size:1.1rem;
}
.stButton > button[kind="primary"]:hover{ background:#B6302A; border-color:#B6302A; }
.stTextArea textarea{ font-size:1rem; border-radius:10px; }

/* ---------- Peserta ---------- */
.ringkas{ color:var(--abu); font-size:.92rem; margin:1rem 0 .6rem; }
.ringkas b{ color:var(--tinta); }
.chips{ display:flex; flex-wrap:wrap; gap:6px; margin-bottom:1rem; }
.chip{
  display:inline-flex; align-items:center; gap:7px; padding:4px 11px 4px 4px;
  background:#EEF1F6; border-radius:999px; font-size:.92rem; color:var(--tinta);
}
.chip i{
  width:24px; height:24px; border-radius:50%; display:inline-flex;
  align-items:center; justify-content:center; font-style:normal;
  font-size:.78rem; font-weight:600;
}
.chip.lain{ padding:4px 11px; color:var(--abu); }
.kosong{
  border:2px dashed var(--garis); border-radius:12px; padding:22px 16px;
  text-align:center; color:var(--abu); font-size:.95rem; margin-bottom:1rem;
}

/* ---------- Tiket ---------- */
.panggung{ position:relative; margin-top:1rem; }
.tiket{
  --tb:var(--garis);
  display:flex; position:relative; overflow:hidden;
  background:#fff; border:1px solid var(--tb); border-radius:12px; margin:0 0 12px;
}
.tiket::before, .tiket::after{
  content:""; position:absolute; right:75px; width:16px; height:16px;
  background:#fff; border:1px solid var(--tb); border-radius:50%;
}
.tiket::before{ top:-9px; }
.tiket::after{ bottom:-9px; }
.tiket .isi{ flex:1; min-width:0; padding:20px 18px 22px; }
.tiket .label{ font-size:.85rem; color:var(--abu); margin-bottom:3px; }
.tiket .nama{
  font-family:'Bricolage Grotesque', sans-serif; font-weight:700;
  font-size:1.9rem; line-height:1.12; letter-spacing:-0.01em;
  color:var(--tinta); overflow-wrap:anywhere;
}
.tiket .stub{
  width:84px; flex:none; border-left:2px dashed var(--tb);
  display:flex; align-items:center; justify-content:center;
  font-family:'Bricolage Grotesque', sans-serif; font-weight:700;
  font-size:1.7rem; color:#fff; background:var(--merah);
}
/* tiket sebelum diundi */
.tiket.kosong-tiket{ --tb:#C4CAD6; border-style:dashed; background:#FAFBFC; }
.tiket.kosong-tiket .nama{ color:#9AA3B2; font-size:1.4rem; }
.tiket.kosong-tiket .stub{ background:#E3E7EE; color:#9AA3B2; }
/* tiket saat mengacak */
.tiket.rolling .nama{ color:#98A2B3; }
.tiket.rolling .stub{ background:#98A2B3; }
/* tiket pemenang */
.tiket.menang{ --tb:var(--kuning-tua); background:var(--kuning); }
.tiket.menang .label{ color:#6B4E0A; }
.tiket.menang .stub{ background:var(--tinta); color:var(--kuning); }
.tiket.baru{ animation:muncul .35s ease-out both; }
@keyframes muncul{ from{ opacity:0; transform:translateY(8px);} to{ opacity:1; transform:none;} }

/* konfeti: sekali saja, saat hasil keluar */
.konfeti{ position:absolute; left:0; right:0; top:0; height:0; z-index:5; pointer-events:none; }
.konfeti i{
  position:absolute; top:0; width:8px; height:13px; border-radius:2px; opacity:0;
  animation:jatuh 1.7s ease-out forwards;
}
@keyframes jatuh{
  0%{ opacity:1; transform:translateY(-14px) rotate(0deg); }
  100%{ opacity:0; transform:translateY(240px) rotate(540deg); }
}
@media (prefers-reduced-motion: reduce){
  .tiket.baru{ animation:none; }
  .konfeti{ display:none; }
}

/* ---------- Hadiah ---------- */
.hk{
  border:1px solid var(--garis); border-radius:12px; padding:12px 14px;
  margin-bottom:10px; background:#FAFBFC;
}
.hk-atas{ display:flex; justify-content:space-between; align-items:baseline; gap:1rem; }
.hk-nama{ font-weight:600; color:var(--tinta); overflow-wrap:anywhere; }
.hk-sisa{ color:var(--abu); font-size:.88rem; flex:none; }
.bar{ height:6px; background:var(--garis); border-radius:99px; margin-top:10px; overflow:hidden; }
.bar i{ display:block; height:100%; background:var(--merah); border-radius:99px; }
.tiket .hadiah{
  display:inline-block; margin-top:10px; padding:3px 11px; border-radius:999px;
  background:rgba(23,32,54,.1); color:var(--tinta); font-size:.92rem; font-weight:600;
}
.rk-hadiah{ color:var(--abu); font-size:.9rem; margin:-4px 0 8px; }
.rk-hadiah b{ color:var(--tinta); }

/* ---------- Riwayat ---------- */
.rk{
  border:1px solid var(--garis); border-radius:12px; padding:12px 14px; margin-bottom:10px;
  background:#FAFBFC;
}
.rk .kepala{
  display:flex; justify-content:space-between; align-items:baseline;
  margin-bottom:8px; font-weight:600; color:var(--tinta);
}
.rk .kepala span{ color:var(--abu); font-weight:400; font-size:.88rem; }
.rk .isi-rk{ display:flex; flex-wrap:wrap; gap:6px; }
.pil{
  background:var(--kuning); color:var(--tinta); border-radius:999px;
  padding:5px 12px; font-size:.95rem; font-weight:500; overflow-wrap:anywhere;
}
.catatan{ text-align:center; color:var(--abu); font-size:.85rem; margin-top:1.5rem; }

@media (max-width: 480px){
  h1.judul{ font-size:2.2rem; }
  .tiket .nama{ font-size:1.6rem; }
  .hero::after{ width:120px; height:104px; right:2px; }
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
AVATAR = [("#D13B2F", "#fff"), ("#172036", "#fff"), ("#F6C04A", "#172036")]
KONFETI = ["#D13B2F", "#F6C04A", "#172036", "#3B6FB6", "#fff"]

if "daftar_nama" not in st.session_state:
    st.session_state.daftar_nama = ""
if "riwayat" not in st.session_state:
    st.session_state.riwayat = []      # list of dict: ronde, nama, waktu
if "hasil_terakhir" not in st.session_state:
    st.session_state.hasil_terakhir = None  # dict: ronde, nama (list)
if "ronde" not in st.session_state:
    st.session_state.ronde = 0
if "hadiah" not in st.session_state:
    st.session_state.hadiah = []       # list of dict: nama, jumlah
if "in_hadiah" not in st.session_state:
    st.session_state.in_hadiah = ""
if "in_jumlah" not in st.session_state:
    st.session_state.in_jumlah = 1
if "pesan_hadiah" not in st.session_state:
    st.session_state.pesan_hadiah = ""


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


CONTOH_HADIAH = [("Smartphone", 1), ("Headphone Bluetooth", 2), ("Voucher Belanja", 3)]


def tambah_hadiah():
    nama = " ".join(st.session_state.in_hadiah.split())
    jumlah = int(st.session_state.in_jumlah)
    if not nama:
        st.session_state.pesan_hadiah = "Isi nama hadiah dulu."
        return
    for h in st.session_state.hadiah:
        if h["nama"].casefold() == nama.casefold():
            h["jumlah"] += jumlah   # nama sama: jumlahnya digabung
            break
    else:
        st.session_state.hadiah.append({"nama": nama, "jumlah": jumlah})
    st.session_state.in_hadiah = ""
    st.session_state.in_jumlah = 1


def contoh_hadiah():
    st.session_state.hadiah = [{"nama": n, "jumlah": j} for n, j in CONTOH_HADIAH]


def kosongkan_hadiah():
    st.session_state.hadiah = []
    st.session_state.pop("hapus_pilih", None)


def hapus_hadiah():
    nama = st.session_state.get("hapus_pilih")
    st.session_state.hadiah = [h for h in st.session_state.hadiah if h["nama"] != nama]
    st.session_state.pop("hapus_pilih", None)


def sisa_hadiah():
    """Daftar (nama, jumlah, sisa) untuk tiap hadiah."""
    terbagi = {}
    for r in st.session_state.riwayat:
        if r.get("hadiah"):
            terbagi[r["hadiah"]] = terbagi.get(r["hadiah"], 0) + 1
    return [
        (h["nama"], h["jumlah"], max(0, h["jumlah"] - terbagi.get(h["nama"], 0)))
        for h in st.session_state.hadiah
    ]


def hapus_riwayat():
    st.session_state.riwayat = []
    st.session_state.hasil_terakhir = None
    st.session_state.ronde = 0


def tiket(label, nama, nomor, kelas="", hadiah=""):
    info = f'<div class="hadiah">Hadiah: {html.escape(hadiah)}</div>' if hadiah else ""
    return (
        f'<div class="tiket {kelas}">'
        f'<div class="isi"><div class="label">{html.escape(label)}</div>'
        f'<div class="nama">{html.escape(nama)}</div>{info}</div>'
        f'<div class="stub">{html.escape(str(nomor))}</div></div>'
    )


def konfeti():
    potongan = "".join(
        f'<i style="left:{random.randint(3, 96)}%;background:{random.choice(KONFETI)};'
        f'animation-delay:{random.random() * 0.4:.2f}s;'
        f'width:{random.randint(6, 9)}px;height:{random.randint(10, 15)}px"></i>'
        for _ in range(22)
    )
    return f'<div class="konfeti">{potongan}</div>'


def chip(nama, i):
    bg, fg = AVATAR[i % len(AVATAR)]
    return (
        f'<span class="chip"><i style="background:{bg};color:{fg}">'
        f'{html.escape(nama[:1].upper())}</i>{html.escape(nama)}</span>'
    )


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
peserta, jumlah_baris = ambil_peserta()
pemenang_sebelumnya = {r["nama"] for r in st.session_state.riwayat}
daftar_sisa = sisa_hadiah()
if st.session_state.hadiah:
    stat3, ket3 = sum(x[2] for x in daftar_sisa), "Hadiah tersisa"
else:
    stat3, ket3 = st.session_state.ronde, "Undian"

st.markdown(
    '<div class="hero">'
    '<h1 class="judul">Undian<br>Doorprize</h1>'
    '<p class="sub">Masukkan nama peserta, pilih jumlah pemenang, lalu acak.</p>'
    '<div class="stat-baris">'
    f'<div class="stat"><div class="angka">{len(peserta)}</div><div class="ket">Peserta</div></div>'
    f'<div class="stat"><div class="angka">{len(pemenang_sebelumnya)}</div><div class="ket">Sudah menang</div></div>'
    f'<div class="stat"><div class="angka">{stat3}</div><div class="ket">{ket3}</div></div>'
    '</div></div>',
    unsafe_allow_html=True,
)

tab_peserta, tab_hadiah, tab_undi, tab_riwayat = st.tabs(["Peserta", "Hadiah", "Undi", "Riwayat"])

# ---------------------------------------------------------------------------
# Tab 1: Peserta
# ---------------------------------------------------------------------------
with tab_peserta:
    st.text_area(
        "Daftar peserta (satu nama per baris)",
        key="daftar_nama",
        height=200,
        placeholder="Contoh:\nAditya Pratama\nBunga Lestari\nCahyo Nugroho",
    )

    c1, c2 = st.columns(2)
    c1.button("Isi contoh", on_click=isi_contoh)
    c2.button("Kosongkan", on_click=kosongkan)

    dobel = jumlah_baris - len(peserta)
    if peserta:
        ket = f"<b>{len(peserta)}</b> peserta terdaftar"
        if dobel > 0:
            ket += f", {dobel} nama dobel diabaikan"
        st.markdown(f'<div class="ringkas">{ket}</div>', unsafe_allow_html=True)

        tampil = peserta[:40]
        chips = "".join(chip(n, i) for i, n in enumerate(tampil))
        if len(peserta) > len(tampil):
            chips += f'<span class="chip lain">+{len(peserta) - len(tampil)} lainnya</span>'
        st.markdown(f'<div class="chips">{chips}</div>', unsafe_allow_html=True)
    else:
        st.markdown(
            '<div class="kosong" style="margin-top:1rem">Belum ada peserta.<br>'
            'Ketik nama di atas atau tekan Isi contoh.</div>',
            unsafe_allow_html=True,
        )

    st.file_uploader(
        "Atau unggah file .txt / .csv",
        type=["txt", "csv"],
        key="berkas",
        on_change=baca_file,
        help="Satu nama per baris. Untuk CSV, kolom pertama yang dipakai.",
    )

# ---------------------------------------------------------------------------
# Tab 2: Hadiah
# ---------------------------------------------------------------------------
with tab_hadiah:
    st.text_input(
        "Nama hadiah",
        key="in_hadiah",
        placeholder="Contoh: Headphone Bluetooth",
    )
    st.number_input("Jumlah", min_value=1, step=1, key="in_jumlah")
    st.button("Tambah hadiah", on_click=tambah_hadiah, type="primary")

    if st.session_state.pesan_hadiah:
        st.warning(st.session_state.pesan_hadiah)
        st.session_state.pesan_hadiah = ""

    if daftar_sisa:
        kartu = ""
        for nama, jumlah, sisa in daftar_sisa:
            persen = int((jumlah - sisa) / jumlah * 100)
            kartu += (
                f'<div class="hk"><div class="hk-atas"><span class="hk-nama">{html.escape(nama)}</span>'
                f'<span class="hk-sisa">sisa {sisa} dari {jumlah}</span></div>'
                f'<div class="bar"><i style="width:{persen}%"></i></div></div>'
            )
        st.markdown('<div style="margin-top:1.2rem">' + kartu + "</div>", unsafe_allow_html=True)

        st.selectbox("Hapus hadiah", [d[0] for d in daftar_sisa], key="hapus_pilih")
        st.button("Hapus yang dipilih", on_click=hapus_hadiah)
    else:
        st.markdown(
            '<div class="kosong" style="margin-top:1.2rem">Belum ada hadiah.<br>'
            'Tambahkan di atas, atau undian berjalan tanpa hadiah.</div>',
            unsafe_allow_html=True,
        )

    h1, h2 = st.columns(2)
    h1.button("Isi contoh hadiah", on_click=contoh_hadiah)
    h2.button("Kosongkan hadiah", on_click=kosongkan_hadiah)

# ---------------------------------------------------------------------------
# Tab 3: Undi
# ---------------------------------------------------------------------------
with tab_undi:
    sekali_menang = st.toggle(
        "Satu orang hanya bisa menang sekali",
        value=True,
        help="Kalau aktif, pemenang dari undian sebelumnya tidak ikut diundi lagi.",
    )

    if sekali_menang:
        kandidat = [n for n in peserta if n not in pemenang_sebelumnya]
    else:
        kandidat = list(peserta)

    tersedia = {n: sisa for n, _, sisa in daftar_sisa if sisa > 0}

    pesan_kosong = None
    if not peserta:
        pesan_kosong = ("Belum ada peserta", "Isi daftar di tab Peserta")
    elif not kandidat:
        pesan_kosong = ("Semua peserta sudah menang", "Matikan opsi di atas atau hapus riwayat")
    elif st.session_state.hadiah and not tersedia:
        pesan_kosong = ("Semua hadiah sudah dibagikan", "Tambah hadiah di tab Hadiah")

    if pesan_kosong:
        st.markdown(
            '<div class="panggung">'
            + tiket(pesan_kosong[0], pesan_kosong[1], "0", "kosong-tiket")
            + "</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="ringkas" style="margin-top:.6rem"><b>{len(kandidat)}</b> dari {len(peserta)} peserta ikut diundi</div>',
            unsafe_allow_html=True,
        )

        hadiah_pilih = ""
        batas = len(kandidat)
        if tersedia:
            hadiah_pilih = st.selectbox(
                "Hadiah yang diundi",
                list(tersedia),
                format_func=lambda n: f"{n} (sisa {tersedia[n]})",
            )
            batas = min(batas, tersedia[hadiah_pilih])

        jumlah = st.number_input(
            "Jumlah pemenang",
            min_value=1,
            max_value=batas,
            value=1,
            step=1,
        )
        acak = st.button("Acak sekarang", type="primary")

        layar = st.empty()

        if acak:
            # animasi singkat: nama berganti-ganti lalu melambat
            for i in range(16):
                layar.markdown(
                    '<div class="panggung">'
                    + tiket("Mengacak…", random.choice(kandidat), "?", "rolling", hadiah_pilih)
                    + "</div>",
                    unsafe_allow_html=True,
                )
                time.sleep(0.05 + i * 0.012)

            terpilih = random.SystemRandom().sample(kandidat, int(jumlah))
            st.session_state.ronde += 1
            waktu = sekarang().strftime("%H:%M:%S")
            for n in terpilih:
                st.session_state.riwayat.append(
                    {
                        "ronde": st.session_state.ronde,
                        "nama": n,
                        "waktu": waktu,
                        "hadiah": hadiah_pilih,
                    }
                )
            st.session_state.hasil_terakhir = {
                "ronde": st.session_state.ronde,
                "nama": terpilih,
                "hadiah": hadiah_pilih,
                "baru": True,
            }

        hasil = st.session_state.hasil_terakhir
        if hasil:
            semua = "".join(
                tiket(
                    "Pemenang" if len(hasil["nama"]) == 1 else f"Pemenang {i}",
                    n,
                    i,
                    "menang baru" if hasil.get("baru") else "menang",
                    hasil.get("hadiah", ""),
                )
                for i, n in enumerate(hasil["nama"], start=1)
            )
            layar.markdown(
                '<div class="panggung">'
                + (konfeti() if hasil.get("baru") else "")
                + semua
                + "</div>",
                unsafe_allow_html=True,
            )
            hasil["baru"] = False
        else:
            layar.markdown(
                '<div class="panggung">'
                + tiket("Siap diundi", "Tekan Acak sekarang", "?", "kosong-tiket", hadiah_pilih)
                + "</div>",
                unsafe_allow_html=True,
            )

# ---------------------------------------------------------------------------
# Tab 4: Riwayat
# ---------------------------------------------------------------------------
with tab_riwayat:
    if not st.session_state.riwayat:
        st.markdown(
            '<div class="kosong">Belum ada undian.<br>'
            'Hasil akan muncul di sini setelah kamu mengacak.</div>',
            unsafe_allow_html=True,
        )
    else:
        per_ronde = {}
        for r in st.session_state.riwayat:
            per_ronde.setdefault(r["ronde"], []).append(r)

        kartu = ""
        for no in sorted(per_ronde, reverse=True):
            baris = per_ronde[no]
            pil = "".join(f'<span class="pil">{html.escape(b["nama"])}</span>' for b in baris)
            h = baris[0].get("hadiah", "")
            info = f'<div class="rk-hadiah">Hadiah: <b>{html.escape(h)}</b></div>' if h else ""
            kartu += (
                f'<div class="rk"><div class="kepala">Undian ke-{no}'
                f'<span>{html.escape(baris[0]["waktu"])}</span></div>'
                f'{info}<div class="isi-rk">{pil}</div></div>'
            )
        st.markdown(kartu, unsafe_allow_html=True)

        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["undian_ke", "hadiah", "nama", "waktu"])
        for r in st.session_state.riwayat:
            w.writerow([r["ronde"], r.get("hadiah", ""), r["nama"], r["waktu"]])

        st.download_button(
            "Unduh hasil (CSV)",
            data=buf.getvalue().encode("utf-8-sig"),
            file_name="hasil_undian.csv",
            mime="text/csv",
        )
        st.button("Hapus riwayat", on_click=hapus_riwayat)

st.markdown(
    '<div class="catatan">Dibuat dengan Python dan Streamlit untuk Tugas PTI 12</div>',
    unsafe_allow_html=True,
)
