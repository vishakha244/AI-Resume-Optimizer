import streamlit as st
from brain import generate_content, generate_docx, generate_questions
import base64

# -------- PAGE CONFIG --------
st.set_page_config(page_title="AI Resume Builder", layout="centered")

# -------- BACKGROUND + UI --------
def set_bg(image_file):
    with open(image_file, "rb") as f:
        encoded_string = base64.b64encode(f.read()).decode()

    bg_css = f"""
    <style>

    /* Background */
    .stApp {{
        background-image: url("data:image/png;base64,{encoded_string}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
    }}

    /* Dark overlay */
    .stApp::before {{
        content: "";
        position: fixed;
        width: 100%;
        height: 100%;
        background: rgba(0, 0, 0, 0.25);
        z-index: -1;
    }}

    /* Remove top strip */
    [data-testid="stHeader"] {{
        display: none;
    }}

    .block-container {{
        padding-top: 1rem;
    }}

    /* Glass Card */
    .glass {{
        background: rgba(255, 255, 255, 0.12);
        backdrop-filter: blur(14px);
        border-radius: 18px;
        padding: 25px;
        margin-bottom: 25px;
        border: 1px solid rgba(255,255,255,0.2);
        box-shadow: 0 10px 40px rgba(0,0,0,0.3);
    }}

    /* Upload Boxes GLASS */
    [data-testid="stFileUploader"] {{
        background: rgba(255, 255, 255, 0.12) !important;
        backdrop-filter: blur(14px);
        border-radius: 15px;
        padding: 15px;
        border: 1px solid rgba(255,255,255,0.2);
        box-shadow: 0 8px 30px rgba(0,0,0,0.3);
    }}

    /* Upload button */
    [data-testid="stFileUploader"] button {{
        background: rgba(0,0,0,0.6) !important;
        color: white !important;
        border-radius: 8px;
    }}

    /* -------- TEXT VISIBILITY FIX -------- */

    /* Upload labels */
    [data-testid="stFileUploader"] label {{
        color: white !important;
        font-weight: 600 !important;
        font-size: 15px;
        background: rgba(0,0,0,0.4);
        padding: 4px 8px;
        border-radius: 6px;
    }}

    /* Subheaders */
    h3 {{
        color: white !important;
        font-weight: 700 !important;
    }}

    /* General text */
    p, span, div {{
        color: #f1f1f1;
    }}

    small {{
        color: #dcdcdc !important;
    }}

    /* Buttons */
    .stButton > button {{
        border-radius: 12px;
        background: linear-gradient(135deg, #6a11cb, #2575fc);
        color: white;
        border: none;
        padding: 10px 18px;
        font-weight: 600;
        transition: 0.3s ease;
    }}

    .stButton > button:hover {{
        transform: scale(1.03);
        opacity: 0.95;
    }}

    /* Text area */
    textarea {{
        border-radius: 12px !important;
    }}

    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}

    </style>
    """
    st.markdown(bg_css, unsafe_allow_html=True)

# -------- APPLY BACKGROUND --------
set_bg("bcwp.png")

# -------- TITLE --------
st.markdown("""
<div style='
    text-align: center;
    padding: 15px;
    border-radius: 15px;
    backdrop-filter: blur(10px);
    background: linear-gradient(135deg, rgba(106,17,203,0.6), rgba(37,117,252,0.6));
    margin-bottom: 25px;
'>
    <h1 style='color: white; margin: 0; font-weight: 800; letter-spacing: 1px;'>
        💼 AI Resume Builder
    </h1>
</div>
""", unsafe_allow_html=True)

# -------- SESSION STATE --------
if "content" not in st.session_state:
    st.session_state.content = ""

# -------- UPLOAD SECTION --------
st.markdown('<div class="glass">', unsafe_allow_html=True)

resume_file = st.file_uploader("📄 Upload Resume", type=["pdf", "docx", "txt"])
jd_file = st.file_uploader("📑 Upload Job Description", type=["pdf", "docx", "txt"])

if st.button("✨ Generate Content"):
    if resume_file and jd_file:
        with st.spinner("Generating... ⏳"):
            st.session_state.content = generate_content(resume_file, jd_file)
    else:
        st.warning("Please upload both files!")

st.markdown('</div>', unsafe_allow_html=True)

# -------- EDIT SECTION --------
if st.session_state.content:
    st.markdown('<div class="glass">', unsafe_allow_html=True)

    st.subheader("✏️ Edit Resume")

    edited_text = st.text_area(
        "Edit if needed:",
        value=st.session_state.content,
        height=400
    )

    st.markdown('</div>', unsafe_allow_html=True)

    # -------- ACTION BUTTONS --------
    st.markdown('<div class="glass">', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    if st.button("📄 Generate Resume"):
        docx_file = generate_docx(edited_text)

        st.download_button(
            label="⬇️ Download Resume",
            data=docx_file,
            file_name="resume.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )

with col2:
    if st.button("❓ Generate Questions"):
        st.session_state.questions = generate_questions(resume_file, jd_file)

# -------- SHOW QUESTIONS CENTERED --------
if "questions" in st.session_state:
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    st.subheader("📌 Interview Questions")
    st.text_area("", st.session_state.questions, height=300)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)