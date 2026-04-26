# %% [app.py]

import os
from io import BytesIO

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from pypdf import PdfReader


# -----------------------------
# Page settings
# -----------------------------
st.set_page_config(
    page_title="AI Exam Preparation Agent",
    page_icon="📚",
    layout="wide"
)


# -----------------------------
# Load API key
# -----------------------------
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except Exception:
        api_key = None

if not api_key:
    st.error("GROQ_API_KEY not found. Please check your .env file or Streamlit Secrets.")
    st.stop()


# -----------------------------
# Create Groq client
# -----------------------------
client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)


# -----------------------------
# App title
# -----------------------------
st.title("📚 AI Exam Preparation Agent")

st.markdown(
    """
    <p style='color: gray; font-size: 14px; margin-top: -10px;'>
        Created by Uzair
    </p>
    """,
    unsafe_allow_html=True
)

st.write(
    "Upload your study notes as a PDF. This app can summarize your notes, "
    "generate exam questions, create a revision plan, and prepare a complete study pack."
)


# -----------------------------
# Function: Extract text from PDF
# -----------------------------
def extract_text_from_pdf(uploaded_file):
    pdf_bytes = uploaded_file.getvalue()
    pdf_reader = PdfReader(BytesIO(pdf_bytes))

    full_text = ""

    for page_number, page in enumerate(pdf_reader.pages, start=1):
        page_text = page.extract_text()

        if page_text:
            full_text += f"\n\n--- Page {page_number} ---\n"
            full_text += page_text

    return full_text


# -----------------------------
# Function: Ask AI
# -----------------------------
def ask_ai(prompt):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful exam preparation assistant. "
                    "Explain everything in simple, clear, exam-focused language."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
    )

    return response.choices[0].message.content


# -----------------------------
# PDF Upload
# -----------------------------
st.info("Note: This app currently supports typed/selectable-text PDFs only. Scanned or image-based notes are not supported yet.")
uploaded_pdf = st.file_uploader(
    "Upload your PDF notes",
    type=["pdf"]
)


if uploaded_pdf is not None:
    st.success("PDF uploaded successfully.")
    st.write("File name:", uploaded_pdf.name)

    extracted_text = extract_text_from_pdf(uploaded_pdf)

    if len(extracted_text.strip()) > 500:
        

        # st.info(f"Total extracted characters: {len(extracted_text)}")

        limited_text = extracted_text[:12000]

        st.divider()

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("Summarize Notes"):
                with st.spinner("Generating summary..."):
                    summary_prompt = f"""
Summarize these notes in easy exam-focused language.

Use:
- Simple headings
- Bullet points
- Important definitions
- Key points for exams

Notes:
{limited_text}
"""
                    summary = ask_ai(summary_prompt)

                    st.subheader("AI Summary")
                    st.write(summary)

        with col2:
            if st.button("Generate Exam Questions"):
                with st.spinner("Generating exam questions..."):
                    question_prompt = f"""
Create exam questions from these notes.

Include:
- 5 short-answer questions
- 5 long-answer questions
- Answers in simple language

Notes:
{limited_text}
"""
                    questions = ask_ai(question_prompt)

                    st.subheader("Exam Questions")
                    st.write(questions)

        with col3:
            if st.button("Create Revision Plan"):
                with st.spinner("Creating revision plan..."):
                    plan_prompt = f"""
Create a simple revision plan from these notes.

Include:
- Important topics
- What to revise first
- What to memorize
- A short 3-day revision plan

Notes:
{limited_text}
"""
                    plan = ask_ai(plan_prompt)

                    st.subheader("Revision Plan")
                    st.write(plan)

        # IMPORTANT:
        # This block must be outside col1, col2, and col3.
        # It should start from the far left with no extra indentation.
        st.divider()

        if st.button("Create Complete Study Pack"):
            with st.spinner("Creating complete study pack..."):

                study_pack_prompt = f"""
You are an AI exam preparation agent.

Create a complete study pack from these notes.

Include:

1. Short Summary
2. Important Definitions
3. Key Exam Points
4. 5 Short-Answer Questions with Answers
5. 5 Long-Answer Questions with Answers
6. 3-Day Revision Plan
7. Final Exam Tips

Use simple and clear language.

Notes:
{limited_text}
"""

                study_pack = ask_ai(study_pack_prompt)

                st.subheader("Complete Study Pack")
                st.write(study_pack)

    else:
        st.error(
            "Very little readable text was found. This PDF may be scanned/image-based "
            "or may only contain page numbers. Please upload a typed/selectable-text PDF."
        )

else:
    st.warning("Please upload a PDF file to begin.")