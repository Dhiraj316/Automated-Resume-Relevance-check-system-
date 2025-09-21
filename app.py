# FILE: app.py

import streamlit as st
import pandas as pd
import hashlib
import json
from datetime import datetime
from analyzer import extract_text_from_pdf_bytes, analyze_with_gemini
from database import init_db, insert_evaluation, find_evaluation_by_hash, get_distinct_batches, get_evaluations_by_batch

# --- Page Configuration ---
st.set_page_config(
    page_title="Automated Resume Relevance Check System",
    page_icon="📄",
    layout="wide"
)

# Initialize the database on first run
init_db()

# --- Custom Styling ---
st.markdown("""
    <style>
    /* Main background color */
    .stApp {
        background-color: #ADD8E6; /* LightBlue */
    }
    /* Universal text color set to black for high contrast */
    body, .stApp, p, h1, h2, h3 {
        color: #000000 !important; /* Black */
    }
    /* Target the text inside the selectbox and file uploader to make it white */
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
    [data-testid="stFileUploader"] p, [data-testid="stFileUploader"] button,
    label[data-baseweb="checkbox"] {
        color: #FFFFFF !important; /* White */
    }
    </style>
    """, unsafe_allow_html=True)


# --- Helper function for hashing ---
def get_file_hash(file_bytes):
    """Calculates the SHA256 hash of file bytes."""
    return hashlib.sha256(file_bytes).hexdigest()

# --- Main Dashboard UI ---
st.title("Automated Resume Relevance Check System")
st.write("A dashboard to evaluate resumes in batches, shortlist candidates, and review feedback.")

# --- File Upload and Processing Section ---
st.subheader("Upload a New Batch")
st.write("Upload a job description and one or more resumes, then click 'Process'.")

col1, col2 = st.columns(2)
with col1:
    jd_file = st.file_uploader("1. Upload Job Description (PDF)", type=["pdf"])
with col2:
    resume_files = st.file_uploader("2. Upload Resumes (PDF)", type=["pdf"], accept_multiple_files=True)

if st.button("Process New Batch", type="primary", use_container_width=True):
    if jd_file and resume_files:
        batch_id = f"Batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        st.info(f"Processing under new Batch ID: **{batch_id}**")
        
        jd_bytes = jd_file.getvalue()
        jd_text = extract_text_from_pdf_bytes(jd_bytes)
        jd_hash = get_file_hash(jd_bytes)

        if not jd_text:
            st.error("Could not read the Job Description PDF.")
        else:
            progress_bar = st.progress(0, text="Initializing...")
            for i, resume_file in enumerate(resume_files):
                progress_text = f"Processing {i+1}/{len(resume_files)}: {resume_file.name}"
                progress_bar.progress((i + 1) / len(resume_files), text=progress_text)
                
                resume_bytes = resume_file.getvalue()
                resume_hash = get_file_hash(resume_bytes)
                cached_result = find_evaluation_by_hash(jd_hash, resume_hash)
                
                if not cached_result:
                    resume_text = extract_text_from_pdf_bytes(resume_bytes)
                    if resume_text:
                        analysis_result = analyze_with_gemini(resume_text, jd_text)
                        if analysis_result:
                            candidate_name = analysis_result.get("candidate_name", "Name Not Found")
                            insert_evaluation(batch_id, candidate_name, resume_file.name, jd_hash, resume_hash, analysis_result)
            st.success("Batch processing complete! The dashboard below has been updated.")
    else:
        st.warning("Please upload both a Job Description and at least one Resume.")


st.markdown("---")
st.header("Placement Dashboard")

# --- Dashboard Display and Filters ---
batches = get_distinct_batches()
if not batches:
    st.info("No batches have been processed yet. Upload a batch to begin.")
else:
    selected_batch = st.selectbox("Select a Batch to Review", options=batches, help="Choose a processing batch to view its candidates.")
    
    if selected_batch:
        evaluations = get_evaluations_by_batch(selected_batch)
        df = pd.DataFrame(evaluations)
        
        st.markdown("---")
        st.subheader("Filter by Score")
        
        score_options = ["No Filter", 40, 50, 60, 70, 80]
        score_threshold = st.selectbox("Shortlist candidates with a score of at least:", options=score_options)

        df_filtered = df
        if score_threshold != "No Filter":
            df_filtered = df_filtered[df_filtered["relevance_score"] >= score_threshold]
        
        st.markdown("---")
        st.subheader("Summary Table")

        # --- THIS SECTION HAS BEEN MODIFIED TO FIX THE ERROR ---
        # Prepare the DataFrame for display
        df_display = df_filtered[[
            "candidate_name", "relevance_score", "verdict", "resume_filename"
        ]].rename(columns={
            "candidate_name": "Candidate Name", "relevance_score": "Score (%)", 
            "verdict": "Verdict", "resume_filename": "Original Filename"
        })

        # Apply styling to center the 'Score (%)' column using Pandas Styler
        styler = df_display.style.set_properties(**{'text-align': 'center'}, subset=['Score (%)'])

        # Display the styled DataFrame
        st.dataframe(styler, use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("Detailed Candidate Analysis")
        if df_filtered.empty:
            st.warning("No candidates match the current filter settings.")
        else:
            for index, row in df_filtered.iterrows():
                with st.expander(f"**{row['candidate_name']}** | Score: {row['relevance_score']}% | Verdict: {row['verdict']}"):
                    st.markdown("**Summary:**")
                    st.write(row['summary'])
                    
                    c1, c2 = st.columns(2)
                    with c1:
                        st.markdown("**Strengths (Feedback for Recruiters):**")
                        strengths = json.loads(row['strengths'])
                        for strength in strengths:
                            st.markdown(f"- {strength}")
                    with c2:
                        st.markdown("**Gaps (Feedback for Students):**")
                        gaps = json.loads(row['gaps'])
                        for gap in gaps:
                            st.markdown(f"- {gap}")