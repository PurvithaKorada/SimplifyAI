import os
import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference

load_dotenv()

def get_config(key, default=""):
    value = os.getenv(key)
    if value:
        return value.strip()

    try:
        return str(st.secrets.get(key, default)).strip()
    except Exception:
        return default
        
st.set_page_config(
    page_title="SimplifyAI | Learn Smarter",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------- Styling -------------------------
st.markdown("""
<style>
    .main {background: #f7f8fc;}
    .block-container {padding-top: 2rem; padding-bottom: 3rem;}
    .hero {
        padding: 1.5rem 1.7rem; border-radius: 18px;
        background: linear-gradient(120deg, #14213d, #345995);
        color: white; margin-bottom: 1.2rem;
    }
    .hero h1 {color: white; margin-bottom: .25rem;}
    .hero p {color: #e8eefb; margin-bottom: 0;}
    .small-muted {color: #687386; font-size: .92rem;}
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e7eaf1;
        padding: 14px; border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ------------------------- IBM Granite -------------------------
@st.cache_resource(show_spinner=False)
def get_granite_client(api_key: str, project_id: str, url: str, model_id: str):
    credentials = Credentials(url=url, api_key=api_key)
    return ModelInference(
        model_id=model_id,
        credentials=credentials,
        project_id=project_id,
        params={"max_tokens": 1400, "temperature": 0.3},
    )

def ask_granite(client, prompt: str) -> str:
    response = client.chat(
        messages=[{"role": "user", "content": prompt}]
    )
    return response["choices"][0]["message"]["content"].strip()

# ------------------------- Document processing -------------------------
def extract_pdf_text(uploaded_file) -> str:
    reader = PdfReader(uploaded_file)
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        if text.strip():
            pages.append(text)
    extracted = "\n\n".join(pages).strip()
    if not extracted:
        raise ValueError(
            "No selectable text was found. This may be a scanned PDF. "
            "Please try a text-based PDF or paste the text manually."
        )
    return extracted

def build_prompt(action, content, level="Beginner", question="", difficulty="Easy"):
    material = content[:18000]
    common = (
        "You are SimplifyAI, an academic learning assistant. "
        "Use the supplied study material as the source of truth. "
        "Do not invent facts or introduce unrelated topics. "
        "If the material does not contain the answer, say so clearly."
    )

    if action == "Simplify":
        level_rules = {
            "Beginner": "Assume the learner is new. Use plain English, define jargon, and give simple examples.",
            "Intermediate": "Assume basic familiarity. Explain how ideas work and how concepts relate.",
            "Advanced": "Use precise academic terminology, deeper mechanisms, assumptions, and technical detail."
        }
        task = f"""
Adapt the content for a {level} learner.
{level_rules[level]}
Preserve the original meaning. Use clear headings, definitions, examples grounded in the material,
and a short key-takeaways section.
"""
    elif action == "Summary":
        task = """
Create a structured study summary with: topic/title, overview, key points,
important terms and definitions, and a final takeaway. Include only points supported by the material.
"""
    elif action == "Ask a question":
        task = f"""
Answer this student question using ONLY the study material:
{question}
Explain clearly and organize the answer. If the answer is not supported by the notes,
say: "This information is not available in the provided study material."
"""
    elif action == "Generate quiz":
        task = f"""
Create up to 5 multiple-choice questions at {difficulty} difficulty.

STRICT REQUIREMENTS:
1. Use ONLY the supplied study material.
2. Each question must have exactly four options.
3. Only one option must be correct.
4. Do not put multiple options on the same line.
5. Keep every option on a separate line.
6. Include the correct answer and explanation below each question.
7. Do not introduce outside facts.

FOLLOW THIS EXACT FORMAT:

### Question 1
**Question:** Write the question here.

A. First option

B. Second option

C. Third option

D. Fourth option

**Correct Answer:** B. Correct option

**Explanation:** Explain why it is correct.

Repeat this format for every question.
"""
    else:  # Learning guide
        task = f"""
Create a learning guide for a {level} learner. Include learning objectives,
the key concepts to study, important terms, a sensible study order, and a revision checklist.
Only include information supported by the supplied material.
"""

    return f"""{common}

TASK:
{task}

STUDY MATERIAL:
{material}
"""

# ------------------------- Sidebar -------------------------
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/open-book.png", width=58)
    st.title("SimplifyAI")
    st.caption("Your AI-powered study companion")
    st.divider()
    st.subheader("IBM watsonx.ai settings")
    api_key = get_config("WATSONX_API_KEY")
    project_id = get_config("WATSONX_PROJECT_ID")
    watsonx_url = get_config(
    "WATSONX_URL", "https://eu-de.ml.cloud.ibm.com"
    )
    model_id = get_config(
    "WATSONX_MODEL_ID", "ibm/granite-4-h-small"
    )

    if api_key and project_id:
        st.success("Credentials found in .env")
    else:
        st.warning("Add your API key and Project ID to the .env file.")
    st.caption(f"Model: `{model_id}`")
    st.caption("Credentials are read locally and are not displayed.")

# ------------------------- Header -------------------------
st.markdown("""
<div class="hero">
  <h1>Learn difficult topics the simpler way.</h1>
  <p>Upload your notes, choose your learning level, and let IBM Granite help you understand them.</p>
</div>
""", unsafe_allow_html=True)

# ------------------------- Credentials validation -------------------------
client = None
if api_key and project_id:
    try:
        client = get_granite_client(api_key, project_id, watsonx_url, model_id)
    except Exception as exc:
        st.error(f"Could not initialize the IBM Granite client: {exc}")

# ------------------------- Upload and input -------------------------
left, right = st.columns([1.35, 1])
with left:
    st.subheader("1. Add your study material")
    uploaded_file = st.file_uploader(
        "Upload a PDF from your computer",
        type=["pdf"],
        help="The PDF is processed by this app; it does not need to be added to IBM project assets.",
    )
    pasted_text = st.text_area(
        "Or paste your notes here",
        height=170,
        placeholder="Paste a chapter, lecture notes, or academic content...",
    )

with right:
    st.subheader("2. Choose how to learn")
    level = st.selectbox("Your learning level", ["Beginner", "Intermediate", "Advanced"])
    action = st.selectbox(
        "What would you like SimplifyAI to do?",
        ["Simplify", "Summary", "Ask a question", "Generate quiz", "Learning guide"],
    )
    difficulty = st.selectbox("Quiz difficulty", ["Easy", "Medium", "Hard"],
                              disabled=(action != "Generate quiz"))
    question = ""
    if action == "Ask a question":
        question = st.text_input("Your question", placeholder="e.g. Explain the main concept...")
    run = st.button("✨ Generate learning content", type="primary", use_container_width=True)

# ------------------------- Process source -------------------------
content = ""
source_name = ""
if uploaded_file is not None:
    try:
        content = extract_pdf_text(uploaded_file)
        source_name = uploaded_file.name
    except Exception as exc:
        st.error(f"Could not read the PDF: {exc}")
elif pasted_text.strip():
    content = pasted_text.strip()
    source_name = "Pasted study notes"

if content:
    st.success(f"Study material ready: {source_name} · {len(content):,} characters")
    with st.expander("Preview extracted study material"):
        st.text(content[:5000] + ("\n\n[Preview shortened]" if len(content) > 5000 else ""))

# ------------------------- Generate -------------------------
if run:
    if not api_key or not project_id:
        st.error("IBM credentials are missing. Add WATSONX_API_KEY and WATSONX_PROJECT_ID to your .env file, then restart Streamlit.")
    elif client is None:
        st.error("The IBM Granite client could not be initialized. Check your settings and restart the app.")
    elif not content:
        st.warning("Upload a PDF or paste your study material first.")
    elif action == "Ask a question" and not question.strip():
        st.warning("Enter a question first.")
    else:
        prompt = build_prompt(action, content, level, question, difficulty)
        with st.spinner("IBM Granite is working on your study material..."):
            try:
                result = ask_granite(client, prompt)
                st.session_state["last_result"] = result
                st.session_state["last_action"] = action
                st.session_state["last_source"] = source_name
            except Exception as exc:
                st.error(f"IBM Granite request failed: {exc}")

# ------------------------- Results -------------------------
if st.session_state.get("last_result"):
    st.divider()
    st.subheader(f"Your result: {st.session_state.get('last_action', 'Learning content')}")
    st.caption(f"Based on: {st.session_state.get('last_source', 'Study material')}")
    st.markdown(st.session_state["last_result"])
    st.download_button(
        "⬇️ Download result as text",
        data=st.session_state["last_result"],
        file_name="simplifyai_result.txt",
        mime="text/plain",
    )

st.divider()
st.markdown(
    '<p class="small-muted">Powered by IBM watsonx.ai and IBM Granite · '
    'Check generated explanations against your course material.</p>',
    unsafe_allow_html=True,
)
