from groq import Groq
from dotenv import load_dotenv
import os

from pypdf import PdfReader

# Load environment variables
load_dotenv()

# Get Groq API Key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Initialize Groq Client
client = Groq(
    api_key=GROQ_API_KEY
)


def extract_text_from_pdf(pdf_file):
    """
    Extract all text from the uploaded PDF.
    """

    reader = PdfReader(pdf_file)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


def analyze_medical_report(pdf_file):
    """
    Analyze the uploaded medical report using Groq AI.
    """

    if pdf_file is None:
        return "⚠️ Please upload a medical report."

    report_text = extract_text_from_pdf(pdf_file.name)

    if not report_text.strip():
        return "❌ Unable to extract text from the PDF."

    prompt = f"""
You are an experienced medical assistant.

Analyze the following medical report.

Explain it in simple English.

Include:

1. Summary of the report
2. Important observations
3. Abnormal values (if any)
4. General health advice

Do NOT diagnose diseases.
Always advise consulting a qualified doctor.

Medical Report:

{report_text}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content