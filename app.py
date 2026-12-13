
import streamlit as st

st.set_page_config(
    page_title="Klasifikasi Risiko Ice-Ice",
    page_icon="🌿",
    layout="wide"
)

st.title("🌿 Sistem Klasifikasi Risiko Ice-Ice")
st.subheader("Rumput Laut Sulawesi Tenggara")

st.write("""
Website ini merupakan bagian dari penelitian
klasifikasi risiko penyakit Ice-Ice pada rumput laut
menggunakan metode:
""")

st.markdown("""
- Gaussian Process
- Nearest Centroid
- Forward Chaining
- Certainty Factor
""")

st.info(
    "Halaman awal website penelitian. "
    "Fitur prediksi akan diintegrasikan dengan model "
    "dari Google Colab."
)

st.divider()

st.subheader("Informasi Penelitian")

col1, col2 = st.columns(2)

with col1:
    st.write("**Dataset**")
    st.write("Data penelitian penyakit Ice-Ice.")

with col2:
    st.write("**Evaluasi Model**")
    st.write("Hasil pengujian model klasifikasi.")
