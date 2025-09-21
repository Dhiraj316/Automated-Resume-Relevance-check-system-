# FILE: analyzer.py

import os
import json
import fitz  # PyMuPDF
# spaCy is no longer needed!
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
try:
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    print("Analyzer Module: Gemini API configured successfully.")
except Exception as e:
    print(f"Error in analyzer.py: Could not configure Gemini API: {e}")


def extract_text_from_pdf_bytes(pdf_bytes):
    """Opens a PDF from bytes and returns all its text."""
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        full_text = ""
        for page in doc:
            full_text += page.get_text()
        doc.close()
        # We can pass the full text with original casing
        return full_text
    except Exception as e:
        print(f"Error reading PDF from bytes: {e}")
        return ""

def analyze_with_gemini(resume_text, jd_text):
    """Sends the resume and JD to Gemini for analysis."""
    if not resume_text or not jd_text:
        return None

    model = genai.GenerativeModel('gemini-1.5-flash-latest')

    # --- THIS IS THE KEY CHANGE ---
    # We've added "candidate_name" to the JSON structure we ask for.
    prompt = f"""
    You are an expert HR tech analyst specializing in resume-to-job-description matching.
    Analyze the following resume against the job description and return a structured analysis in JSON format.

    Job Description:
    ---
    {jd_text}
    ---

    Resume:
    ---
    {resume_text}
    ---

    Provide a JSON object with these keys:
    - "candidate_name": The full name of the candidate found in the resume.
    - "relevance_score": An integer (0-100).
    - "verdict": A string ("High Fit", "Medium Fit", or "Low Fit").
    - "strengths": A list of strings.
    - "gaps": A list of strings.
    - "summary": A concise one-paragraph summary.
    """
    
    try:
        response = model.generate_content(prompt)
        cleaned_response = response.text.strip().replace("```json", "").replace("```", "")
        analysis_result = json.loads(cleaned_response)
        return analysis_result
    except Exception as e:
        print(f"An error occurred during Gemini API call in analyzer.py: {e}")
        return None