import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")


def get_health_remark(glucose, haemoglobin, cholesterol):

    prompt = f"""
You are a healthcare assistant.

Glucose: {glucose}
Haemoglobin: {haemoglobin}
Cholesterol: {cholesterol}

Give a short health risk remark.

Maximum 2 sentences.
Do not provide a diagnosis.
Keep it professional.
"""

    response = model.generate_content(prompt)

    return response.text.strip()