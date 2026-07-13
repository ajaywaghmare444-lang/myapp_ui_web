"""
AI Agent Chat — Streamlit UI
Connects to a FastAPI backend at /api/v1/agent/ask
"""

import os
import logging
import requests
import streamlit as st
from dotenv import load_dotenv

# Load local environment configurations
load_dotenv()

# Setup structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("app.frontend")

# ──────────────────────────────────────────────
# Page config
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="AI Agent Chat",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# Custom CSS — dark premium theme
# ──────────────────────────────────────────────
st.markdown(
    """
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">

    <style>
    /* ── Global reset & font ── */
    *, *::before, *::after { box-sizing: border-box; }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
    }

    /* ── Root tokens ── */
    :root {
        --bg-primary:    #0d0f17;
        --bg-secondary:  #151824;
        --bg-card:       #1c2033;
        --bg-input:      #242840;
        --accent:        #6c63ff;
        --accent-hover:  #574fe0;
        --accent-glow:   rgba(108,99,255,0.25);
        --text-primary:  #f0f0f8;
        --text-secondary:#8b8fa8;
        --text-muted:    #555972;
        --border:        rgba(255,255,255,0.07);
        --danger:        #ff4e6a;
        --success:       #3ecf8e;
        --radius-lg:     18px;
        --radius-md:     12px;
        --radius-sm:     8px;
    }

    /* ── App background ── */
    .stApp {
        background: var(--bg-primary) !important;
        background-image:
            radial-gradient(ellipse at 20% 20%, rgba(108,99,255,0.08) 0%, transparent 60%),
            radial-gradient(ellipse at 80% 80%, rgba(63,195,255,0.06) 0%, transparent 60%) !important;
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: var(--bg-secondary) !important;
        border-right: 1px solid var(--border) !important;
    }
    section[data-testid="stSidebar"] * {
        color: var(--text-primary) !important;
    }
    section[data-testid="stSidebar"] .stTextInput input,
    section[data-testid="stSidebar"] .stTextArea textarea {
        background: var(--bg-input) !important;
        border: 1px solid var(--border) !important;
        border-radius: var(--radius-sm) !important;
        color: var(--text-primary) !important;
        font-family: 'Inter', sans-serif !important;
    }
    section[data-testid="stSidebar"] .stTextInput input:focus,
    section[data-testid="stSidebar"] .stTextArea textarea:focus {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 2px var(--accent-glow) !important;
    }
    section[data-testid="stSidebar"] .stSlider > div > div > div {
        background: var(--accent) !important;
    }

    /* ── Chat messages ── */
    .stChatMessage {
        border-radius: var(--radius-lg) !important;
        border: 1px solid var(--border) !important;
        margin-bottom: 8px !important;
        animation: slideUp 0.3s ease !important;
        background: var(--bg-card) !important;
    }
    .stChatMessage p, .stChatMessage div {
        color: var(--text-primary) !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 14px !important;
        line-height: 1.65 !important;
    }

    /* User bubble accent */
    [data-testid="stChatMessageContent"] {
        background: transparent !important;
    }

    /* ── Chat input ── */
    .stChatInputContainer {
        background: var(--bg-card) !important;
        border: 1px solid var(--border) !important;
        border-radius: var(--radius-lg) !important;
        padding: 6px 10px !important;
        transition: border-color 0.2s !important;
    }
    .stChatInputContainer:focus-within {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 3px var(--accent-glow) !important;
    }
    .stChatInputContainer textarea {
        background: transparent !important;
        color: var(--text-primary) !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 14px !important;
    }
    .stChatInputContainer textarea::placeholder {
        color: var(--text-muted) !important;
    }
    .stChatInputContainer button {
        background: linear-gradient(135deg, var(--accent), #574fe0) !important;
        border-radius: 10px !important;
        border: none !important;
        box-shadow: 0 4px 15px var(--accent-glow) !important;
        transition: transform 0.2s, box-shadow 0.2s !important;
    }
    .stChatInputContainer button:hover {
        transform: scale(1.05) !important;
        box-shadow: 0 6px 20px var(--accent-glow) !important;
    }
    .stChatInputContainer button svg { fill: #fff !important; }

    /* ── Quick question buttons ── */
    .stApp div:not([data-testid="stSidebar"]) .stButton button {
        background: var(--bg-card) !important;
        border: 1px solid var(--border) !important;
        border-radius: 20px !important;
        color: var(--text-secondary) !important;
        font-size: 13px !important;
        font-family: 'Inter', sans-serif !important;
        padding: 6px 16px !important;
        transition: all 0.2s !important;
    }
    .stApp div:not([data-testid="stSidebar"]) .stButton button:hover {
        border-color: var(--accent) !important;
        color: var(--text-primary) !important;
        background: rgba(108,99,255,0.1) !important;
    }

    /* ── General buttons ── */
    .stButton > button {
        font-family: 'Inter', sans-serif !important;
    }

    /* ── Status badge ── */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        font-size: 12px;
        color: var(--text-secondary);
        background: var(--bg-card);
        padding: 5px 14px;
        border-radius: 20px;
        border: 1px solid var(--border);
        margin-bottom: 16px;
    }
    .status-dot {
        width: 8px; height: 8px;
        border-radius: 50%;
        display: inline-block;
        animation: pulse 2s ease-in-out infinite;
    }
    .status-dot.online  { background: #3ecf8e; box-shadow: 0 0 8px #3ecf8e; }
    .status-dot.offline { background: #ff4e6a; box-shadow: 0 0 8px #ff4e6a; animation: none; }

    /* ── Empty state ── */
    .empty-state {
        text-align: center;
        padding: 48px 20px 24px;
        animation: fadeIn 0.5s ease;
    }
    .empty-icon {
        width: 72px; height: 72px;
        background: linear-gradient(135deg, var(--accent), #3fc3ff);
        border-radius: 22px;
        display: flex; align-items: center; justify-content: center;
        font-size: 34px;
        box-shadow: 0 0 40px var(--accent-glow);
        margin: 0 auto 20px;
    }
    .empty-title {
        font-size: 24px; font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 8px;
    }
    .empty-sub {
        font-size: 14px; color: var(--text-secondary);
        max-width: 380px; margin: 0 auto 24px;
        line-height: 1.6;
    }

    /* ── Model tag ── */
    .model-tag {
        display: inline-block;
        font-size: 10px; font-weight: 600;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 6px;
    }

    /* ── Error bubble ── */
    .error-bubble {
        background: rgba(255,78,106,0.12);
        border: 1px solid rgba(255,78,106,0.3);
        color: #ff8fa0;
        border-radius: var(--radius-md);
        padding: 12px 16px;
        font-size: 13px;
        margin-top: 8px;
    }

    /* ── Sidebar header ── */
    .sidebar-header {
        display: flex; align-items: center; gap: 12px;
        padding-bottom: 16px;
        border-bottom: 1px solid var(--border);
        margin-bottom: 16px;
    }
    .sidebar-icon {
        width: 38px; height: 38px;
        background: linear-gradient(135deg, var(--accent), #3fc3ff);
        border-radius: 10px;
        display: flex; align-items: center; justify-content: center;
        font-size: 20px;
        box-shadow: 0 0 20px var(--accent-glow);
        flex-shrink: 0;
    }
    .sidebar-title {
        font-size: 17px; font-weight: 700;
        background: linear-gradient(135deg, #f0f0f8, #a0a0cc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sidebar-sub {
        font-size: 11px; color: var(--text-muted);
    }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 5px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 10px; }

    /* ── Animations ── */
    @keyframes slideUp {
        from { opacity: 0; transform: translateY(12px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes fadeIn {
        from { opacity: 0; } to { opacity: 1; }
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; } 50% { opacity: 0.45; }
    }

    /* ── Hide Streamlit chrome ── */
    header[data-testid="stHeader"] { visibility: hidden; height: 0px; }
    footer { visibility: hidden; }
    #MainMenu { visibility: hidden; }
    .block-container { padding-top: 1.5rem !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────
# Session state init
# ──────────────────────────────────────────────
DEFAULT_BACKEND = os.environ.get("BACKEND_URL", "http://127.0.0.1:8000")
DEFAULT_SYSTEM  = "You are a helpful, professional, and concise assistant."

if "messages"          not in st.session_state: st.session_state.messages          = []
if "backend_url"       not in st.session_state: st.session_state.backend_url       = DEFAULT_BACKEND
if "system_instruction"not in st.session_state: st.session_state.system_instruction= DEFAULT_SYSTEM
if "temperature"       not in st.session_state: st.session_state.temperature       = 1.0

# ──────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-header">
            <div class="sidebar-icon">🤖</div>
            <div>
                <div class="sidebar-title">AI Agent</div>
                <div class="sidebar-sub">Powered by OpenAI GPT</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Connection health check ──
    @st.cache_data(ttl=10)
    def check_connection(url: str) -> bool:
        try:
            r = requests.get(f"{url.rstrip('/')}/health", timeout=1.5)
            return r.ok
        except Exception:
            return False

    online = check_connection(st.session_state.backend_url)
    dot_cls   = "online"  if online else "offline"
    dot_label = "Connected" if online else "Offline"
    st.markdown(
        f'<div class="status-badge">'
        f'<span class="status-dot {dot_cls}"></span>{dot_label}'
        f'</div>',
        unsafe_allow_html=True,
    )

    st.divider()

    # ── Settings ──
    st.markdown("**⚙️ Settings**")

    system_instruction = st.text_area(
        "System Instruction",
        value=st.session_state.system_instruction,
        height=90,
        key="_system_input",
    )
    st.session_state.system_instruction = system_instruction

    temperature = st.slider(
        "Temperature",
        min_value=0.0, max_value=2.0,
        value=st.session_state.temperature,
        step=0.1,
        key="_temp_input",
    )
    st.session_state.temperature = temperature

    st.divider()

    # ── Clear chat ──
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ──────────────────────────────────────────────
# Helper — call FastAPI backend
# ──────────────────────────────────────────────
def ask_agent(prompt: str) -> dict:
    """POST to /api/v1/agent/ask and return {answer, model_used} or {error}."""
    url = f"{st.session_state.backend_url.rstrip('/')}/api/v1/agent/ask"
    try:
        resp = requests.post(
            url,
            json={
                "prompt": prompt,
                "system_instruction": st.session_state.system_instruction,
                "temperature": st.session_state.temperature,
            },
            timeout=60,
        )
        if resp.ok:
            data = resp.json()
            return {"answer": data.get("answer", ""), "model_used": data.get("model_used", "")}
        else:
            detail = resp.json().get("detail", f"Request failed ({resp.status_code})")
            return {"error": detail}
    except requests.exceptions.Timeout:
        return {"error": "Request timed out. Is the backend running?"}
    except Exception as e:
        return {"error": f"Could not reach the backend. Error: {type(e).__name__}: {str(e)}. URL: {url}"}

# ──────────────────────────────────────────────
# Main chat area
# ──────────────────────────────────────────────

# ── Health check notification banner ──
if not online:
    st.error("⚠️ Connection lost. The agent backend server is offline.")
    col_retry, _ = st.columns([1.5, 3])
    with col_retry:
        if st.button("🔄 Retry Connection", key="retry_conn_btn", use_container_width=True):
            logger.info("Retrying backend connection. Clearing health-check caches...")
            st.cache_data.clear()
            st.rerun()

# ── Empty state ──
if not st.session_state.messages:
    st.markdown(
        """
        <div class="empty-state">
            <div class="empty-icon">💬</div>
            <div class="empty-title">Ask me anything</div>
            <div class="empty-sub">
                I am your AI-powered assistant. Ask a question below and
                I will answer using the GPT model.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Quick question buttons
    col1, col2, col3, col4 = st.columns(4)
    quick_questions = [
        ("🔬 Quantum computing", "Explain quantum computing in simple terms."),
        ("🌍 World capitals",    "What is the capital of France?"),
        ("🌊 Ocean poem",        "Write a short poem about the ocean."),
        ("🔌 How APIs work",     "Explain how APIs work."),
    ]
    for col, (label, prompt) in zip([col1, col2, col3, col4], quick_questions):
        with col:
            # Disable quick questions if backend is offline
            if st.button(label, key=f"quick_{label}", use_container_width=True, disabled=not online):
                logger.info(f"Quick query triggered: '{prompt}'")
                st.session_state.messages.append({"role": "user", "content": prompt})
                st.rerun()

# ── Render existing messages ──
for msg in st.session_state.messages:
    avatar = "🧑" if msg["role"] == "user" else "🤖"
    with st.chat_message(msg["role"], avatar=avatar):
        if msg["content"]:
            st.write(msg["content"])
        if msg.get("model_used"):
            st.markdown(
                f'<div class="model-tag">Model: {msg["model_used"]}</div>',
                unsafe_allow_html=True,
            )
        if msg.get("error"):
            st.markdown(
                f'<div class="error-bubble">⚠️ {msg["error"]}</div>',
                unsafe_allow_html=True,
            )

# ── Process pending assistant response ──
if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
    user_prompt = st.session_state.messages[-1]["content"]
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Thinking…"):
            logger.info(f"Forwarding prompt to backend agent...")
            result = ask_agent(user_prompt)

        if "error" in result:
            logger.error(f"Backend call returned error: {result['error']}")
            st.markdown(
                f'<div class="error-bubble">⚠️ {result["error"]}</div>',
                unsafe_allow_html=True,
            )
            st.session_state.messages.append(
                {"role": "assistant", "content": "", "error": result["error"]}
            )
        else:
            answer = result["answer"]
            model_used = result.get("model_used", "")
            logger.info(f"Backend response received successfully (Model: {model_used}).")
            st.write(answer)
            if model_used:
                st.markdown(
                    f'<div class="model-tag">Model: {model_used}</div>',
                    unsafe_allow_html=True,
                )
            st.session_state.messages.append(
                {"role": "assistant", "content": answer, "model_used": model_used}
            )
        st.rerun()

# ── Normal chat input (disabled if backend is offline) ──
if not online:
    st.chat_input("Chat disabled — backend server is offline.", disabled=True)
else:
    if user_input := st.chat_input("Ask me anything… (Enter to send)"):
        logger.info(f"User query submitted: '{user_input}'")
        st.session_state.messages.append({"role": "user", "content": user_input})
        st.rerun()
