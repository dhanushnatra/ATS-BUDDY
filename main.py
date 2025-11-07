from scoring import ats_score_analysis,extract_from_pdf

import streamlit as st

st.header("ATS-BUDDY ( Resume Review and Scoring )")
pdf = st.file_uploader("Upload Your resume (PDF):")

jd = st.text_area("Insert job Description ")


if pdf is not None and jd != "":
    if st.button("get Report"):
        resume_text = extract_from_pdf(pdf.getvalue())
        resume_score = ats_score_analysis(resume_text=resume_text,job_description=jd)
        st.markdown(resume_score)