import streamlit as st
import requests
from PIL import Image, ImageFile

# FIX: allow truncated images
ImageFile.LOAD_TRUNCATED_IMAGES = True

st.set_page_config(
    page_title="AI Reality Checker",
    layout="centered",
)

st.title("🕵️‍♂️ AI Reality Checker (Gemini 2.5 Flash)")
st.write("Upload an image to check if it's **Real or AI-Generated**.")

uploaded_file = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png", "webp"])

if uploaded_file:
    try:
        img = Image.open(uploaded_file)
        img.load()  # FIX: force load
        st.image(img, caption="Uploaded Image", use_column_width=True)
    except Exception as e:
        st.error("⚠️ Error loading image. Image may be corrupted.")
        st.error(str(e))
        st.stop()

    st.markdown("---")

    if st.button("Analyze Image 🔍"):
        with st.spinner("Analyzing with Gemini 2.5 Flash..."):
            files = {"file": (uploaded_file.name, uploaded_file.getvalue())}

            try:
                response = requests.post("https://ai-reality-checker-758735213732.asia-south1.run.app/docs", files=files)

                if response.status_code == 200:
                    data = response.json()
                    st.success("Analysis Complete!")
                    st.json(data)

                    if data.get("is_likely_fake") is True:
                        st.error("⚠️ The image is likely **AI generated / Fake**")
                    elif data.get("is_likely_fake") is False:
                        st.success("✅ The image appears **Real**")
                else:
                    st.error("❌ Backend returned error. Check FastAPI server.")

            except Exception as e:
                st.error(f"❌ Request failed: {str(e)}")
