import os
import streamlit as st
from google import genai
import pypdf
client= genai.Client (api_key=api_key)
response=client.models.generate_content

st.set_page_config(page_title="AI Akademik Okuyucu", layout="wide")

# API Anahtarını doğrudan ortam değişkeninden veya arayüzden al
if (
    "GEMINI_API_KEY" not in st.session_state
    or not st.session_state["GEMINI_API_KEY"]
):
  api_key = st.text_input(
      "Lütfen Google Gemini API Anahtarınızı Girin:", type="password"
  )
  if api_key:
    st.session_state["GEMINI_API_KEY"] = api_key
    os.environ["GEMINI_API_KEY"] = api_key
    st.rerun()
  else:
    st.warning("Devam etmek için lütfen API anahtarınızı girin.")
    st.stop()
else:
  os.environ["GEMINI_API_KEY"] = st.session_state["GEMINI_API_KEY"]

client = genai.Client()
import pypdf

# Sayfa ayarları
st.set_page_config(page_title="AI Akademik Okuyucu", layout="wide")

# API anahtarını arayüzden al
if "GEMINI_API_KEY" not in st.session_state:
    st.session_state["GEMINI_API_KEY"] = st.text_input("Lütfen Google Gemini API Anahtarınızı Girin:", type="password")

if not st.session_state["GEMINI_API_KEY"]:
    st.warning("Devam etmek için lütfen API anahtarınızı girin.")
    st.stop()

# Gemini istemcisi başlatma
client = genai.Client(api_key=st.session_state["GEMINI_API_KEY"])

# Kenar çubuğu - Dosya Yükleme
st.sidebar.title("Belge ve YouTube Yükleme")
uploaded_file = st.sidebar.file_uploader("Bir PDF dosyası yükleyin:", type="pdf")
youtube_url = st.sidebar.text_input("Veya bir YouTube videosu bağlantısı ekleyin:")

# Ana başlık
st.title("🤖 AI Akademik Okuyucu")
st.write("Akademik makalelerinizi PDF olarak yükleyin veya YouTube videosunu paylaşın; yapay zeka sizin için özetlesin ve analiz etsin.")

# İşleme mantığı
if uploaded_file or youtube_url:
    st.subheader("📊 Analiz Sonuçları")

    doc_content = ""
    source_name = ""

    # 1. PDF İşleme
    if uploaded_file:
        reader = pypdf.PdfReader(uploaded_file)
        doc_content = "\n".join([page.extract_text() for page in reader.pages])
        source_name = uploaded_file.name

    # 2. YouTube İşleme
    elif youtube_url:
        source_name = youtube_url
        doc_content = f"YouTube Videosu: {youtube_url}\n(İçerik analizi için harici kütüphane gereklidir.)"

    # 3. Analiz ve Özetleme
    if doc_content:
        prompt = f"""
        Aşağıdaki akademik içeriği incele ve Türkçe olarak detaylı bir özet çıkar:
        Kaynak: {source_name}

        İçerik:
        {doc_content[:12000]}
        """

        with st.spinner("Analiz ediliyor..."):
            try:
                response = client.models.generate_content(
                    model="gemini-1.5-flash",
                    contents=prompt
                )
                st.markdown(response.text)
            except Exception as e:
                st.error(f"Hata oluştu: {e}")