Automated Resume Relevance Checker using Gemini API
This project is a Python-based tool that leverages the Google Gemini API to automatically analyze a resume against a given job description. It calculates a relevance score, identifies missing keywords, and provides a concise summary of how well the candidate's profile matches the job requirements.

This tool is designed to assist recruiters in quickly screening candidates and to help job seekers tailor their resumes for specific roles.

## Features 🚀
Relevance Scoring: Calculates a percentage score indicating the match between the resume and the job description.

Strength & Weakness Analysis: Provides a brief, AI-generated summary of the candidate's strong points and areas where their resume is lacking for the specific role.

Keyword Identification: Lists crucial keywords and skills from the job description that are missing in the resume.

Multi-format Support: Can process resumes in both .pdf and .docx formats.

Easy to Use: Simple command-line interface to input the job description and resume file.

## How It Works
The application follows a simple workflow:

Input: The user provides a job description and the path to a resume file.

Text Extraction: A Python script extracts the raw text content from both the job description and the uploaded resume file.

API Call: The extracted texts are sent to the Google Gemini API with a carefully crafted prompt. The prompt instructs the model to act as a hiring manager, compare the two documents, and return its analysis in a structured format (JSON).

Output: The script parses the JSON response from the API and displays the relevance score, summary, and missing keywords in a clean, readable format on the console.

## Tech Stack & Requirements
Language: Python 3.8+

Core API: Google Gemini API (google-generativeai)

File Handling:

PyPDF2 for reading .pdf files.

python-docx for reading .docx files.

Environment Management: python-dotenv for handling the API key securely.

## Setup and Installation 🛠️
Follow these steps to get the project running on your local machine.

1. Clone the Repository
Bash

git clone https://github.com/your-username/resume-relevance-checker.git
cd resume-relevance-checker
2. Create a Virtual Environment
It's recommended to use a virtual environment to manage project dependencies.

Bash

# For macOS/Linux
python3 -m venv venv
source venv/bin/activate

# For Windows
python -m venv venv
venv\Scripts\activate
3. Install Dependencies
Install all the required Python libraries from the requirements.txt file.

Bash

pip install -r requirements.txt
4. Configure Your API Key
You need a Google Gemini API key to run this application.

Get your API key from Google AI Studio.

Create a file named .env in the root directory of the project.

Add your API key to the .env file as shown below:

GEMINI_API_KEY="YOUR_API_KEY_HERE"
## Usage Guide
Place the resume file you want to analyze (e.g., my_resume.pdf) in the project directory.

Run the main script from your terminal:

Bash

python main.py
The script will prompt you to:

Enter the path to the resume file.

Paste the full job description into the terminal.

After you provide the inputs, the script will process the data and print the analysis.

Example Output:
-----------------------------------------
Resume Analysis Result
-----------------------------------------

✅ Relevance Score: 85%

👍 Strengths:
- Strong background in Python and data analysis, aligning well with the core requirements.
- Extensive experience with machine learning libraries mentioned in the job description.

🔍 Areas for Improvement:
- Lacks explicit experience with cloud platforms like AWS or GCP, which is a preferred qualification.
- No mention of project management tools like Jira.

🔑 Missing Keywords:
- AWS Sagemaker
- Agile Methodology
- Jira
- CI/CD
-----------------------------------------
