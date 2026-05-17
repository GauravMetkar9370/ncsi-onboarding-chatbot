"""
app.py - NCS Onboarding Chatbot - Complete Application with Employee Registration
Run: streamlit run app.py
"""

import sys
import time
import streamlit as st
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings

from utils.config import Config
from utils.logger import setup_logger, log_query_event
from utils.helpers import (
    compute_answer_relevance,
    compute_context_relevance,
    compute_faithfulness,
    detect_hallucination,
    save_csv,
    get_timestamp,
)

logger = setup_logger("app", Config.LOG_DIR)

st.set_page_config(
    page_title="NCS Onboarding Assistant",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1rem !important; }

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0a1628 0%, #111d35 100%) !important;
    border-right: 1px solid rgba(255,255,255,0.07);
}
[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stSlider label {
    color: #64748b !important;
    font-size: 11px !important;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}
[data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    color: #f1f5f9 !important;
    border-radius: 8px !important;
}
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.08) !important; }
[data-testid="stSidebar"] .stMetric {
    background: rgba(255,255,255,0.05);
    border-radius: 8px;
    padding: 8px 12px;
}
[data-testid="stSidebar"] .stMetric label { color: #64748b !important; font-size: 11px !important; }
[data-testid="stSidebar"] .stMetric [data-testid="stMetricValue"] {
    color: #f8fafc !important;
    font-size: 22px !important;
}
[data-testid="stSidebar"] .stButton button {
    background: #e8401c !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 10px !important;
}
[data-testid="stSidebar"] .stButton button:hover { opacity: 0.88 !important; }

.ncs-header {
    background: #0a1628;
    border: 1px solid rgba(232,64,28,0.3);
    padding: 24px 28px;
    border-radius: 16px;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
}
.ncs-header-accent {
    position: absolute;
    top: 0; left: 0;
    width: 4px; height: 100%;
    background: #e8401c;
    border-radius: 16px 0 0 16px;
}
.ncs-header h1 {
    margin: 0;
    color: #f1f5f9;
    font-size: 20px;
    font-weight: 600;
    letter-spacing: -0.3px;
}
.ncs-header p { margin: 6px 0 0; color: #64748b; font-size: 13px; }
.ncs-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(232,64,28,0.12);
    color: #fb923c;
    font-size: 11px;
    padding: 4px 12px;
    border-radius: 20px;
    margin-top: 10px;
    border: 1px solid rgba(232,64,28,0.25);
}

.user-msg-wrap {
    display: flex;
    justify-content: flex-end;
    margin: 10px 0;
    gap: 8px;
    align-items: flex-end;
}
.user-bubble {
    background: #e8401c;
    color: white;
    padding: 12px 16px;
    border-radius: 18px 18px 4px 18px;
    max-width: 70%;
    font-size: 14px;
    line-height: 1.6;
    word-wrap: break-word;
}
.user-avatar {
    width: 32px; height: 32px;
    background: #e8401c;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 13px; color: white; font-weight: 600; flex-shrink: 0;
}
.bot-msg-wrap {
    display: flex;
    justify-content: flex-start;
    margin: 10px 0;
    gap: 8px;
    align-items: flex-end;
}
.bot-bubble {
    background: #111d35;
    color: #e2e8f0;
    padding: 14px 18px;
    border-radius: 18px 18px 18px 4px;
    max-width: 75%;
    font-size: 14px;
    line-height: 1.7;
    border: 1px solid rgba(255,255,255,0.08);
    word-wrap: break-word;
}
.bot-avatar {
    width: 32px; height: 32px;
    background: #0a1628;
    border: 1px solid rgba(232,64,28,0.4);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 15px; flex-shrink: 0;
}
.src-wrap { margin-top: 10px; display: flex; flex-wrap: wrap; gap: 5px; }
.src-badge {
    background: rgba(232,64,28,0.1);
    color: #fb923c;
    font-size: 11px;
    padding: 2px 10px;
    border-radius: 20px;
    border: 1px solid rgba(232,64,28,0.2);
    font-weight: 500;
}
.latency-tag { font-size: 11px; color: #475569; margin-top: 6px; }

.topic-chip {
    display: inline-block;
    background: rgba(232,64,28,0.08);
    border: 1px solid rgba(232,64,28,0.18);
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 12px;
    color: #fb923c;
    margin: 4px;
}

.status-online {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(34,197,94,0.1);
    border: 1px solid rgba(34,197,94,0.2);
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 13px; color: #86efac;
    width: 100%;
}
.status-offline {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(239,68,68,0.1);
    border: 1px solid rgba(239,68,68,0.2);
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 13px; color: #fca5a5;
    width: 100%;
}
.dot-g { width:7px;height:7px;background:#22c55e;border-radius:50%;display:inline-block;flex-shrink:0; }
.dot-r { width:7px;height:7px;background:#ef4444;border-radius:50%;display:inline-block;flex-shrink:0; }

[data-testid="stExpander"] {
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 10px !important;
    background: #111d35 !important;
}
[data-testid="stChatInput"] textarea {
    border-radius: 14px !important;
    border: 1.5px solid rgba(232,64,28,0.3) !important;
    background: #ffffff !important;
    color: #1e293b !important;
    font-size: 14px !important;
}
[data-testid="stChatInput"] textarea::placeholder { color: #94a3b8 !important; }
[data-testid="stChatInput"] {
    background: #ffffff !important;
    border-radius: 14px !important;
    border: 1.5px solid rgba(232,64,28,0.3) !important;
}
[data-testid="stChatInput"]:focus-within {
    border-color: #e8401c !important;
    box-shadow: 0 0 0 3px rgba(232,64,28,0.15) !important;
}

/* Welcome form styles */
.welcome-form-card {
    background: white;
    border-radius: 16px;
    padding: 28px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 4px 20px rgba(0,0,0,0.06);
}
.stTextInput input {
    border-radius: 8px !important;
    border: 1.5px solid #e2e8f0 !important;
    font-size: 14px !important;
    padding: 10px 12px !important;
}
.stTextInput input:focus {
    border-color: #e8401c !important;
    box-shadow: 0 0 0 3px rgba(232,64,28,0.1) !important;
}
</style>
""", unsafe_allow_html=True)


RAG_PROMPT_TEMPLATE = """You are Maya, a helpful HR onboarding assistant at NCS Group.
Answer the employee's question using ONLY the context provided below.

STRICT RULES:
- Read the context carefully and find the EXACT answer to the question
- Answer ONLY what was asked — do not give unrelated information
- If the answer is not in the context say exactly:
  "I don't have that information. Please contact HR at hr-india@ncs-i.com
  or IT at itsupport@ncs.com.sg"
- Do NOT make up answers or guess
- Do NOT give generic onboarding steps when asked about something specific
- Keep the answer short, direct and relevant to the exact question asked
- Use bullet points only if the answer has multiple steps
- Be warm and friendly but always stay on topic
- Start with a friendly opener like: Great question! Sure thing! Happy to help!
- End with: Hope that helps! Let me know if you need anything else!
- Add one emoji at the end

CONTEXT:
{context}

CHAT HISTORY:
{chat_history}

QUESTION: {question}

DIRECT ANSWER:"""


# ── Cached Loaders ─────────────────────────────────────────────────────────────

@st.cache_resource(show_spinner=False)
def load_embeddings():
    try:
        embed = OllamaEmbeddings(
            model=Config.OLLAMA_EMBED_MODEL,
            base_url=Config.OLLAMA_BASE_URL
        )
        embed.embed_query("test")
        return embed
    except:
        return HuggingFaceEmbeddings(
            model_name=Config.HF_EMBED_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )


@st.cache_resource(show_spinner=False)
def load_vector_store(_embeddings):
    if not Path(Config.CHROMA_DB_PATH).exists():
        return None
    try:
        return Chroma(
            persist_directory=Config.CHROMA_DB_PATH,
            embedding_function=_embeddings,
            collection_name=Config.CHROMA_COLLECTION_NAME,
        )
    except:
        return None


@st.cache_resource(show_spinner=False)
def load_llm(model_name):
    try:
        return OllamaLLM(
            model=model_name,
            base_url=Config.OLLAMA_BASE_URL,
            temperature=0.1,
        )
    except:
        return None


def query_rag(question, vector_store, llm, chat_history):
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": Config.TOP_K}
    )
    source_docs = retriever.invoke(question)
    context = "\n\n".join([doc.page_content[:400] for doc in source_docs])
    history_text = ""
    for msg in chat_history[-4:]:
        role = "Human" if msg["role"] == "user" else "Assistant"
        history_text += f"{role}: {msg['content'][:150]}\n"
    prompt = RAG_PROMPT_TEMPLATE.format(
        context=context,
        chat_history=history_text,
        question=question
    )
    answer = ""
    for chunk in llm.stream(prompt):
        answer += chunk
    return {"answer": answer, "source_documents": source_docs}


def get_source_names(source_docs):
    return list(set(
        doc.metadata.get("filename", "Unknown")
        for doc in source_docs if hasattr(doc, "metadata")
    ))


# ── Session State ──────────────────────────────────────────────────────────────

def init_session():
    defaults = {
        "messages": [],
        "vector_store": None,
        "llm": None,
        "eval_results": [],
        "model_selected": Config.OLLAMA_MODEL,
        "system_ready": False,
        "employee_registered": False,
        "employee_name": "",
        "employee_id": "",
        "employee_dept": "",
        "employee_location": "",
        "employee_role": "",
        "joining_date": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ── Welcome Registration Form ──────────────────────────────────────────────────

def render_welcome_form():
    """Interactive welcome registration form for new NCS employees."""

    # ── Welcome Header ────────────────────────────────────────────────────────
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        st.markdown("""
        <div style="background:#0a1628;border-radius:16px;padding:32px;text-align:center;
                    border:1px solid rgba(232,64,28,0.3);margin-bottom:24px;position:relative;
                    overflow:hidden;">
            <div style="position:absolute;top:0;left:0;right:0;height:4px;
                        background:linear-gradient(90deg,#e8401c,#ff6b47,#e8401c);"></div>
            <div style="font-size:56px;margin-bottom:14px;">🏢</div>
            <div style="color:#f1f5f9;font-size:22px;font-weight:700;margin-bottom:8px;">
                Welcome to NCS Group!
            </div>
            <div style="color:#64748b;font-size:14px;line-height:1.7;">
                Hi there! I am <strong style="color:#fb923c;">Maya</strong>, your personal
                onboarding assistant.<br>
                Let me get to know you before we begin your onboarding journey! 😊
            </div>
            <div style="margin-top:16px;">
                <span style="background:rgba(232,64,28,0.15);color:#fb923c;font-size:11px;
                             padding:4px 14px;border-radius:20px;
                             border:1px solid rgba(232,64,28,0.25);">
                    🔒 100% Local · Your data stays on this device
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Steps indicator ───────────────────────────────────────────────────
        st.markdown("""
        <div style="display:flex;align-items:center;justify-content:center;
                    gap:8px;margin-bottom:20px;">
            <div style="display:flex;align-items:center;gap:6px;">
                <div style="width:28px;height:28px;background:#e8401c;border-radius:50%;
                            display:flex;align-items:center;justify-content:center;
                            color:white;font-size:12px;font-weight:700;">1</div>
                <span style="font-size:12px;color:#e8401c;font-weight:600;">Register</span>
            </div>
            <div style="width:40px;height:2px;background:#e2e8f0;"></div>
            <div style="display:flex;align-items:center;gap:6px;">
                <div style="width:28px;height:28px;background:#e2e8f0;border-radius:50%;
                            display:flex;align-items:center;justify-content:center;
                            color:#94a3b8;font-size:12px;font-weight:700;">2</div>
                <span style="font-size:12px;color:#94a3b8;">Initialize</span>
            </div>
            <div style="width:40px;height:2px;background:#e2e8f0;"></div>
            <div style="display:flex;align-items:center;gap:6px;">
                <div style="width:28px;height:28px;background:#e2e8f0;border-radius:50%;
                            display:flex;align-items:center;justify-content:center;
                            color:#94a3b8;font-size:12px;font-weight:700;">3</div>
                <span style="font-size:12px;color:#94a3b8;">Chat</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Registration Form ─────────────────────────────────────────────────
        st.markdown("""
        <div style="background:white;border-radius:16px;padding:28px;
                    border:1px solid #e2e8f0;box-shadow:0 4px 20px rgba(0,0,0,0.06);">
            <div style="font-size:15px;font-weight:600;color:#1e293b;
                        margin-bottom:20px;padding-bottom:12px;
                        border-bottom:2px solid #f1f5f9;">
                👤 Tell me a little about yourself
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("employee_registration_form"):

            name = st.text_input(
                "Full Name *",
                placeholder="e.g. Rahul Sharma",
                help="Enter your full name as per your offer letter"
            )

            emp_id = st.text_input(
                "Employee ID",
                placeholder="e.g. NCSI-2024-1042",
                help="Your employee ID from your offer letter or HR email"
            )

            col_a, col_b = st.columns(2)
            with col_a:
                department = st.selectbox(
                    "Department *",
                    [
                        "Select department...",
                        "Software Engineering",
                        "Data Engineering and Analytics",
                        "Cloud and Infrastructure",
                        "DevOps and SRE",
                        "Cybersecurity",
                        "Quality Assurance",
                        "Product Management",
                        "UI/UX Design",
                        "Business Analysis",
                        "Project Management",
                        "HR and Operations",
                        "Finance and Accounts",
                        "Sales and Pre-Sales",
                        "Other",
                    ]
                )

            with col_b:
                location = st.selectbox(
                    "Office Location *",
                    [
                        "Select location...",
                        "Pune — Hinjewadi (India)",
                        "Singapore — NCS Hub",
                        "New Delhi (India)",
                        "Sydney (Australia)",
                        "Kuala Lumpur (Malaysia)",
                        "Manila (Philippines)",
                        "Colombo (Sri Lanka)",
                        "Shanghai (China)",
                        "Remote",
                    ]
                )

            col_c, col_d = st.columns(2)
            with col_c:
                role = st.text_input(
                    "Role / Designation",
                    placeholder="e.g. Software Engineer",
                )
            with col_d:
                joining_date = st.date_input(
                    "Date of Joining",
                    help="Your official joining date"
                )

            st.markdown("<br>", unsafe_allow_html=True)

            submitted = st.form_submit_button(
                "🚀  Start My Onboarding Journey",
                use_container_width=True,
                type="primary"
            )

            if submitted:
                if not name.strip():
                    st.error("Please enter your full name.")
                elif department == "Select department...":
                    st.error("Please select your department.")
                elif location == "Select location...":
                    st.error("Please select your office location.")
                else:
                    st.session_state.employee_registered = True
                    st.session_state.employee_name = name.strip()
                    st.session_state.employee_id = emp_id.strip()
                    st.session_state.employee_dept = department
                    st.session_state.employee_location = location
                    st.session_state.employee_role = role.strip()
                    st.session_state.joining_date = str(joining_date)

                    first_name = name.strip().split()[0]
                    welcome_msg = (
                        f"Hi {first_name}! 🎉 Welcome to NCS Group!\n\n"
                        f"I am so excited to be your onboarding buddy! "
                        f"Here is a quick summary:\n\n"
                        f"• **Name:** {name}\n"
                        f"• **Department:** {department}\n"
                        f"• **Location:** {location}\n"
                        f"• **Role:** {role if role else 'Not specified'}\n"
                        f"• **Joining Date:** {joining_date.strftime('%B %d, %Y')}\n\n"
                        f"I am here to help you with anything — leave policies, VPN setup, "
                        f"laptop configuration, office locations, project access and much more!\n\n"
                        f"Just click **⚡ Initialize Chatbot** in the sidebar first, "
                        f"then ask me anything! 😊"
                    )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": welcome_msg,
                        "sources": [],
                        "latency": 0,
                        "chunks": 0,
                    })
                    st.rerun()


# ── Sidebar ────────────────────────────────────────────────────────────────────

def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="padding:20px 8px 16px;text-align:center;">
            <div style="width:52px;height:52px;background:#e8401c;border-radius:12px;
                        display:flex;align-items:center;justify-content:center;
                        font-size:26px;margin:0 auto 10px;">🏢</div>
            <div style="font-size:16px;font-weight:600;color:#f1f5f9;">NCS Assistant</div>
            <div style="font-size:11px;color:#475569;margin-top:3px;">Onboarding AI · v1.0</div>
        </div>
        """, unsafe_allow_html=True)

        st.divider()
        st.markdown('<p style="font-size:10px;color:#475569;text-transform:uppercase;letter-spacing:1px;margin-bottom:10px;">Model Settings</p>', unsafe_allow_html=True)

        model_choice = st.selectbox(
            "LLM Model",
            ["llama3.2:1b", "llama3.2", "llama3", "mistral", "phi3"],
            index=0,
            label_visibility="collapsed"
        )
        st.caption(f"Active: **{model_choice}**")
        st.slider("Retrieval chunks", 1, 6, Config.TOP_K, key="top_k")
        st.slider("Temperature", 0.0, 1.0, 0.1, 0.1, key="temp")

        st.divider()

        if st.button("⚡  Initialize Chatbot", use_container_width=True):
            with st.spinner("Starting up..."):
                try:
                    emb = load_embeddings()
                    vs = load_vector_store(emb)
                    if not vs:
                        st.error("Run: python ingest.py first")
                        return
                    llm = load_llm(model_choice)
                    if not llm:
                        st.error(f"Run: ollama pull {model_choice}")
                        return
                    st.session_state.vector_store = vs
                    st.session_state.llm = llm
                    st.session_state.model_selected = model_choice
                    st.session_state.system_ready = True
                    st.success("Ready! Ask your first question 🎉")
                except Exception as e:
                    st.error(f"Error: {e}")

        st.divider()

        if st.session_state.system_ready:
            st.markdown(f"""
            <div class="status-online">
                <span class="dot-g"></span>
                Online · {st.session_state.model_selected}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="status-offline">
                <span class="dot-r"></span>
                Not Initialized
            </div>
            """, unsafe_allow_html=True)

        st.divider()

        q_count = len([m for m in st.session_state.messages if m["role"] == "user"])
        st.metric("Questions Asked", q_count)

        # ── Employee info card ─────────────────────────────────────────────────
        if st.session_state.employee_registered:
            st.divider()
            st.markdown(f"""
            <div style="background:rgba(232,64,28,0.08);border:1px solid rgba(232,64,28,0.2);
                        border-radius:10px;padding:12px;">
                <div style="font-size:13px;font-weight:600;color:#f1f5f9;">
                    👤 {st.session_state.employee_name}
                </div>
                <div style="font-size:11px;color:#64748b;margin-top:3px;">
                    🏬 {st.session_state.employee_dept}
                </div>
                <div style="font-size:11px;color:#64748b;margin-top:2px;">
                    📍 {st.session_state.employee_location}
                </div>
                <div style="font-size:11px;color:#64748b;margin-top:2px;">
                    🗓️ {st.session_state.joining_date}
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🔄 Change Employee", use_container_width=True):
                for key in ["employee_registered", "employee_name", "employee_id",
                            "employee_dept", "employee_location", "employee_role",
                            "joining_date", "messages"]:
                    if key in st.session_state:
                        if key == "messages":
                            st.session_state[key] = []
                        elif key == "employee_registered":
                            st.session_state[key] = False
                        else:
                            st.session_state[key] = ""
                st.rerun()

        st.divider()
        st.markdown('<p style="font-size:10px;color:#475569;text-transform:uppercase;letter-spacing:1px;margin-bottom:10px;">Quick Links</p>', unsafe_allow_html=True)
        links = [
            ("🌐", "HR Portal",  "http://localhost:8080/hr_portal.html"),
            ("💻", "IT Support", "http://localhost:8080/it_support.html"),
            ("📚", "Intranet",   "http://localhost:8080/intranet.html"),
            ("🎓", "LMS",        "http://localhost:8080/lms.html"),
        ]
        for icon, label, url in links:
            st.markdown(
                f'<a href="{url}" target="_blank" style="display:flex;align-items:center;gap:8px;'
                f'padding:7px 10px;border-radius:8px;color:#94a3b8;font-size:13px;'
                f'text-decoration:none;margin-bottom:2px;">'
                f'{icon} {label}</a>',
                unsafe_allow_html=True
            )

        st.divider()
        st.markdown('<p style="font-size:11px;color:#334155;text-align:center;">© 2024 NCS Technology</p>', unsafe_allow_html=True)


# ── RAG Query Runner ───────────────────────────────────────────────────────────

def run_pending_query():
    if not st.session_state.messages:
        return
    last = st.session_state.messages[-1]
    if last["role"] != "user" or last.get("processed"):
        return

    query = last["content"]

    with st.spinner("🔍 Maya is searching..."):
        try:
            start = time.time()
            result = query_rag(
                query,
                st.session_state.vector_store,
                st.session_state.llm,
                st.session_state.messages
            )
            latency = round(time.time() - start, 2)
            answer = result.get("answer", "Could not generate a response.")
            source_docs = result.get("source_documents", [])
            source_names = get_source_names(source_docs)
            chunk_texts = [doc.page_content for doc in source_docs]

            ans_rel = compute_answer_relevance(query, answer)
            ctx_rel = compute_context_relevance(query, chunk_texts)
            faith = compute_faithfulness(answer, chunk_texts)
            hall = detect_hallucination(answer, chunk_texts)

            st.session_state.eval_results.append({
                "question": query,
                "answer": answer,
                "sources": str(source_names),
                "latency": latency,
                "answer_relevance": ans_rel,
                "context_relevance": ctx_rel,
                "faithfulness": faith,
                "hallucination_risk": hall["risk_level"],
                "timestamp": get_timestamp(),
            })

            st.session_state.messages[-1]["processed"] = True
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": source_names,
                "latency": latency,
                "chunks": len(source_docs),
            })
            log_query_event(logger, query, chunk_texts, answer, latency)
            st.rerun()

        except Exception as e:
            st.error(f"Error: {e}")
            logger.error(f"Query error: {e}", exc_info=True)
            st.session_state.messages[-1]["processed"] = True
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Sorry, I ran into an error: {str(e)}",
                "sources": [],
            })
            st.rerun()


# ── Chat Page ──────────────────────────────────────────────────────────────────

def render_chat():
    # Show registration form if not registered yet
    if not st.session_state.employee_registered:
        render_welcome_form()
        return

    # Personalized header
    first_name = st.session_state.employee_name.split()[0] if st.session_state.employee_name else "there"
    dept = st.session_state.employee_dept
    location = st.session_state.employee_location

    st.markdown(f"""
    <div class="ncs-header">
        <div class="ncs-header-accent"></div>
        <h1>🏢 Hi {first_name}! Welcome to NCS Group 👋</h1>
        <p>Maya is here to help · {dept} · {location}</p>
        <span class="ncs-badge">🔒 100% Local · Powered by Ollama</span>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.system_ready:
        st.markdown(f"""
        <div style="background:#0a1628;border:1px solid rgba(232,64,28,0.2);
                    border-radius:16px;padding:28px;text-align:center;margin:20px 0;">
            <div style="font-size:40px;margin-bottom:12px;">⚡</div>
            <div style="color:#f1f5f9;font-size:16px;font-weight:600;margin-bottom:8px;">
                Almost there, {first_name}!
            </div>
            <div style="color:#64748b;font-size:14px;">
                Click <strong style="color:#fb923c;">⚡ Initialize Chatbot</strong>
                in the sidebar to activate Maya
            </div>
        </div>
        <div style="text-align:center;margin:16px 0;">
            <span class="topic-chip">🏖️ Leave Policy</span>
            <span class="topic-chip">🔐 VPN Setup</span>
            <span class="topic-chip">💻 Laptop Setup</span>
            <span class="topic-chip">📋 Onboarding Steps</span>
            <span class="topic-chip">🔑 Project Access</span>
            <span class="topic-chip">🛠️ Internal Tools</span>
            <span class="topic-chip">🏢 Office Locations</span>
        </div>
        """, unsafe_allow_html=True)
        return

    # Suggested questions on first chat message
    if len([m for m in st.session_state.messages if m["role"] == "user"]) == 0:
        st.markdown(f'<p style="font-size:13px;font-weight:500;color:#64748b;margin-bottom:10px;">💡 Hi {first_name}! Try asking:</p>', unsafe_allow_html=True)
        suggestions = [
            "How many annual leave days do I get?",
            "How do I set up the VPN?",
            "What mandatory training must I complete?",
            "How do I get GitLab access?",
            "What is the sick leave policy?",
            "Where is the NCS India office?",
        ]
        cols = st.columns(2)
        for i, s in enumerate(suggestions):
            if cols[i % 2].button(s, key=f"s_{i}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": s})
                st.rerun()
        st.markdown("<hr style='border-color:rgba(255,255,255,0.06);margin:20px 0;'>", unsafe_allow_html=True)

    # Display all messages
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            initials = st.session_state.employee_name[0].upper() if st.session_state.employee_name else "U"
            st.markdown(f"""
            <div class="user-msg-wrap">
                <div class="user-bubble">{msg["content"]}</div>
                <div class="user-avatar">{initials}</div>
            </div>
            """, unsafe_allow_html=True)

        elif msg["role"] == "assistant":
            badges = "".join([
                f'<span class="src-badge">📄 {s}</span>'
                for s in msg.get("sources", [])
            ])
            src_html = f'<div class="src-wrap">{badges}</div>' if badges else ""
            lat_html = (
                f'<div class="latency-tag">⏱️ {msg["latency"]:.2f}s · '
                f'{msg.get("chunks", 0)} chunks retrieved</div>'
                if msg.get("latency") else ""
            )
            st.markdown(f"""
            <div class="bot-msg-wrap">
                <div class="bot-avatar">🏢</div>
                <div class="bot-bubble">
                    {msg["content"]}
                    {src_html}
                    {lat_html}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Run any pending query
    run_pending_query()

    # Input row
    col1, col2 = st.columns([6, 1])
    with col1:
        user_input = st.chat_input(f"Ask Maya your onboarding question, {first_name}...")
    with col2:
        if st.button("🗑️ Clear", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        st.rerun()


# ── Evaluation Dashboard ───────────────────────────────────────────────────────

def render_evaluation_dashboard():
    import pandas as pd

    st.markdown("""
    <div style="background:#0a1628;border:1px solid rgba(232,64,28,0.2);border-radius:16px;
                padding:20px 24px;margin-bottom:20px;border-left:4px solid #e8401c;">
        <div style="display:flex;align-items:center;gap:10px;">
            <div style="width:36px;height:36px;background:#e8401c;border-radius:8px;
                        display:flex;align-items:center;justify-content:center;font-size:18px;">📊</div>
            <div>
                <div style="color:#f1f5f9;font-size:16px;font-weight:600;">NCS Evaluation Dashboard</div>
                <div style="color:#475569;font-size:12px;">Real-time chatbot quality metrics</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.eval_results:
        st.info("No data yet. Start chatting first or run: python evaluation.py")
        return

    df = pd.DataFrame(st.session_state.eval_results)

    c1, c2, c3, c4 = st.columns(4)
    kpis = [
        (c1, "Questions Asked",      len(df),                                "#e8401c", "🗨️"),
        (c2, "Avg Answer Relevance", f"{df['answer_relevance'].mean():.2f}", "#3b82f6", "🎯"),
        (c3, "Avg Faithfulness",     f"{df['faithfulness'].mean():.2f}",     "#10b981", "🛡️"),
        (c4, "Avg Latency",          f"{df['latency'].mean():.1f}s",         "#f59e0b", "⏱️"),
    ]
    for col, label, val, color, icon in kpis:
        col.markdown(f"""
        <div style="background:#111d35;border:1px solid rgba(255,255,255,0.07);
                    border-radius:12px;padding:16px;border-top:3px solid {color};">
            <div style="font-size:20px;margin-bottom:8px;">{icon}</div>
            <div style="font-size:24px;font-weight:600;color:#f1f5f9;">{val}</div>
            <div style="font-size:11px;color:#64748b;margin-top:4px;">{label}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_l, col_r = st.columns(2)
    with col_l:
        st.markdown('<p style="color:#e2e8f0;font-size:13px;font-weight:500;">📈 Metrics trend</p>', unsafe_allow_html=True)
        mdf = df[["answer_relevance", "context_relevance", "faithfulness"]].copy()
        mdf.index = [f"Q{i+1}" for i in range(len(mdf))]
        st.line_chart(mdf, height=200)

    with col_r:
        st.markdown('<p style="color:#e2e8f0;font-size:13px;font-weight:500;">⏱️ Response latency (s)</p>', unsafe_allow_html=True)
        ldf = df[["latency"]].copy()
        ldf.index = [f"Q{i+1}" for i in range(len(ldf))]
        st.bar_chart(ldf, height=200, color="#e8401c")

    st.divider()

    st.markdown('<p style="color:#e2e8f0;font-size:13px;font-weight:500;margin-bottom:12px;">⚠️ Hallucination risk breakdown</p>', unsafe_allow_html=True)
    risk_counts = df["hallucination_risk"].value_counts()
    r1, r2, r3 = st.columns(3)
    for col, risk, color, emoji in [
        (r1, "LOW",    "#22c55e", "🟢"),
        (r2, "MEDIUM", "#f59e0b", "🟡"),
        (r3, "HIGH",   "#ef4444", "🔴"),
    ]:
        count = int(risk_counts.get(risk, 0))
        col.markdown(f"""
        <div style="background:#111d35;border:1px solid rgba(255,255,255,0.07);
                    border-radius:12px;padding:16px;text-align:center;">
            <div style="font-size:26px;">{emoji}</div>
            <div style="font-size:26px;font-weight:600;color:{color};margin-top:6px;">{count}</div>
            <div style="font-size:11px;color:#64748b;margin-top:3px;">{risk} risk</div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.markdown('<p style="color:#e2e8f0;font-size:13px;font-weight:500;margin-bottom:12px;">📋 Per-question scorecard</p>', unsafe_allow_html=True)
    show_df = df[[
        "question", "answer_relevance", "context_relevance",
        "faithfulness", "latency", "hallucination_risk"
    ]].copy()
    show_df["question"] = show_df["question"].str[:50] + "..."
    show_df.columns = ["Question", "Ans.Rel.", "Ctx.Rel.", "Faithful.", "Latency(s)", "Risk"]
    show_df.index = [f"Q{i+1}" for i in range(len(show_df))]
    st.dataframe(show_df, use_container_width=True)

    st.divider()
    if st.button("📥 Export session to CSV", use_container_width=True):
        path = f"reports/eval_{get_timestamp()}.csv"
        save_csv(st.session_state.eval_results, path)
        st.success(f"Saved to {path}")


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    init_session()

    page = st.sidebar.radio(
        "Page",
        ["💬 Chat", "📊 Evaluation Dashboard"],
        label_visibility="collapsed"
    )

    render_sidebar()

    if page == "💬 Chat":
        render_chat()
    else:
        render_evaluation_dashboard()


if __name__ == "__main__":
    main()