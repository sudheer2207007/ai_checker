import os
import json
from fastapi import FastAPI, UploadFile, File
from dotenv import load_dotenv
import google.generativeai as genai

# Load API Key
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    raise Exception("GOOGLE_API_KEY not found in .env file!")

genai.configure(api_key=API_KEY)

app = FastAPI(
    title="AI Reality Checker",
    description="Detect if an image is AI-generated using Gemini 2.5 Flash",
    version="2.1"
)

PROMPT = """
You are a forensic media analyst.
Analyze the image for signs of AI generation or deepfake manipulation.
Return ONLY pure JSON in this exact format without markdown:

{
 "is_likely_fake": true/false,
 "confidence_score": 0-100,
 "reasoning": "text explanation"
}
"""

def clean_json(text):
    text = text.replace("```json", "")
    text = text.replace("```", "")
    return text.strip()

@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    img_bytes = await file.read()

    mime = "image/jpeg"
    fname = file.filename.lower()

    if fname.endswith(".png"):
        mime = "image/png"
    elif fname.endswith(".webp"):
        mime = "image/webp"

    image_part = {
        "mime_type": mime,
        "data": img_bytes
    }

    model = genai.GenerativeModel("models/gemini-2.5-flash")

    response = model.generate_content([PROMPT, image_part])

    raw = response.text
    cleaned = clean_json(raw)

    try:
        result = json.loads(cleaned)
    except:
        result = {
            "is_likely_fake": None,
            "confidence_score": None,
            "reasoning": raw
        }

    return result
