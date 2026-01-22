import io

import pandas as pd
import plotly.express as px
import streamlit as st

# ===============================
# PAGE CONFIG
# ===============================
st.set_page_config(
    page_title="SPK Metode SMART",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Sistem Pendukung Keputusan Metode SMART")
st.caption("Pemilihan Laptop Terbaik untuk Mahasiswa")
st.divider()

# ===============================
# INFO METODE
# ===============================
with st.expander("ℹ️ Tentang Metode SMART (Klik untuk lihat)"):
    st.markdown(
        """
**SMART (Simple Multi Attribute Rating Technique)** adalah metode pengambilan keputusan multikriteria dengan langkah:
1. Menentukan kriteria & bobot  
2. Normalisasi bobot  
3. Normalisasi nilai alternatif  
4. Menghitung nilai preferensi  
5. Menentukan ranking alternatif terbaik
"""
    )

# ===============================
# DEFAULTS
# ===============================
CRITERIA_ORDER = ["Harga", "RAM", "Storage", "Prosesor", "Baterai"]
CRITERIA_TYPE = {
    "Harga": "cost",
    "RAM": "benefit",
    "Storage": "benefit",
    "Prosesor": "benefit",
    "Baterai": "benefit",
}

DEFAULT_WEIGHTS = {
    "Harga": 30,
    "RAM": 25,
    "Storage": 20,
    "Prosesor": 15,
    "Baterai": 10,
}

SCENARIOS = {
    "Custom (Manual)": None,
    "Mahasiswa Hemat": {"Harga": 40, "RAM": 20, "Storage": 15, "Prosesor": 15, "Baterai": 10},
    "Performa Tinggi": {"Harga": 15, "RAM": 30, "Storage": 25, "Prosesor": 20, "Baterai": 10},
}

# ===============================
# SESSION STATE
# ===============================
if "weights_state" not in st.session_state:
    st.session_state.weights_state = DEFAULT_WEIGHTS.copy()

# ===============================
# DATA ALTERNATIF
# ===============================
st.subheader("📌 Data Alternatif")

data = {
    "Laptop": ["A1", "A2", "A3"],
    "Harga": [8, 10, 7],
    "RAM": [8, 16, 8],
    "Storage": [256, 512, 512],
    "Prosesor": [7, 9, 6],
    "Baterai": [6, 8, 7],
}
df = pd.DataFrame(data)

# Streamlit warning terbaru menyarankan pakai width, bukan use_container_width
st.dataframe(df, width="stretch")

# ===============================
# WHAT-IF ANALYSIS
# ===============================
st.subheader("🔄 What-If Analysis (Simulasi Prioritas)")

scenario = st.selectbox("Pilih Skenario Keputusan", list(SCENARIOS.keys()))

# Terapkan preset skenario (kalau bukan custom)
preset = SCENARIOS.get(scenario)
if preset is not None:
    st.session_state.weights_state = preset.copy()

# ===============================
# RESET
# ===============================
if st.button("🔄 Reset Bobot ke Default"):
    st.session_state.weights_state = DEFAULT_WEIGHTS.copy()
    st.success("Bobot berhasil di-reset ke default")

# ===============================
# INPUT BOBOT
# ===============================
st.subheader("⚖️ Bobot Kriteria")

c1, c2, c3 = st.columns(3)
with c1:
    w_harga = st.slider("Harga", 0, 100, int(st.session_state.weights_state["Harga"]))
    w_ram = st.slider("RAM", 0, 100, int(st.session_state.weights_state["RAM"]))
with c2:
    w_storage = st.slider("Storage", 0, 100, int(st.session_state.weights_state["Storage"]))
    w_prosesor = st.slider("Prosesor", 0, 100, int(st.session_state.weights_state["Prosesor"]))
with c3:
    w_baterai = st.slider("Baterai", 0, 100, int(st.session_state.weights_state["Baterai"]))

raw_weights = {
    "Harga": w_harga,
    "RAM": w_ram,
    "Storage": w_storage,
    "Prosesor": w_prosesor,
    "Baterai": w_baterai,
}
total = sum(raw_weights.values())
st.info(f"Total Bobot: {total}")

if total <= 0:
    st.error("Total bobot harus > 0. Naikkan minimal satu slider.")
    st.stop()

weights = {k: v / total for k, v in raw_weights.items()}

# ===============================
# RINGKASAN
# ===============================
st.subheader("📊 Ringkasan Keputusan")

a, b, c, d = st.columns(4)
a.metric("Skenario", scenario)
b.metric("Alternatif", len(df))
c.metric("Kriteria", len(weights))
d.metric("Kriteria Dominan", max(weights, key=weights.get))

# ===============================
# GRAFIK BOBOT
# ===============================
df_bobot = pd.DataFrame({"Kriteria": list(weights.keys()), "Bobot": list(weights.values())})

fig_bobot = px.bar(
    df_bobot,
    x="Kriteria",
    y="Bobot",
    text="Bobot",
    title="Perbandingan Bobot Kriteria",
)
fig_bobot.update_traces(texttemplate="%{text:.2f}", textposition="outside")
fig_bobot.update_layout(dragmode="zoom")
st.plotly_chart(fig_bobot, width="stretch")

# ===============================
# NORMALISASI SMART
# ===============================
df_norm = df.copy()

for col in CRITERIA_ORDER:
    if CRITERIA_TYPE[col] == "benefit":
        denom = df[col].max()
        df_norm[col] = df[col] / denom if denom else 0
    else:  # cost
        df_norm[col] = df[col].min() / df[col].replace(0, pd.NA)

# Hitung nilai akhir
df_norm["Nilai Akhir"] = 0.0
for col in CRITERIA_ORDER:
    df_norm["Nilai Akhir"] += df_norm[col].astype(float) * float(weights[col])

# ===============================
# RANKING
# ===============================
st.subheader("🏆 Hasil Ranking")

df_rank = (
    df_norm[["Laptop", "Nilai Akhir"]]
    .sort_values(by="Nilai Akhir", ascending=False)
    .reset_index(drop=True)
)
df_rank.index += 1
df_rank.rename_axis("Ranking", inplace=True)

badges = ["🥇", "🥈", "🥉"]
df_rank["Badge"] = [badges[i] if i < len(badges) else "🎖️" for i in range(len(df_rank))]

st.dataframe(df_rank, width="stretch")

# ===============================
# EXPORT EXCEL
# ===============================
st.subheader("📥 Export Hasil")

buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
    # Sheet 1: Ranking
    df_rank.to_excel(writer, index=True, sheet_name="Hasil Ranking")
    # Sheet 2: Normalisasi + nilai akhir (optional tapi berguna)
    df_norm.to_excel(writer, index=False, sheet_name="Normalisasi")

st.download_button(
    label="⬇️ Download Hasil (Excel)",
    data=buffer.getvalue(),  # ✅ pakai getvalue, bukan object BytesIO langsung
    file_name="hasil_smart.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

# ===============================
# GRAFIK RANKING
# ===============================
fig_rank = px.bar(
    df_rank.reset_index(),
    x="Laptop",
    y="Nilai Akhir",
    text="Nilai Akhir",
    title="Ranking Alternatif Metode SMART",
)
fig_rank.update_traces(texttemplate="%{text:.3f}", textposition="outside")
fig_rank.update_layout(dragmode="zoom")
st.plotly_chart(fig_rank, width="stretch")

# ===============================
# PENJELASAN OTOMATIS
# ===============================
best = df_rank.iloc[0]
top_criteria = max(weights, key=weights.get)

st.success(
    f"⭐ **Alternatif Terbaik:** {best['Laptop']} {best['Badge']}  \n"
    f"📊 **Nilai Akhir:** {best['Nilai Akhir']:.3f}  \n"
    f"🎯 **Kriteria Paling Berpengaruh:** {top_criteria}"
)

st.divider()
st.caption("📘 SPK Metode SMART | Streamlit & Python")
