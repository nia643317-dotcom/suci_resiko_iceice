# ============================================================
# Dashboard Klasifikasi Risiko Ice-Ice Rumput Laut Sulawesi Tenggara
# Gaussian Process, Nearest Centroid, dan Forward Chaining Certainty Factor
# Jalankan: streamlit run app.py
# ============================================================
import copy
import json
import operator
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.gaussian_process import GaussianProcessClassifier
from sklearn.gaussian_process.kernels import RBF
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.neighbors import NearestCentroid
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
st.set_page_config(page_title="Risiko Ice-Ice Rumput Laut Sultra", page_icon="🌊", layout="wide")

CLASSES = ["Rendah", "Sedang", "Tinggi"]
WARNA = {"Rendah": "#2e9e6b", "Sedang": "#e0a526", "Tinggi": "#d64545"}
FITUR = ["Kedalaman_cm", "Arus_cm_s", "Nitrat_ppm", "Fosfat_ppm"]
BASE = Path(__file__).parent
REPO = "https://github.com/nia643317-dotcom/suci_resiko_iceice"

# ------------------------------------------------------------
# Gaya tampilan
# ------------------------------------------------------------
st.markdown(
    """
<style>
.block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
.hero {background: linear-gradient(135deg, #0b3c5d 0%, #1d7874 100%); color: #fff;
       padding: 1.6rem 1.8rem; border-radius: 16px; margin-bottom: 1.1rem;}
.hero h1 {color: #fff; font-size: 1.75rem; margin: 0 0 .35rem 0; line-height: 1.25;}
.hero p {color: #d6ecec; margin: 0; font-size: .95rem;}
.kartu {background: #ffffff; border: 1px solid #e3eaee; border-radius: 14px; padding: 1rem 1.1rem;
        box-shadow: 0 1px 4px rgba(11,60,93,.07); height: 100%;}
.kartu .angka {font-size: 1.9rem; font-weight: 700; color: #0b3c5d; line-height: 1.1;}
.kartu .label {font-size: .82rem; color: #5b6b76; margin-top: .25rem;}
.badge {display: inline-block; padding: .35rem 1rem; border-radius: 999px; color: #fff;
        font-weight: 700; font-size: 1.25rem;}
.catatan {background: #fff7e6; border-left: 5px solid #e0a526; padding: .8rem 1rem;
          border-radius: 8px; font-size: .92rem; color: #4a3b10;}
</style>
""",
    unsafe_allow_html=True,
)


def kartu(angka, label):
    return f'<div class="kartu"><div class="angka">{angka}</div><div class="label">{label}</div></div>'


def badge(kelas):
    return f'<span class="badge" style="background:{WARNA[kelas]}">{kelas}</span>'


# ------------------------------------------------------------
# Data (Safia, 2021) dan label
# ------------------------------------------------------------
@st.cache_data
def muat_data():
    kolom = ["Kelompok", "Perlakuan", "Kedalaman_cm", "Prevalensi_persen", "Arus_cm_s", "Nitrat_ppm", "Fosfat_ppm"]
    baris = [
        ("I", "A", 50, 6.266, 20.98, 0.0398, 0.0041),
        ("I", "B", 100, 7.460, 24.01, 0.0330, 0.0039),
        ("I", "C", 200, 8.943, 28.94, 0.0319, 0.0037),
        ("II", "A", 50, 7.166, 20.98, 0.0398, 0.0041),
        ("II", "B", 100, 8.352, 24.01, 0.0330, 0.0039),
        ("II", "C", 200, 9.518, 28.94, 0.0319, 0.0037),
        ("III", "A", 50, 8.127, 20.98, 0.0398, 0.0041),
        ("III", "B", 100, 8.521, 24.01, 0.0330, 0.0039),
        ("III", "C", 200, 10.894, 28.94, 0.0319, 0.0037),
    ]
    df = pd.DataFrame(baris, columns=kolom)
    q1, q2 = np.percentile(df["Prevalensi_persen"], [100 / 3, 200 / 3])
    df["Label"] = np.where(df["Prevalensi_persen"] <= q1, "Rendah",
                           np.where(df["Prevalensi_persen"] <= q2, "Sedang", "Tinggi"))
    return df, float(q1), float(q2)


# ------------------------------------------------------------
# Konfigurasi aturan (dapat diubah dari sidebar)
# ------------------------------------------------------------
DEFAULT_CONFIG = {
    "bobot_w": 0.5,
    "catatan": "cf_pakar adalah DRAF CONTOH; ganti dengan nilai dari pakar/penyuluh perikanan",
    "aturan": [
        {"id": "R1", "jika": [["pemutihan", ">=", 3]], "maka": "Tinggi", "cf_pakar": 0.8},
        {"id": "R2", "jika": [["lunak_patah", ">=", 2]], "maka": "Tinggi", "cf_pakar": 0.7},
        {"id": "R3", "jika": [["musim", "==", "hujan"], ["air_keruh", "==", True]], "maka": "lingkungan_rawan", "cf_pakar": 0.6},
        {"id": "R4", "jika": [["lingkungan_rawan", "==", True], ["pemutihan", ">=", 1]], "maka": "Sedang", "cf_pakar": 0.65},
        {"id": "R5", "jika": [["kedalaman_cm", ">=", 200]], "maka": "Tinggi", "cf_pakar": 0.6},
        {"id": "R6", "jika": [["pemutihan", "==", 0], ["lunak_patah", "==", 0]], "maka": "Rendah", "cf_pakar": 0.7},
    ],
}


def config_awal():
    p = BASE / "config" / "config.json"
    if p.exists():
        try:
            cfg = json.loads(p.read_text(encoding="utf-8"))
            if "aturan" in cfg and "bobot_w" in cfg:
                return cfg
        except Exception:
            pass
    return copy.deepcopy(DEFAULT_CONFIG)


if "config" not in st.session_state:
    st.session_state.config = config_awal()

# ------------------------------------------------------------
# Mesin forward chaining + Certainty Factor
# ------------------------------------------------------------
OPS = {">=": operator.ge, "<=": operator.le, ">": operator.gt,
       "<": operator.lt, "==": operator.eq, "!=": operator.ne}


def gabung_cf(a, b):
    return a + b * (1 - a)


def forward_chaining(fakta, config, cf_user=None):
    cf_user = cf_user or {}
    memori = {k: (v, float(cf_user.get(k, 1.0))) for k, v in fakta.items() if v is not None}
    skor = {c: 0.0 for c in CLASSES}
    terpicu, jejak = set(), []
    berubah = True
    while berubah:
        berubah = False
        for r in config["aturan"]:
            if r["id"] in terpicu:
                continue
            cfs, ok = [], True
            for nama, op, nilai in r["jika"]:
                if nama not in memori:
                    ok = False
                    break
                v, cf = memori[nama]
                try:
                    cocok = OPS[op](v, nilai)
                except TypeError:
                    cocok = False
                if not cocok:
                    ok = False
                    break
                cfs.append(cf)
            if not ok:
                continue
            terpicu.add(r["id"])
            berubah = True
            cf_r = r["cf_pakar"] * min(cfs)
            if r["maka"] in CLASSES:
                skor[r["maka"]] = gabung_cf(skor[r["maka"]], cf_r)
            else:
                cf_lama = memori.get(r["maka"], (True, 0.0))[1]
                memori[r["maka"]] = (True, gabung_cf(cf_lama, cf_r))
            jejak.append({"Aturan": r["id"], "Kesimpulan": r["maka"], "CF": round(cf_r, 3)})
    return np.array([skor[c] for c in CLASSES]), jejak


def fusi(s_cf, p_gp, w):
    """S = w*S_CF + (1-w)*P_GP; jika tidak ada aturan terpicu, andalkan model saja."""
    s_cf, p_gp = np.atleast_2d(s_cf), np.atleast_2d(p_gp)
    ada = s_cf.max(1, keepdims=True) > 0
    return np.where(ada, w * s_cf + (1 - w) * p_gp, p_gp)


def buat_model(nama):
    clf = GaussianProcessClassifier(kernel=1.0 * RBF(1.0), random_state=0) if nama == "GP" else NearestCentroid()
    return make_pipeline(StandardScaler(), clf)


def proba_ke_kelas(model, Xn):
    P = np.zeros((len(Xn), len(CLASSES)))
    pr = model.predict_proba(Xn)
    for j, c in enumerate(model.classes_):
        P[:, CLASSES.index(c)] = pr[:, j]
    return P


def metrik(y_true, y_pred):
    return {
        "Akurasi": accuracy_score(y_true, y_pred),
        "Presisi": precision_score(y_true, y_pred, labels=CLASSES, average="macro", zero_division=0),
        "Recall": recall_score(y_true, y_pred, labels=CLASSES, average="macro", zero_division=0),
        "F1 makro": f1_score(y_true, y_pred, labels=CLASSES, average="macro", zero_division=0),
    }


# ------------------------------------------------------------
# Evaluasi leave-one-group-out (di-cache; berubah bila konfigurasi berubah)
# ------------------------------------------------------------
@st.cache_data(show_spinner="Menghitung evaluasi model...")
def evaluasi(config_str):
    config = json.loads(config_str)
    df, _, _ = muat_data()
    X = df[FITUR].astype(float).values
    y = df["Label"].values
    groups = df["Kelompok"].values
    cv = LeaveOneGroupOut()

    S_cf = np.array([forward_chaining({"kedalaman_cm": r}, config)[0] for r in df["Kedalaman_cm"]])
    P_gp = np.zeros((len(y), 3))
    pred_nc = np.empty(len(y), dtype=object)
    for tr, te in cv.split(X, y, groups):
        gp = buat_model("GP").fit(X[tr], y[tr])
        P_gp[te] = proba_ke_kelas(gp, X[te])
        pred_nc[te] = buat_model("NC").fit(X[tr], y[tr]).predict(X[te])
    pred_gp = np.array(CLASSES)[P_gp.argmax(1)]

    w_grid = np.round(np.linspace(0, 1, 11), 2)

    def pilih_w(idx_tr):
        Pin = np.zeros((len(idx_tr), 3))
        for itr, ite in LeaveOneGroupOut().split(idx_tr, groups=groups[idx_tr]):
            m = buat_model("GP").fit(X[idx_tr][itr], y[idx_tr][itr])
            Pin[ite] = proba_ke_kelas(m, X[idx_tr][ite])
        terbaik = None
        for w in w_grid:
            S = fusi(S_cf[idx_tr], Pin, w)
            acc = (np.array(CLASSES)[S.argmax(1)] == y[idx_tr]).mean()
            kunci = (acc, -abs(w - 0.5))
            if terbaik is None or kunci > terbaik[0]:
                terbaik = (kunci, w)
        return terbaik[1]

    pred_hib = np.empty(len(y), dtype=object)
    w_terpilih = []
    for tr, te in cv.split(X, y, groups):
        w = pilih_w(tr)
        w_terpilih.append(float(w))
        gp = buat_model("GP").fit(X[tr], y[tr])
        S = fusi(S_cf[te], proba_ke_kelas(gp, X[te]), w)
        pred_hib[te] = np.array(CLASSES)[S.argmax(1)]

    ada_aturan = S_cf.max(1) > 0
    pred_aturan = np.where(ada_aturan, np.array(CLASSES)[S_cf.argmax(1)], "Tidak terklasifikasi")

    tabel = pd.DataFrame({
        "Gaussian Process": metrik(y, pred_gp),
        "Nearest Centroid": metrik(y, pred_nc),
        "Aturan CF saja": metrik(y, pred_aturan),
        "Hibrida (GP + CF)": metrik(y, pred_hib),
    }).T
    tabel["Cakupan"] = [1.0, 1.0, float(ada_aturan.mean()), 1.0]
    return {
        "tabel": tabel.round(3),
        "cm_gp": confusion_matrix(y, pred_gp, labels=CLASSES),
        "cm_nc": confusion_matrix(y, pred_nc, labels=CLASSES),
        "w_terpilih": w_terpilih,
        "prediksi": pd.DataFrame({
            "Kelompok": df["Kelompok"], "Kedalaman (cm)": df["Kedalaman_cm"], "Aktual": y,
            "GP": pred_gp, "NC": pred_nc, "Aturan": pred_aturan, "Hibrida": pred_hib,
        }),
        "cakupan": float(ada_aturan.mean()),
    }


@st.cache_resource
def model_penuh():
    df, _, _ = muat_data()
    X = df[FITUR].astype(float).values
    y = df["Label"].values
    return buat_model("GP").fit(X, y), buat_model("NC").fit(X, y), dict(zip(FITUR, X.mean(0)))


def prediksi(masukan, fakta, config):
    gp, nc, rata = model_penuh()
    kosong = [k for k in FITUR if masukan.get(k) is None]
    x = np.array([[masukan[k] if masukan.get(k) is not None else rata[k] for k in FITUR]], dtype=float)
    p_gp = proba_ke_kelas(gp, x)[0]
    kelas_nc = str(nc.predict(x)[0])
    s_cf, jejak = forward_chaining(fakta, config)
    S = fusi(s_cf, p_gp, float(config["bobot_w"]))[0]
    kelas_gp = CLASSES[int(p_gp.argmax())]
    kelas_aturan = CLASSES[int(s_cf.argmax())] if s_cf.max() > 0 else None
    return {
        "kelas": CLASSES[int(S.argmax())], "S": S, "p_gp": p_gp, "s_cf": s_cf, "kelas_nc": kelas_nc,
        "jejak": jejak, "kosong": kosong,
        "verifikasi": kelas_aturan is not None and kelas_aturan != kelas_gp,
    }


# ------------------------------------------------------------
# Sidebar: pengaturan aturan dan bobot
# ------------------------------------------------------------
cfg = st.session_state.config
with st.sidebar:
    st.markdown("### ⚙️ Pengaturan sistem")
    st.caption("Ubah bobot dan nilai CF, lalu lihat dampaknya di semua tab.")
    cfg["bobot_w"] = st.slider("Bobot aturan (w)", 0.0, 1.0, float(cfg["bobot_w"]), 0.05, key="w_slider",
                               help="S = w·S_CF + (1 − w)·P_GP")
    with st.expander("Nilai CF pakar (draf)", expanded=False):
        for r in cfg["aturan"]:
            r["cf_pakar"] = st.slider(f'{r["id"]} → {r["maka"]}', 0.0, 1.0, float(r["cf_pakar"]), 0.05, key=f'cf_{r["id"]}')
    c1, c2 = st.columns(2)
    if c1.button("Reset", width="stretch"):
        for k in ["w_slider"] + [f'cf_{r["id"]}' for r in DEFAULT_CONFIG["aturan"]]:
            st.session_state.pop(k, None)
        st.session_state.config = copy.deepcopy(DEFAULT_CONFIG)
        st.rerun()
    c2.download_button("Unduh", json.dumps(cfg, indent=2, ensure_ascii=False), "config.json",
                       "application/json", width="stretch")
    st.divider()
    st.caption("Prototipe akademik · UAS Kecerdasan Buatan · UHO")
    st.markdown(f"[Repositori GitHub]({REPO})")

CONFIG_STR = json.dumps(cfg, sort_keys=True)
df, q1, q2 = muat_data()
EV = evaluasi(CONFIG_STR)

# ------------------------------------------------------------
# Header
# ------------------------------------------------------------
st.markdown(
    """
<div class="hero">
  <h1>🌊 Klasifikasi Risiko Ice-Ice Rumput Laut Sulawesi Tenggara</h1>
  <p>Gaussian Process · Nearest Centroid · Forward Chaining Certainty Factor</p>
</div>
""",
    unsafe_allow_html=True,
)

tab_ring, tab_data, tab_model, tab_aturan, tab_pred, tab_sumber = st.tabs(
    ["🏠 Ringkasan", "📊 Data", "🤖 Model & Evaluasi", "📜 Aturan CF", "🔮 Prediksi", "📚 Sumber & Etika"]
)

# ============================ RINGKASAN ============================
with tab_ring:
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(kartu(len(df), "baris data (rata-rata)"), unsafe_allow_html=True)
    k2.markdown(kartu(df["Kedalaman_cm"].nunique(), "kombinasi fitur unik"), unsafe_allow_html=True)
    k3.markdown(kartu(f'{EV["tabel"].loc["Nearest Centroid", "Akurasi"]:.3f}', "akurasi Nearest Centroid"), unsafe_allow_html=True)
    k4.markdown(kartu(f'{EV["cakupan"] * 100:.0f}%', "cakupan aturan CF"), unsafe_allow_html=True)
    st.write("")
    kiri, kanan = st.columns([3, 2])
    with kiri:
        st.subheader("Perbandingan kinerja model")
        long = EV["tabel"][["Akurasi", "F1 makro"]].reset_index().melt(id_vars="index", var_name="Metrik", value_name="Skor")
        fig = px.bar(long, x="index", y="Skor", color="Metrik", barmode="group", text="Skor",
                     color_discrete_sequence=["#0b3c5d", "#1d7874"], labels={"index": ""})
        fig.update_traces(texttemplate="%{text:.3f}", textposition="outside")
        fig.update_layout(yaxis_range=[0, 1.1], height=360, margin=dict(t=20, b=10), legend_title_text="")
        st.plotly_chart(fig, width="stretch")
    with kanan:
        st.subheader("Cara kerja singkat")
        st.markdown(
            "1. **Data** prevalensi ice-ice → label risiko Rendah/Sedang/Tinggi.\n"
            "2. **Gaussian Process** dan **Nearest Centroid** mengklasifikasikan dari kondisi perairan.\n"
            "3. **Forward chaining + CF** menalar dari gejala dan kondisi dengan aturan pakar.\n"
            "4. **Fusi berbobot** menggabungkan skor aturan dan model.\n"
            "5. **Keluaran**: kelas risiko, aturan yang terpicu, dan tanda verifikasi pakar."
        )
    st.markdown(
        '<div class="catatan"><b>Baca dengan hati-hati.</b> Hanya 9 baris rata-rata dari satu lokasi (Doda Bahari, Buton Tengah), '
        "dengan fitur yang hanya punya 3 kombinasi nilai unik. Label risiko adalah asumsi kuantil, nilai CF adalah draf yang belum "
        "divalidasi pakar, dan selisih antar model tidak bermakna secara statistik. Hasil tidak mewakili seluruh Sulawesi Tenggara.</div>",
        unsafe_allow_html=True,
    )

# ============================== DATA ===============================
with tab_data:
    st.subheader("Data prevalensi ice-ice (Safia, 2021)")
    f1c, f2c = st.columns(2)
    kel = f1c.multiselect("Kelompok lokasi", ["I", "II", "III"], default=["I", "II", "III"])
    lab = f2c.multiselect("Label risiko", CLASSES, default=CLASSES)
    dv = df[df["Kelompok"].isin(kel) & df["Label"].isin(lab)]
    st.dataframe(
        dv.rename(columns={"Kedalaman_cm": "Kedalaman (cm)", "Prevalensi_persen": "Prevalensi (%)",
                           "Arus_cm_s": "Arus (cm/s)", "Nitrat_ppm": "Nitrat (ppm)", "Fosfat_ppm": "Fosfat (ppm)"}),
        width="stretch", hide_index=True,
    )
    st.download_button("Unduh data (CSV)", dv.to_csv(index=False).encode("utf-8"), "data_prevalensi.csv", "text/csv")

    g1, g2 = st.columns([3, 2])
    with g1:
        st.markdown("**Prevalensi per kedalaman dan kelompok**")
        dvp = dv.copy()
        dvp["Kedalaman"] = dvp["Kedalaman_cm"].map({50: "0,5 m", 100: "1 m", 200: "2 m"})
        fig = px.bar(dvp, x="Kedalaman", y="Prevalensi_persen", color="Kelompok", barmode="group",
                     category_orders={"Kedalaman": ["0,5 m", "1 m", "2 m"]}, text="Prevalensi_persen",
                     color_discrete_sequence=["#0b3c5d", "#1d7874", "#7fb7b4"])
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig.add_hline(y=q1, line_dash="dash", line_color="#2e9e6b", annotation_text=f"batas Rendah/Sedang {q1:.3f}%")
        fig.add_hline(y=q2, line_dash="dash", line_color="#d64545", annotation_text=f"batas Sedang/Tinggi {q2:.3f}%")
        fig.update_layout(height=380, margin=dict(t=20, b=10), yaxis_title="Prevalensi (%)")
        st.plotly_chart(fig, width="stretch")
    with g2:
        st.markdown("**Sebaran label risiko**")
        hitung = dv["Label"].value_counts().reindex(CLASSES).fillna(0).reset_index()
        hitung.columns = ["Label", "Jumlah"]
        fig = px.bar(hitung, x="Label", y="Jumlah", color="Label", color_discrete_map=WARNA, text="Jumlah")
        fig.update_layout(height=380, margin=dict(t=20, b=10), showlegend=False)
        st.plotly_chart(fig, width="stretch")

    st.markdown("**Fitur lingkungan per kedalaman**")
    fitur_pilih = st.selectbox("Pilih fitur", ["Arus_cm_s", "Nitrat_ppm", "Fosfat_ppm"])
    per = df.groupby("Kedalaman_cm", as_index=False)[fitur_pilih].first()
    fig = px.line(per, x="Kedalaman_cm", y=fitur_pilih, markers=True, color_discrete_sequence=["#1d7874"])
    fig.update_layout(height=300, margin=dict(t=10, b=10), xaxis_title="Kedalaman (cm)")
    st.plotly_chart(fig, width="stretch")
    st.caption("Tiga kelompok pada kedalaman yang sama berbagi nilai kualitas air yang sama, sehingga fitur hanya berubah mengikuti kedalaman.")

    with st.expander("📁 Berkas dataset dokumentasi (folder data/)"):
        files = sorted((BASE / "data").glob("*.xlsx")) if (BASE / "data").exists() else []
        if files:
            nama = st.selectbox("Berkas", [f.name for f in files])
            try:
                xls = pd.ExcelFile(BASE / "data" / nama)
                sh = st.selectbox("Sheet", xls.sheet_names)
                st.dataframe(xls.parse(sh, header=0 if sh not in ("Keterangan", "Ringkasan") else None),
                             width="stretch", hide_index=True)
            except Exception as e:
                st.warning(f"Berkas tidak dapat dibaca: {e}")
        else:
            st.info("Folder data/ tidak ditemukan. Jalankan aplikasi dari folder repositori agar berkas Excel terbaca.")

# ========================= MODEL & EVALUASI ========================
with tab_model:
    st.subheader("Hasil validasi leave-one-group-out")
    st.caption("Satu kelompok lokasi ditahan sebagai data uji (3 lipatan). Bobot w dipilih dari data latih saja.")
    st.dataframe(
        EV["tabel"].reset_index().rename(columns={"index": "Model"}),
        width="stretch", hide_index=True,
        column_config={c: st.column_config.NumberColumn(format="%.3f") for c in EV["tabel"].columns},
    )
    st.markdown("**Confusion matrix**")
    m1, m2 = st.columns(2)
    for kol, judul, cm in [(m1, "Gaussian Process", EV["cm_gp"]), (m2, "Nearest Centroid", EV["cm_nc"])]:
        fig = px.imshow(cm, x=CLASSES, y=CLASSES, text_auto=True, color_continuous_scale="Teal",
                        labels=dict(x="Prediksi", y="Aktual", color="Jumlah"))
        fig.update_layout(title=judul, height=360, margin=dict(t=50, b=10), coloraxis_showscale=False)
        kol.plotly_chart(fig, width="stretch")
    st.markdown("**Prediksi per baris**")
    pr = EV["prediksi"].copy()
    for m in ["GP", "NC", "Hibrida"]:
        pr[m] = np.where(pr[m] == pr["Aktual"], pr[m] + " ✓", pr[m] + " ✗")
    st.dataframe(pr, width="stretch", hide_index=True)
    st.info(
        f'Bobot w terpilih per lipatan: **{EV["w_terpilih"]}**. Bila semuanya 0,5, seluruh kandidat w memberi akurasi yang sama '
        "sehingga seri diselesaikan ke 0,5 (pemilihan bobot tidak informatif pada data ini)."
    )
    st.markdown(
        '<div class="catatan">Selisih akurasi antar model hanya satu baris dari sembilan, jadi <b>tidak bermakna secara statistik</b>. '
        "Aturan R5 (kedalaman ≥ 200 cm) berasal dari temuan pada data yang sama, sehingga hasil aturan dan hibrida bersifat ilustratif.</div>",
        unsafe_allow_html=True,
    )

# ============================ ATURAN CF ============================
with tab_aturan:
    st.subheader("Basis aturan forward chaining")
    st.caption("Nilai CF dapat diubah dari sidebar. Semua nilai adalah draf yang belum divalidasi pakar.")
    LABEL = {"pemutihan": "Pemutihan", "lunak_patah": "Lunak/patah", "musim": "Musim", "air_keruh": "Air keruh",
             "kedalaman_cm": "Kedalaman (cm)", "lingkungan_rawan": "Lingkungan rawan"}

    def teks_jika(jika):
        out = []
        for n, op, v in jika:
            vv = "ya" if v is True else v
            out.append(f"{LABEL.get(n, n)} {op} {vv}")
        return " DAN ".join(out)

    tbl = pd.DataFrame([{"Kode": r["id"], "JIKA": teks_jika(r["jika"]),
                         "MAKA": LABEL.get(r["maka"], r["maka"]), "CF pakar": r["cf_pakar"]} for r in cfg["aturan"]])
    st.dataframe(tbl, width="stretch", hide_index=True,
                 column_config={"CF pakar": st.column_config.NumberColumn(format="%.2f")})
    a1, a2 = st.columns(2)
    with a1:
        st.markdown("**Rumus**")
        st.latex(r"CF_r = CF_{pakar} \times \min(CF_1, \ldots, CF_n)")
        st.latex(r"CF_{gab} = CF_1 + CF_2 \times (1 - CF_1)")
        st.latex(r"S = w \cdot S_{CF} + (1 - w) \cdot P_{GP}")
    with a2:
        st.markdown("**Cara kerja**")
        st.markdown(
            "- Aturan dipicu berulang sampai tidak ada aturan baru (*forward chaining*).\n"
            "- **R3** menghasilkan fakta antara *lingkungan rawan* yang dipakai **R4** (rantai inferensi).\n"
            "- Aturan yang premisnya belum diketahui tidak dipicu.\n"
            "- Jika tidak ada aturan terpicu, keputusan memakai model saja."
        )
    with st.expander("Lihat konfigurasi (JSON)"):
        st.code(json.dumps(cfg, indent=2, ensure_ascii=False), language="json")

# ============================= PREDIKSI ============================
CONTOH = {
    "Manual": dict(ked=100, arus=24.0, nit=0.033, fos=0.004, pem="tidak diketahui", lun="tidak diketahui", mus="tidak diketahui", kru="tidak diketahui"),
    "Contoh 1: gejala berat, hujan, air keruh, 2 m": dict(ked=200, arus=28.9, nit=0.032, fos=0.0037, pem=3, lun=2, mus="hujan", kru="Ya"),
    "Contoh 2: tanpa gejala, kemarau, 0,5 m": dict(ked=50, arus=21.0, nit=0.040, fos=0.004, pem=0, lun=0, mus="kemarau", kru="Tidak"),
}
with tab_pred:
    st.subheader("Prediksi risiko untuk masukan baru")
    pilih = st.selectbox("Muat contoh masukan", list(CONTOH), key="contoh")
    c = CONTOH[pilih]
    s = pilih[:9]
    TT = "tidak diketahui"
    i1, i2 = st.columns(2)
    with i1:
        ked = st.slider("Kedalaman tanam (cm)", 0, 300, int(c["ked"]), 10, key=f"ked_{s}")
        arus = st.slider("Kecepatan arus (cm/s)", 5.0, 40.0, float(c["arus"]), 0.5, key=f"arus_{s}")
        nit = st.slider("Nitrat (ppm)", 0.010, 0.250, float(c["nit"]), 0.001, format="%.3f", key=f"nit_{s}")
        fos = st.slider("Fosfat (ppm)", 0.0, 0.100, float(c["fos"]), 0.0005, format="%.4f", key=f"fos_{s}")
    with i2:
        opsi_g = [TT, 0, 1, 2, 3]
        pem = st.selectbox("Pemutihan thallus (0-3)", opsi_g, index=opsi_g.index(c["pem"]), key=f"pem_{s}")
        lun = st.selectbox("Thallus lunak/patah (0-3)", opsi_g, index=opsi_g.index(c["lun"]), key=f"lun_{s}")
        opsi_m = [TT, "hujan", "kemarau"]
        mus = st.selectbox("Musim", opsi_m, index=opsi_m.index(c["mus"]), key=f"mus_{s}")
        opsi_k = [TT, "Ya", "Tidak"]
        kru = st.selectbox("Air keruh", opsi_k, index=opsi_k.index(c["kru"]), key=f"kru_{s}")

    masukan = {"Kedalaman_cm": ked, "Arus_cm_s": arus, "Nitrat_ppm": nit, "Fosfat_ppm": fos}
    fakta = {"kedalaman_cm": ked}
    if pem != TT: fakta["pemutihan"] = pem
    if lun != TT: fakta["lunak_patah"] = lun
    if mus != TT: fakta["musim"] = mus
    if kru != TT: fakta["air_keruh"] = (kru == "Ya")
    h = prediksi(masukan, fakta, cfg)

    st.divider()
    o1, o2 = st.columns([1, 2])
    with o1:
        st.markdown("**Risiko akhir**")
        st.markdown(badge(h["kelas"]), unsafe_allow_html=True)
        st.write("")
        st.caption(f'Kelas Nearest Centroid: **{h["kelas_nc"]}** · bobot w = {cfg["bobot_w"]:.2f}')
        if h["verifikasi"]:
            st.warning("**Perlu verifikasi pakar:** kelas dari aturan berbeda dari kelas model.")
        if h["kosong"]:
            st.info("Fitur model berikut tidak diisi dan diganti rata-rata data latih: " + ", ".join(h["kosong"]))
    with o2:
        fig = go.Figure()
        fig.add_bar(name="Probabilitas GP", x=CLASSES, y=h["p_gp"], marker_color="#7fb7b4")
        fig.add_bar(name="Skor CF aturan", x=CLASSES, y=h["s_cf"], marker_color="#e0a526")
        fig.add_bar(name="Skor akhir", x=CLASSES, y=h["S"], marker_color="#0b3c5d")
        fig.update_layout(barmode="group", height=330, margin=dict(t=20, b=10), yaxis_range=[0, 1.05],
                          legend=dict(orientation="h", y=1.12))
        st.plotly_chart(fig, width="stretch")
    st.markdown("**Aturan yang terpicu**")
    if h["jejak"]:
        st.dataframe(pd.DataFrame(h["jejak"]), width="stretch", hide_index=True)
    else:
        st.caption("Tidak ada aturan yang terpicu; keputusan memakai Gaussian Process saja.")

# =========================== SUMBER & ETIKA ========================
with tab_sumber:
    st.subheader("Sumber data")
    st.dataframe(pd.DataFrame([
        ["Prevalensi, arus, nitrat, fosfat (Doda Bahari)", "Safia (2021), Aquamarine, 8(1), 20-26", "https://doi.org/10.55340/aqmj.v8i1.414"],
        ["Kualitas air Tapi-Tapi", "Muliyadi (2023), Jurnal Perikanan, 13(3), 682-689", "https://doi.org/10.29303/jp.v13i3.605"],
        ["Kualitas air Sampolawa", "Afandi dkk. (2026), Akuatikisle, 10(1), 43-50", "https://doi.org/10.29239/j.akuatikisle.10.1.43-50"],
        ["Pembanding Sibutu (Filipina)", "Tahiluddin & Terzi (2024), Plants, 13(15), 2157", "https://doi.org/10.3390/plants13152157"],
        ["Pembanding Sulamu (NTT)", "Tisera dkk. (2024), Saintek Perikanan, 20(1), 30-34", "-"],
    ], columns=["Data", "Sumber", "Tautan"]), width="stretch", hide_index=True)
    e1, e2 = st.columns(2)
    with e1:
        st.subheader("Keterbatasan")
        st.markdown(
            "- Hanya 9 baris rata-rata dari satu lokasi; tidak mewakili seluruh Sulawesi Tenggara.\n"
            "- Fitur hanya 3 kombinasi nilai unik, jadi model pada dasarnya membaca kedalaman.\n"
            "- Tidak ada data gejala visual; aturan CF belum teruji pada data lapangan.\n"
            "- Label dari asumsi kuantil, bukan standar baku.\n"
            "- Nilai CF dan aturan adalah draf; R5 berasal dari data yang sama."
        )
    with e2:
        st.subheader("Etika dan SDGs")
        st.markdown(
            "- Data berasal dari artikel terpublikasi dan disitasi; tidak ada data pribadi.\n"
            "- Data survei (bila ada) memerlukan persetujuan dan anonimisasi sesuai UU No. 27 Tahun 2022.\n"
            "- Sistem transparan: aturan terpicu ditampilkan dan kasus berbeda ditandai verifikasi pakar.\n"
            "- **Keputusan akhir tetap pada pembudidaya atau penyuluh perikanan.**\n"
            "- Terkait SDG 14 (Ekosistem Lautan) dan SDG 8 (Pekerjaan Layak dan Pertumbuhan Ekonomi)."
        )
    st.caption(f"Kode dan data: {REPO}")
