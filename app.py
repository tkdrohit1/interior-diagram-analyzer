import streamlit as st
from PIL import Image
import base64
import io
import json
from openai import OpenAI
from pdf2image import convert_from_bytes

st.set_page_config(page_title="Interior Diagram Analyzer", layout="wide")

st.title("🏠 Interior Diagram Analyzer")

# 🔑 Sidebar for API Key
st.sidebar.header("🔑 Configuration")
api_key = st.sidebar.text_input("Enter OpenAI API Key", type="password")

if not api_key:
    st.warning("Please enter your OpenAI API key in the sidebar to continue.")
    st.stop()

client = OpenAI(api_key=api_key)

uploaded_file = st.file_uploader("Upload Image or PDF", type=["png", "jpg", "jpeg", "pdf"])


def convert_pdf_to_image(pdf_bytes):
    images = convert_from_bytes(pdf_bytes)
    return images[0]


def image_to_base64(img):
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode()


def analyze_image(image):
    base64_image = image_to_base64(image)

    prompt = """
    Analyze this interior design or floor plan.

    Extract:
    - Rooms (name + size)
    - Furniture (name + approximate size)
    - Doors and windows
    - Labels or annotations

    Return ONLY valid JSON:
    [
      {
        "name": "",
        "type": "",
        "width": "",
        "height": "",
        "room": "",
        "notes": ""
      }
    ]
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": f"data:image/png;base64,{base64_image}"
                    },
                ],
            }
        ],
        max_tokens=1200,
    )

    return response.choices[0].message.content


if uploaded_file:
    if uploaded_file.type == "application/pdf":
        image = convert_pdf_to_image(uploaded_file.read())
    else:
        image = Image.open(uploaded_file)

    col1, col2 = st.columns(2)

    with col1:
        st.image(image, use_container_width=True)

    with col2:
        st.subheader("📊 Extracted Data")

        with st.spinner("Analyzing..."):
            result = analyze_image(image)

        try:
            data = json.loads(result)
            st.dataframe(data)
        except Exception:
            st.code(result)
