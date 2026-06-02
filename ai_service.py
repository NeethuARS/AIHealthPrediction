import os
import streamlit as st
from google import genai

def get_api_key():
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=get_api_key())

def get_health_remark(glucose, haemoglobin, cholesterol):
    prompt = f"""
You are generating a very short health remark for a student project.

Blood test values:
- Glucose: {glucose}
- Haemoglobin: {haemoglobin}
- Cholesterol: {cholesterol}

Write 1 to 2 short sentences only.
Do not provide a diagnosis.
Do not mention that you are an AI.
Keep it safe, simple, and professional.
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return (response.text or "").strip() or "No remark returned from Gemini."