import requests
import streamlit as st

st.set_page_config(page_title="Tailor Resume", page_icon="📄", layout="wide")

API_BASE_URL = "http://127.0.0.1:8000"

st.title("Tailor Resume")
st.caption("AI-powered ATS score and resume tailoring tool")

uploaded_file = st.file_uploader("Upload your resume PDF", type=["pdf"])
job_description = st.text_area(
    "Paste the job description",
    height=220,
    placeholder="Paste the complete job description here...",
)

col1, col2 = st.columns(2)
with col1:
    analyze_clicked = st.button("Analyze ATS Score", use_container_width=True)
with col2:
    tailor_clicked = st.button("Tailor Resume", use_container_width=True)

if uploaded_file is None:
    st.info("Upload a resume PDF and provide a job description to begin.")
    st.stop()

if analyze_clicked:
    if not job_description.strip():
        st.warning("Please paste the job description before analyzing the resume.")
        st.stop()

    files = {"resume_file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
    data = {"job_description": job_description}

    with st.spinner("Analyzing ATS compatibility..."):
        response = requests.post(f"{API_BASE_URL}/analyze", files=files, data=data, timeout=60)

    if response.status_code != 200:
        st.error(f"Analysis failed: {response.text}")
        st.stop()

    result = response.json()
    score = result.get("ats_score", 0)

    st.subheader("ATS Score")
    st.progress(score / 100)
    st.metric("Overall ATS Match", f"{score}%")
    st.caption(result.get("summary", "Resume evaluation ready"))

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("### Keywords Found")
        matches = result.get("keywords_found", [])
        st.write(", ".join(matches) if matches else "No matching keywords found.")

    with col_b:
        st.markdown("### Missing Keywords")
        missing = result.get("missing_keywords", [])
        st.write(", ".join(missing) if missing else "No major gaps detected.")

    st.markdown("### Suggestions")
    for item in result.get("suggestions", []):
        st.write(f"- {item}")

if tailor_clicked:
    if not job_description.strip():
        st.warning("Please paste the job description before tailoring the resume.")
        st.stop()

    files = {"resume_file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
    data = {"job_description": job_description}

    with st.spinner("Generating a tailored resume draft..."):
        response = requests.post(f"{API_BASE_URL}/tailor", files=files, data=data, timeout=60)

    if response.status_code != 200:
        st.error(f"Tailoring failed: {response.text}")
        st.stop()

    payload = response.json()
    tailored_resume = payload.get("tailored_resume", "")

    st.subheader("Tailored Resume Preview")
    st.text_area("Updated resume content", tailored_resume, height=500)

    st.download_button(
        label="Download tailored resume",
        data=tailored_resume,
        file_name="tailored_resume.txt",
        mime="text/plain",
    )
