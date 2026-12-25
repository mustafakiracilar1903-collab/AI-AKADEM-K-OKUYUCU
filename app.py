import pypdf
import streamlit as st
from google import genai

MODEL = "gemini-helium"
MAX_CHARS = 400_000

st.set_page_config(page_title="AI Akademik Okuyucu", layout="wide")

st.title("🤖 AI Akademik Okuyucu")
st.write(
    "Akademik makalenizi PDF olarak yükleyin veya bir YouTube videosu paylaşın; "
    "yapay zeka sizin için özetlesin ve analiz etsin."
)

# Kenar çubuğu
st.sidebar.title("Ayarlar ve Kaynak")
api_key = st.sidebar.text_input("Google Gemini API Anahtarı:", type="password").strip()
uploaded_file = st.sidebar.file_uploader("Bir PDF dosyası yükleyin:", type="pdf")
youtube_url = st.sidebar.text_input("Veya bir YouTube bağlantısı ekleyin:").strip()
start = st.sidebar.button("Analiz Et", type="primary")

if not api_key:
    st.warning("Devam etmek için lütfen API anahtarınızı girin.")
    st.stop()

INSTRUCTION = (
    "Aşağıdaki akademik içeriği incele ve Türkçe, detaylı bir özet çıkar. "
    "Amaç, yöntem, bulgular ve sonuç başlıklarını kullan. "
    "İçerikte olmayan bilgi ekleme."
)


def read_pdf(file):
    reader = pypdf.PdfReader(file)
    return "\n".join(page.extract_text() or "" for page in reader.pages).strip()


if start:
    st.session_state.pop("result", None)

    if not uploaded_file and not youtube_url:
        st.warning("Lütfen bir PDF yükleyin veya YouTube bağlantısı girin.")
        st.stop()

    try:
        with st.spinner("Analiz ediliyor..."):
            if uploaded_file:
                text = read_pdf(uploaded_file)
                if not text:
                    st.error("PDF'den metin okunamadı. Dosya taranmış görüntü olabilir.")
                    st.stop()
                if len(text) > MAX_CHARS:
                    st.info("Belge çok uzun, yalnızca ilk bölümü analiz edildi.")
                model_input = (
                    f"{INSTRUCTION}\n\nKaynak: {uploaded_file.name}"
                    f"\n\nİçerik:\n{text[:MAX_CHARS]}"
                )
            else:
                model_input = [
                    {"type": "text", "text": INSTRUCTION},
                    {"type": "video", "uri": youtube_url},
                ]

            client = genai.Client(api_key=api_key)
            interaction = client.interactions.create(model=MODEL, input=model_input)
            st.session_state["result"] = interaction.output_text
    except Exception as e:
        st.error(f"Hata oluştu: {e}")

if st.session_state.get("result"):
    st.subheader("📊 Analiz Sonuçları")
    st.markdown(st.session_state["result"])
