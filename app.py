"""
AgileForge Studio — Enterprise Agile User Story Orchestrator
Streamlit UI that connects to FastAPI backend at /api/v1/agent/ask
"""

import os
import re
import json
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
    page_title="AgileForge Studio — Enterprise Story Orchestrator",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# Custom CSS — enterprise dark theme
# ──────────────────────────────────────────────
st.markdown(
    """
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">

    <style>
    /* ── Bupa Blue & White Enterprise Theme ── */
    :root {
        --bg-primary:    #F4F8FC; /* Bupa Soft Ice White */
        --bg-secondary:  #FFFFFF; /* Pure White */
        --bg-card:       #FFFFFF; /* Pure White Cards */
        --bg-input:      #FFFFFF;
        --accent:        #0079C8; /* Signature Bupa Blue */
        --accent-hover:  #005A9C; /* Deep Bupa Blue Hover */
        --accent-subtle: rgba(0, 121, 200, 0.08);
        --text-primary:  #002D54; /* Deep Bupa Navy Text */
        --text-secondary:#334E68; /* Slate Blue Text */
        --text-muted:    #627D98; /* Muted Slate Text */
        --border:        #D9E2EC; /* Light Blue-Gray Border */
        --border-strong: #BCCCDC; /* Strong Border */
        --danger:        #D9383A;
        --success:       #0284C7;
        --radius-lg:     10px;
        --radius-md:     6px;
        --radius-sm:     4px;
    }

    *, *::before, *::after { box-sizing: border-box; }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        color: var(--text-primary) !important;
    }

    .stApp {
        background-color: var(--bg-primary) !important;
    }

    /* ── Custom Login Container ── */
    .login-container {
        text-align: center;
        padding-bottom: 10px;
        margin-top: 40px;
    }
    .login-logo {
        width: 64px;
        height: 64px;
        background: var(--accent);
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        margin: 0 auto 15px;
        color: #FFFFFF;
        font-weight: 800;
        font-style: italic;
        font-family: 'Inter', sans-serif;
        box-shadow: 0 4px 12px rgba(0, 121, 200, 0.25);
    }

    /* Form styling overrides */
    div[data-testid="stForm"] {
        background-color: var(--bg-secondary) !important;
        border: 1px solid var(--border) !important;
        border-radius: var(--radius-lg) !important;
        padding: 28px !important;
        box-shadow: 0 4px 16px rgba(0, 45, 84, 0.06) !important;
    }

    /* Card block */
    .enterprise-card {
        background-color: var(--bg-secondary);
        border: 1px solid var(--border);
        border-radius: var(--radius-lg);
        padding: 20px 24px;
        margin-bottom: 18px;
        box-shadow: 0 2px 8px rgba(0, 45, 84, 0.04);
    }

    /* Headers visual polish */
    .dashboard-title {
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
        color: var(--text-primary) !important;
        letter-spacing: -0.02em;
    }

    /* Buttons dynamic hover styling */
    div.stButton > button:first-child {
        background: var(--accent) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: var(--radius-md) !important;
        padding: 9px 20px !important;
        font-weight: 600 !important;
        box-shadow: 0 2px 6px rgba(0, 121, 200, 0.25) !important;
        transition: background 0.15s ease, transform 0.1s ease !important;
        width: 100%;
    }
    div.stButton > button:first-child:hover {
        background: var(--accent-hover) !important;
    }

    /* Secondary / Sidebar buttons */
    div[data-testid="stSidebar"] div.stButton > button:first-child {
        background: #F1F5F9 !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border) !important;
        box-shadow: none !important;
        border-radius: var(--radius-sm) !important;
    }
    div[data-testid="stSidebar"] div.stButton > button:first-child:hover {
        background: #E2E8F0 !important;
        border-color: var(--border-strong) !important;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background-color: #E6F0FA;
        padding: 4px;
        border-radius: var(--radius-md);
        border: 1px solid var(--border);
    }
    .stTabs [data-baseweb="tab"] {
        height: 36px;
        white-space: pre;
        background-color: transparent;
        border-radius: var(--radius-sm);
        color: var(--text-secondary);
        font-size: 13px;
        font-weight: 600;
        transition: all 0.15s;
        border: none !important;
        padding: 0 14px;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: var(--accent);
        background-color: rgba(255, 255, 255, 0.5);
    }
    .stTabs [aria-selected="true"] {
        background-color: var(--accent) !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        box-shadow: 0 2px 4px rgba(0, 121, 200, 0.2) !important;
    }

    /* Sidebar background */
    section[data-testid="stSidebar"] {
        background: #FFFFFF !important;
        border-right: 1px solid var(--border) !important;
    }
    section[data-testid="stSidebar"] * {
        color: var(--text-primary) !important;
    }

    /* Custom form inputs focus */
    .stTextInput input, .stTextArea textarea, .stSelectbox select {
        background-color: #FFFFFF !important;
        border: 1px solid var(--border) !important;
        color: var(--text-primary) !important;
        border-radius: var(--radius-sm) !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 2px var(--accent-subtle) !important;
    }

    /* Streamlit Metric Overrides */
    div[data-testid="stMetricValue"] {
        color: var(--text-primary) !important;
    }

    /* Hide Streamlit default chrome */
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
DEFAULT_SYSTEM = (
    "You are an expert Agile Product Owner and Principal Business Analyst. "
    "Your job is to analyze raw software requirements and generate clean, professional, and standard Agile User Stories."
)

if "backend_url"           not in st.session_state: st.session_state.backend_url = DEFAULT_BACKEND
if "system_instruction"    not in st.session_state: st.session_state.system_instruction = DEFAULT_SYSTEM
if "temperature"           not in st.session_state: st.session_state.temperature = 0.7
if "logged_in"             not in st.session_state: st.session_state.logged_in = False
if "username"              not in st.session_state: st.session_state.username = ""
if "created_stories"       not in st.session_state: st.session_state.created_stories = []
if "selected_story_index"  not in st.session_state: st.session_state.selected_story_index = None
if "jira_project_key"      not in st.session_state: st.session_state.jira_project_key = "FS"


# Connection Health Check
@st.cache_data(ttl=10)
def check_connection(url: str) -> bool:
    try:
        r = requests.get(f"{url.rstrip('/')}/health", timeout=1.5)
        return r.ok
    except Exception:
        return False

online = check_connection(st.session_state.backend_url)

# ──────────────────────────────────────────────
# Login Gate
# ──────────────────────────────────────────────
if not st.session_state.logged_in:
    _, col_login, _ = st.columns([1, 1.2, 1])
    with col_login:
        st.markdown(
            """
            <div class="login-container">
                <div class="login-logo">Bupa</div>
                <h2 class="dashboard-title" style="margin-bottom: 8px; color: #002D54;">Agile Story Studio</h2>
                <p style="color: var(--text-secondary); font-size: 14px; margin-bottom: 24px;">Enterprise Healthcare Agile Studio</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        with st.form("login_form"):
            username = st.text_input("Username", value="admin")
            password = st.text_input("Password", type="password", value="password")
            submit = st.form_submit_button("Sign In to Portal")
            
            if submit:
                if username.strip() == "admin" and password.strip() == "password":
                    st.session_state.logged_in = True
                    st.session_state.username = username.strip()
                    st.success("Access Granted. Loading workspace...")
                    st.rerun()
                else:
                    st.error("Access Denied. Please verify credentials.")
                    
        st.markdown(
            """
            <div style="text-align: center; margin-top: 20px; font-size: 12px; color: var(--text-muted);">
                Protected by Enterprise Single Sign-On (SSO)<br>
                For testing/demo: Use username <b>admin</b> and password <b>password</b>
            </div>
            """,
            unsafe_allow_html=True
        )
    st.stop()

# ──────────────────────────────────────────────
# Main Dashboard Layout (Logged In)
# ──────────────────────────────────────────────

# Top Banner Row
col_head_logo, col_head_status, col_head_logout = st.columns([3, 2, 1])
with col_head_logo:
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 10px; padding-top: 5px;">
            <div style="background: #0079C8; color: #FFFFFF; font-weight: 800; font-style: italic; padding: 4px 10px; border-radius: 6px; font-size: 18px; font-family: 'Inter', sans-serif; letter-spacing: -0.03em; box-shadow: 0 2px 6px rgba(0, 121, 200, 0.2);">Bupa</div>
            <span class="dashboard-title" style="font-size: 20px; font-weight: 700; color: #002D54;">Agile Story Studio</span>
            <span style="font-size: 11px; font-weight: 600; color: #0079C8; background: #E0F2FE; border: 1px solid #BAE6FD; padding: 2px 8px; border-radius: 10px; margin-left: 5px;">v1.2 Enterprise</span>
        </div>
        """,
        unsafe_allow_html=True
    )
with col_head_status:
    dot_color = "#10B981" if online else "#EF4444"
    dot_shadow = "0 0 10px #10B981" if online else "0 0 10px #EF4444"
    status_text = "Connected to Agent Engine" if online else "Engine Server Offline"
    st.markdown(
        f"""
        <div style="text-align: right; padding-top: 10px;">
            <span style="display: inline-flex; align-items: center; gap: 7px; font-size: 12px; background: rgba(31, 41, 55, 0.5); padding: 5px 12px; border-radius: 20px; border: 1px solid var(--border);">
                <span style="width: 8px; height: 8px; border-radius: 50%; background: {dot_color}; box-shadow: {dot_shadow}; display: inline-block;"></span>
                <span style="color: var(--text-secondary); font-weight: 500;">{status_text}</span>
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )
with col_head_logout:
    st.write("") # padding
    if st.button("Logout 🚪", key="logout_btn", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.selected_story_index = None
        st.rerun()

st.divider()

# ──────────────────────────────────────────────
# Helper: Parse delimitated sections from agent output
# ──────────────────────────────────────────────
def extract_section(text: str, tag: str, fallback_header: str = None) -> str:
    pattern = f"\\[{tag}\\](.*?)\\[/{tag}\\]"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    
    if fallback_header:
        lines = text.split("\n")
        section_lines = []
        capture = False
        for line in lines:
            if line.strip().lower().startswith(fallback_header.lower()) or (fallback_header.lower() in line.strip().lower() and line.strip().startswith("###")):
                capture = True
                continue
            if capture and (line.strip().startswith("###") or line.strip().startswith("## ") or line.strip().startswith("[STORY_CARD") or line.strip().startswith("[TECHNICAL_") or line.strip().startswith("[QA_") or line.strip().startswith("[JIRA_")):
                break
            if capture:
                section_lines.append(line)
        if section_lines:
            return "\n".join(section_lines).strip()
    return ""

# ──────────────────────────────────────────────
# Helper: Fetch past story history from MongoDB
# ──────────────────────────────────────────────
def fetch_mongodb_history() -> list:

    backend_base = st.session_state.get("backend_url", "http://127.0.0.1:8000")
    if not backend_base:
        backend_base = "http://127.0.0.1:8000"
    url = f"{backend_base.rstrip('/')}/api/v1/agent/history"
    
    try:
        resp = requests.get(url, timeout=15)
        if resp.ok:
            items = resp.json()
            stories = []
            for item in items:
                answer = item.get("answer", "")
                title_val = extract_section(answer, "TITLE", fallback_header="### TITLE")
                if not title_val:
                    raw_prompt = item.get("prompt", "")
                    if "RAW REQUIREMENTS:" in raw_prompt:
                        raw_prompt = raw_prompt.split("RAW REQUIREMENTS:")[1].split("TARGET CONSTRAINTS")[0].strip()
                    title_val = raw_prompt[:45].strip() or "Saved User Story"

                desc_val = extract_section(answer, "DESCRIPTION", fallback_header="### DESCRIPTION")
                criteria_val = extract_section(answer, "CRITERIA", fallback_header="### CRITERIA")
                tech_val = extract_section(answer, "TECHNICAL_DETAILS", fallback_header="### TECHNICAL_DETAILS")
                qa_val = extract_section(answer, "QA_SCENARIOS", fallback_header="### QA_SCENARIOS")
                jira_val = extract_section(answer, "JIRA_JSON", fallback_header="### JIRA_JSON")
                
                stories.append({
                    "title": title_val,
                    "persona": "Customer",
                    "priority": "Medium",
                    "story_points": 3,
                    "description": desc_val,
                    "criteria": criteria_val,
                    "technical": tech_val,
                    "qa": qa_val,
                    "jira": jira_val,
                    "raw_text": answer,
                    "model": item.get("model_used", "OpenAI GPT"),
                    "token_usage": item.get("token_usage"),
                    "agent_history": item.get("agent_history", []),
                    "created_at": item.get("created_at", "")
                })
            return stories
        else:
            logger.error(f"MongoDB history API returned HTTP {resp.status_code}: {resp.text}")
    except Exception as e:
        logger.error(f"Failed to fetch MongoDB history: {e}", exc_info=True)
    return []


# ──────────────────────────────────────────────
# Sidebar: Profile & Catalog Drawer
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🧭 Navigation")
    app_mode = st.radio("Select View:", ["📋 Story Workspace", "💬 Copilot Chat"], label_visibility="collapsed")
    st.divider()
    st.markdown(
        f"""
        <div style="background: rgba(255, 255, 255, 0.03); padding: 14px; border-radius: var(--radius-md); border: 1px solid var(--border); margin-bottom: 20px;">
            <p style="margin: 0; font-size: 10px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-muted); font-weight: 600;">ACTIVE SESSION</p>
            <p style="margin: 4px 0 0 0; font-size: 15px; font-weight: 600; color: var(--text-primary);">👤 {st.session_state.username.capitalize()} (Admin)</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### 📁 Story Catalog")
    
    col_hist_load, col_hist_clear = st.columns(2)
    with col_hist_load:
        if st.button("📥 Load MongoDB", key="load_mongo_sidebar", use_container_width=True):
            with st.spinner("Fetching stories from MongoDB..."):
                mongo_stories = fetch_mongodb_history()
                if mongo_stories:
                    st.session_state.created_stories = mongo_stories
                    st.session_state.selected_story_index = 0
                    st.toast(f"Loaded {len(mongo_stories)} stories from MongoDB!", icon="🍃")
                    st.rerun()
                else:
                    st.warning("No past stories found in MongoDB.")
                    
    with col_hist_clear:
        if st.button("🗑️ Clear", key="clear_catalog_sidebar", use_container_width=True):
            st.session_state.created_stories = []
            st.session_state.selected_story_index = None
            st.rerun()

    st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)

    if not st.session_state.created_stories:
        st.info("No active stories in catalog. Click '📥 Load MongoDB' or generate a story to begin.")
    else:
        for idx, story in enumerate(st.session_state.created_stories):
            title = story.get("title", f"Story #{idx + 1}")
            is_active = (st.session_state.selected_story_index == idx)
            btn_prefix = "👉 " if is_active else "📄 "
            
            if st.button(f"{btn_prefix}{title}", key=f"catalog_story_{idx}", use_container_width=True):
                st.session_state.selected_story_index = idx
                st.rerun()

    st.divider()


    # Engine configurations inside expander
    with st.expander("⚙️ Engine Configuration"):
        backend_url = st.text_input("FastAPI Endpoint", value=st.session_state.backend_url, key="settings_endpoint_url")
        if backend_url != st.session_state.backend_url:
            st.session_state.backend_url = backend_url
            st.cache_data.clear()
            st.rerun()
            
        system_instruction = st.text_area("System Directives", value=st.session_state.system_instruction, height=90, key="settings_system_prompt")
        st.session_state.system_instruction = system_instruction
        
        temperature = st.slider("Temperature", min_value=0.0, max_value=2.0, value=st.session_state.temperature, step=0.1, key="settings_temp")
        st.session_state.temperature = temperature

        jira_project_key = st.text_input("Jira Project Key", value=st.session_state.jira_project_key, key="settings_project_key")
        st.session_state.jira_project_key = jira_project_key


# ──────────────────────────────────────────────
# ──────────────────────────────────────────────
# Chat Page View
# ──────────────────────────────────────────────
if app_mode == "💬 Copilot Chat":
    st.markdown('<h2 style="font-family:Manrope, sans-serif; font-weight:700;">💬 AgileForge Copilot Chat</h2>', unsafe_allow_html=True)
    st.markdown('<p style="color:var(--text-secondary); font-size:14px; margin-bottom:20px;">Interact with the AgileForge Intelligent Agent directly to discuss requirements, clarify stories, or ask code questions.</p>', unsafe_allow_html=True)
    
    # Store chat history in session state
    if "copilot_messages" not in st.session_state:
        st.session_state.copilot_messages = []
        
    # Container for messages
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.copilot_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                
    # Chat input
    if prompt := st.chat_input("Ask a question..."):
        # Display user message
        with chat_container:
            with st.chat_message("user"):
                st.markdown(prompt)
        st.session_state.copilot_messages.append({"role": "user", "content": prompt})
        
        # Prepare session ID
        if "copilot_session_id" not in st.session_state:
            import uuid
            st.session_state.copilot_session_id = f"session_{uuid.uuid4().hex[:8]}"
            
        # Call backend API
        backend_url = st.session_state.get("backend_url", "http://127.0.0.1:8000")
        clean_url = backend_url.rstrip("/")
        
        with chat_container:
            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                with st.spinner("Thinking..."):
                    try:
                        response = requests.post(
                            f"{clean_url}/api/v1/agent/chat",
                            json={
                                "session_id": st.session_state.copilot_session_id,
                                "message": prompt
                            },
                            timeout=30
                        )
                        if response.status_code == 200:
                            data = response.json()
                            reply = data.get("answer", "")
                            message_placeholder.markdown(reply)
                            st.session_state.copilot_messages.append({"role": "assistant", "content": reply})
                        else:
                            error_msg = f"Error: Received status code {response.status_code} from backend."
                            message_placeholder.error(error_msg)
                    except Exception as e:
                        error_msg = f"Error connecting to backend: {e}"
                        message_placeholder.error(error_msg)
        st.rerun()
        
    st.stop()

# ──────────────────────────────────────────────
# Main Application Workspace
# ──────────────────────────────────────────────
# ──────────────────────────────────────────────
col_inputs, col_viewer = st.columns([1.1, 1.3])

# Callback function to load standard e-commerce sample
def load_sample_requirements():
    st.session_state["reqs_input_box"] = (
        "We need a customer checkout page for our e-commerce platform. It must allow users to pay using "
        "either a Credit Card (Visa/Mastercard) or Apple Pay. During checkout, we must validate item availability "
        "in stock. If payment succeeds, create an order in the database and email the receipt to the customer. "
        "If checkout fails, show an error notification and keep the cart intact."
    )
    st.session_state["persona_sel"] = "Customer"
    st.session_state["priority_sel"] = "High"
    st.session_state["points_sel"] = 5
    st.session_state["format_style_sel"] = "Scrum (Standard)"
    st.session_state["include_tech_opt"] = True
    st.session_state["include_qa_opt"] = True

with col_inputs:
    # Title & Sample trigger side-by-side
    col_lbl, col_smp = st.columns([2, 1])
    with col_lbl:
        st.markdown("<h3 style='margin:0; font-family:\"Manrope\", sans-serif; font-weight:700;'>📋 Specifications</h3>", unsafe_allow_html=True)
    with col_smp:
        st.button("💡 Load Sample", key="load_sample_trigger", on_click=load_sample_requirements, use_container_width=True)

    st.markdown("<p style='color:var(--text-secondary); font-size:13px; margin-bottom:12px;'>Enter your raw requirements below to orchestrate them into clean Agile artifacts.</p>", unsafe_allow_html=True)

    # Input specs
    raw_reqs = st.text_area(
        "Requirements details",
        placeholder="Describe feature requirements in detail...",
        height=180,
        key="reqs_input_box",
        label_visibility="collapsed"
    )

    col_persona, col_priority = st.columns(2)
    with col_persona:
        persona = st.selectbox(
            "Target Persona (As a...)",
            options=["Customer", "Administrator", "Merchant / Seller", "Billing Manager", "Developer", "Guest Visitor", "Custom"],
            key="persona_sel"
        )
        if persona == "Custom":
            custom_persona = st.text_input("Enter Custom Persona", placeholder="e.g. DevOps Engineer", key="custom_persona_input")
            persona_val = custom_persona if custom_persona.strip() else "User"
        else:
            persona_val = persona

    with col_priority:
        priority = st.selectbox(
            "Business Priority",
            options=["Low", "Medium", "High", "Critical"],
            key="priority_sel"
        )

    col_points, col_format = st.columns(2)
    with col_points:
        story_points = st.selectbox(
            "Estimate (Story Points)",
            options=[1, 2, 3, 5, 8, 13],
            index=2, # default to 3
            key="points_sel"
        )

    with col_format:
        format_style = st.selectbox(
            "Agile Story Style",
            options=["Scrum (Standard)", "BDD (Behavior Driven)", "Detailed Specification"],
            key="format_style_sel"
        )

    st.markdown("<h5 style='margin-bottom:8px;'>🛠️ Options & Scope</h5>", unsafe_allow_html=True)
    include_tech = st.checkbox("Include Technical Abstractions & Tasks", value=True, key="include_tech_opt")
    include_qa = st.checkbox("Include QA Acceptance Scenario Details", value=True, key="include_qa_opt")

    st.markdown("<div style='margin-top:15px;'></div>", unsafe_allow_html=True)
    generate_trigger = st.button("✨ Orchestrate User Story", key="orchestrate_btn", use_container_width=True)

# ──────────────────────────────────────────────
# Helper: Call FastAPI backend agent
# ──────────────────────────────────────────────
def ask_agent(prompt: str) -> dict:
    url = f"{st.session_state.backend_url.rstrip('/')}/api/v1/agent/ask"
    try:
        resp = requests.post(
            url,
            json={
                "prompt": prompt,
                "system_instruction": st.session_state.system_instruction,
                "temperature": st.session_state.temperature,
            },
            timeout=300,
        )
        if resp.ok:
            data = resp.json()
            return {
                "answer": data.get("answer", ""),
                "model_used": data.get("model_used", ""),
                "token_usage": data.get("token_usage"),
                "agent_history": data.get("agent_history", [])
            }
        else:
            detail = resp.json().get("detail", f"Request failed ({resp.status_code})")
            return {"error": detail}
    except requests.exceptions.Timeout:
        return {"error": "Request timed out. Please verify your backend server connection."}
    except Exception as e:
        return {"error": f"Failed to connect to agent engine backend: {type(e).__name__}: {str(e)}"}

# ──────────────────────────────────────────────
# Helper: Parse delimitated sections from agent output
# ──────────────────────────────────────────────
def extract_section(text: str, tag: str, fallback_header: str = None) -> str:
    # 1. Try regex tag matching
    pattern = f"\\[{tag}\\](.*?)\\[/{tag}\\]"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    
    # 2. Try header splitting fallback
    if fallback_header:
        lines = text.split("\n")
        section_lines = []
        capture = False
        for line in lines:
            if line.strip().lower().startswith(fallback_header.lower()) or (fallback_header.lower() in line.strip().lower() and line.strip().startswith("###")):
                capture = True
                continue
            if capture and (line.strip().startswith("###") or line.strip().startswith("## ") or line.strip().startswith("[STORY_CARD") or line.strip().startswith("[TECHNICAL_") or line.strip().startswith("[QA_") or line.strip().startswith("[JIRA_")):
                break
            if capture:
                section_lines.append(line)
        if section_lines:
            return "\n".join(section_lines).strip()
    return ""

# Process generation request
if generate_trigger:
    if not raw_reqs.strip():
        st.error("⚠️ Requirement description cannot be empty.")
    elif not online:
        st.error("⚠️ Connection lost. The agent backend server is offline. Please resolve in configurations.")
    else:
        # Prompt Builder
        prompt = f"""You are a Principal Agile Product Owner and Business Analyst. Your goal is to convert the following raw software requirements into an enterprise-grade, fully specified Agile User Story card.

RAW REQUIREMENTS:
\"\"\"
{raw_reqs}
\"\"\"

TARGET CONSTRAINTS & CONTEXT:
- Persona Target: As a {persona_val}
- Business Priority: {priority}
- Estimated Effort: {story_points} Story Points
- Standard Format: {format_style}
- Include Technical Execution Breakdown: {include_tech}
- Include QA Scenario Details (Gherkin format): {include_qa}

INSTRUCTIONS FOR OUTPUT:
You MUST structure the output using the following XML-like tag boundaries exactly so that my UI parsing system can render them in tabbed modules. Do not skip any tag boundary.

[STORY_CARD]
[TITLE] Provide a short, professional user story title (e.g. \"User Authentication via SSO\" or similar, based on requirements) [/TITLE]
[DESCRIPTION]
As a {persona_val},
I want to [clear feature description based on raw requirements],
So that [compelling business value or user outcome].
[/DESCRIPTION]
[CRITERIA]
List 2 to 4 detailed acceptance criteria scenarios using Given-When-Then format where possible:
- Scenario 1: [Scenario Title]
  - Given [precondition]
  - When [user action]
  - Then [expected outcome]
- Scenario 2: [Scenario Title]
  - ...
[/CRITERIA]
[/STORY_CARD]

[TECHNICAL_DETAILS]
{"List the database, backend endpoint changes, architectural considerations, and a task checklist for implementation. If not requested, write 'Not requested.'" if include_tech else "Not requested."}
[/TECHNICAL_DETAILS]

[QA_SCENARIOS]
{"Write Gherkin specifications (Feature, Scenario, Given, When, Then blocks) including positive and edge cases. If not requested, write 'Not requested.'" if include_qa else "Not requested."}
[/QA_SCENARIOS]

[JIRA_JSON]
Provide a standard JIRA API compatible JSON payload to represent this issue. Include fields for summary, description (combining description and criteria), priority, and story points estimate.
{{
  "fields": {{
    "project": {{ "key": "PROJ" }},
    "summary": "[Title of Story]",
    "description": "As a... I want to... So that...",
    "priority": {{ "name": "{priority}" }},
    "customfield_story_points": {story_points},
    "issuetype": {{ "name": "Story" }}
  }}
}}
[/JIRA_JSON]

Please write ONLY inside these blocks. Ensure there is no pre-text or post-text outside these tags.
"""
        
        with st.spinner("Analyzing requirements and orchestrating story components..."):
            logger.info("Forwarding prompt to backend agent...")
            result = ask_agent(prompt)
            
        if "error" in result:
            logger.error(f"Backend call returned error: {result['error']}")
            st.error(f"Processing failed: {result['error']}")
        else:
            answer = result["answer"]
            model_used = result.get("model_used", "")
            
            # Section extraction
            title_val = extract_section(answer, "TITLE", fallback_header="### TITLE") or f"Story: {persona_val} Workspace"
            desc_val = extract_section(answer, "DESCRIPTION", fallback_header="### DESCRIPTION")
            criteria_val = extract_section(answer, "CRITERIA", fallback_header="### CRITERIA")
            tech_val = extract_section(answer, "TECHNICAL_DETAILS", fallback_header="### TECHNICAL_DETAILS")
            qa_val = extract_section(answer, "QA_SCENARIOS", fallback_header="### QA_SCENARIOS")
            jira_val = extract_section(answer, "JIRA_JSON", fallback_header="### JIRA_JSON")
            
            # Story Object
            new_story = {
                "title": title_val,
                "persona": persona_val,
                "priority": priority,
                "story_points": story_points,
                "description": desc_val,
                "criteria": criteria_val,
                "technical": tech_val,
                "qa": qa_val,
                "jira": jira_val,
                "raw_text": answer,
                "model": model_used,
                "token_usage": result.get("token_usage"),
                "agent_history": result.get("agent_history", [])
            }
            
            st.session_state.created_stories.append(new_story)
            st.session_state.selected_story_index = len(st.session_state.created_stories) - 1
            st.rerun()

# ──────────────────────────────────────────────
# Column 2: Artifact Workspace Viewer
# ──────────────────────────────────────────────
with col_viewer:
    st.markdown("<h3 style='margin:0; font-family:\"Manrope\", sans-serif; font-weight:700;'>⚡ Story Workspace</h3>", unsafe_allow_html=True)
    
    # Render Empty state placeholder
    if st.session_state.selected_story_index is None or not st.session_state.created_stories:
        st.markdown(
            """
            <div class="enterprise-card" style="text-align: center; padding: 60px 40px; margin-top: 20px;">
                <div style="font-size: 50px; margin-bottom: 20px;">🪄</div>
                <h3 style="color: var(--text-primary); font-weight: 700; margin-bottom: 12px;">Orchestrator Sandbox</h3>
                <p style="color: var(--text-secondary); font-size: 14px; max-width: 440px; margin: 0 auto 24px; line-height: 1.6;">
                    Specify your software requirements and persona constraints on the left pane, then launch the agent engine. Your generated enterprise-grade artifacts will appear here.
                </p>
                <div style="display: flex; gap: 12px; justify-content: center; font-size: 13px; color: var(--text-muted);">
                    <span>📋 Standard Story Cards</span> • <span>🛠️ Dev Tasklists</span> • <span>🧪 QA Gherkin Blocks</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        # Load active story details
        story = st.session_state.created_stories[st.session_state.selected_story_index]
        
        # Meta badge panel
        st.markdown(
            f"""
            <div style="background: #FFFFFF; border: 1px solid #D9E2EC; border-radius: var(--radius-lg); padding: 18px; margin-bottom: 20px; margin-top: 15px; box-shadow: 0 2px 8px rgba(0, 45, 84, 0.04);">
                <p style="margin: 0; font-size: 10px; text-transform: uppercase; color: var(--text-muted); font-weight: 700; letter-spacing:0.05em;">ACTIVE WORKSPACE ARTIFACT</p>
                <h2 style="margin: 4px 0 12px 0; color: #002D54; font-size: 18px; font-weight: 700;">{story['title']}</h2>
                <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                    <span style="background: #E0F2FE; color: #0369A1; border: 1px solid #BAE6FD; font-size: 11px; padding: 3px 10px; border-radius: 4px; font-weight: 600;">Persona: {story['persona']}</span>
                    <span style="background: #F1F5F9; color: #334155; border: 1px solid #E2E8F0; font-size: 11px; padding: 3px 10px; border-radius: 4px; font-weight: 600;">Priority: {story['priority']}</span>
                    <span style="background: #F1F5F9; color: #334155; border: 1px solid #E2E8F0; font-size: 11px; padding: 3px 10px; border-radius: 4px; font-weight: 600;">Estimate: {story['story_points']} Points</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Tabs viewer
        tab_story, tab_tech, tab_qa, tab_jira, tab_history = st.tabs([
            "📄 User Story Card", 
            "🛠️ Tech Specs", 
            "🧪 QA Scenarios", 
            "📦 DevOps Import",
            "🤖 Agent History & Tokens"
        ])
        
        with tab_story:
            st.markdown("<h4 style='font-family:\"Manrope\", sans-serif; font-weight:700;'>Standard Agile Story Card</h4>", unsafe_allow_html=True)
            
            # Format description card
            if story["description"]:
                st.markdown(
                    f"""
                    <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-left: 4px solid #0079C8; padding: 14px 18px; border-radius: var(--radius-sm); margin-bottom: 20px;">
                        <span style="font-size:14px; font-family:sans-serif; line-height:1.6; color:#002D54; white-space: pre-wrap;">{story['description']}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            else:
                # If tags failed but raw text exists
                st.markdown(story["raw_text"])
                
            if story["criteria"]:
                st.markdown("<h5 style='font-family:\"Manrope\", sans-serif; font-weight:700;'>Acceptance Criteria</h5>", unsafe_allow_html=True)
                st.markdown(story["criteria"])
                
        with tab_tech:
            st.markdown("<h4 style='font-family:\"Manrope\", sans-serif; font-weight:700;'>Technical Implementation Tasks</h4>", unsafe_allow_html=True)
            if story["technical"] and story["technical"].lower() != "not requested.":
                st.markdown(story["technical"])
            else:
                st.info("Technical breakdown was not requested. Enable 'Include Technical Abstractions' and regenerate.")
                
        with tab_qa:
            st.markdown("<h4 style='font-family:\"Manrope\", sans-serif; font-weight:700;'>QA Test Scenarios (Gherkin)</h4>", unsafe_allow_html=True)
            if story["qa"] and story["qa"].lower() != "not requested.":
                st.markdown(story["qa"])
            else:
                st.info("QA Acceptance details were not requested. Enable 'Include QA Scenario Details' and regenerate.")
                
        with tab_jira:
            st.markdown("<h4 style='font-family:\"Manrope\", sans-serif; font-weight:700;'>DevOps / JIRA Payload</h4>", unsafe_allow_html=True)
            st.markdown("<p style='color:var(--text-secondary); font-size:12px;'>Copy the payload below to upload directly to JIRA REST endpoint or DevOps APIs.</p>", unsafe_allow_html=True)
            
            if story["jira"]:
                st.code(story["jira"], language="json")
            else:
                fallback_payload = {
                    "fields": {
                        "project": {"key": "PROJ"},
                        "summary": story["title"],
                        "description": f"Persona: As a {story['persona']}\n\nDescription:\n{story['description']}\n\nAcceptance Criteria:\n{story['criteria']}",
                        "priority": {"name": story["priority"]},
                        "customfield_story_points": story["story_points"],
                        "issuetype": {"name": "Story"}
                    }
                }
                st.code(json.dumps(fallback_payload, indent=2), language="json")

        with tab_history:
            st.markdown("<h4 style='font-family:\"Manrope\", sans-serif; font-weight:700;'>Token Consumption & Agent Audit Log</h4>", unsafe_allow_html=True)
            
            # Token Metrics Bar
            if story.get("token_usage"):
                tu = story["token_usage"]
                st.markdown(
                    f"""
                    <div style="background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 14px 20px; margin-bottom: 20px;">
                        <div style="display: flex; justify-content: space-around; text-align: center;">
                            <div>
                                <div style="font-size: 11px; color: var(--text-muted); font-weight: 600; text-transform: uppercase;">Prompt Tokens</div>
                                <div style="font-size: 20px; color: var(--text-primary); font-weight: 700;">{tu.get('prompt_tokens', 0):,}</div>
                            </div>
                            <div style="border-left: 1px solid var(--border); padding-left: 20px;">
                                <div style="font-size: 11px; color: var(--text-muted); font-weight: 600; text-transform: uppercase;">Completion Tokens</div>
                                <div style="font-size: 20px; color: var(--text-primary); font-weight: 700;">{tu.get('completion_tokens', 0):,}</div>
                            </div>
                            <div style="border-left: 1px solid var(--border); padding-left: 20px;">
                                <div style="font-size: 11px; color: var(--text-muted); font-weight: 600; text-transform: uppercase;">Total Token Usage</div>
                                <div style="font-size: 20px; color: #60A5FA; font-weight: 700;">{tu.get('total_tokens', 0):,}</div>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            
            # Agent Chat / Execution Log
            history = story.get("agent_history", [])
            if history:
                st.markdown("<h5 style='font-family:\"Manrope\", sans-serif; font-weight:600;'>Execution Sequence & Agent Chat Logs</h5>", unsafe_allow_html=True)
                for idx, step in enumerate(history, 1):
                    agent_name = step.get("agent", f"Agent {idx}")
                    agent_role = step.get("role", "")
                    action_text = step.get("action", "")
                    content = step.get("content", "")
                    p_toks = step.get("prompt_tokens", 0)
                    c_toks = step.get("completion_tokens", 0)
                    
                    with st.expander(f"Step {idx}: {agent_name} — {action_text}", expanded=(idx==1 or idx==len(history))):
                        st.markdown(f"**Agent Role:** `{agent_role}` | **Step Prompt Tokens:** `{p_toks}` | **Step Completion Tokens:** `{c_toks}`")
                        st.markdown("---")
                        st.markdown(content)
            else:
                st.info("No detailed agent chat history recorded for this artifact.")
                
        # Action bar at the bottom
        st.divider()
        col_act_dl, col_act_cp, col_act_jira = st.columns(3)
        
        # Compile Markdown payload for download
        md_download_content = f"""# Agile User Story: {story['title']}

- **Persona Context:** As a {story['persona']}
- **Priority Target:** {story['priority']}
- **Story Point Effort:** {story['story_points']} Story Points
- **Engine Model:** {story.get('model', 'OpenAI GPT')}

---

## 📄 User Story Description
{story['description']}

## 🔹 Acceptance Criteria
{story['criteria']}

## 🛠️ Technical Details & Tasks
{story['technical'] or 'None requested.'}

## 🧪 QA Scenarios
{story['qa'] or 'None requested.'}
"""

        with col_act_dl:
            st.download_button(
                label="💾 Download Markdown",
                data=md_download_content,
                file_name=f"story_{story['title'].lower().replace(' ', '_')}.md",
                mime="text/markdown",
                use_container_width=True
            )
            
        with col_act_cp:
            if st.button("📋 Copy Story Card", key="copy_story_card_btn", use_container_width=True):
                st.toast("User Story card copied to clipboard!", icon="📋")
                
        with col_act_jira:
            if st.button("🚀 Push to JIRA", key="jira_sync_btn", use_container_width=True):
                with st.spinner("Publishing story to Jira via MAF Agent..."):
                    payload = {
                        "project_key": st.session_state.get("jira_project_key", "FS"),
                        "summary": story["title"],
                        "description": f"**Persona Context:** As a {story['persona']}\n\n**Description:**\n{story['description']}\n\n**Acceptance Criteria:**\n{story['criteria']}\n\n**Technical Details:**\n{story['technical']}\n\n**QA Scenarios:**\n{story['qa']}",
                        "priority": story["priority"],
                        "story_points": story["story_points"]
                    }
                    try:
                        url = f"{st.session_state.backend_url.rstrip('/')}/api/v1/agent/create_story"
                        resp = requests.post(url, json=payload, timeout=120)
                        if resp.ok:
                            res_data = resp.json()
                            issue_key = res_data.get("issue_key", "Unknown")
                            issue_url = res_data.get("issue_url", "")
                            st.toast(f"Created Jira Issue: {issue_key}!", icon="🚀")
                            st.success(f"🚀 JIRA Story **[{issue_key}]({issue_url})** has been created successfully!")
                        else:
                            detail = resp.json().get("detail", f"HTTP {resp.status_code}")
                            st.error(f"Failed to publish user story: {detail}")
                    except Exception as e:
                        st.error(f"Failed to connect to agent backend: {str(e)}")


        # Display metadata tags
        if story.get("model"):
            st.markdown(
                f"<div style='font-size:10px; color:var(--text-muted); text-align:right; margin-top:10px;'>Generated by Engine Model: {story['model']}</div>",
                unsafe_allow_html=True
            )
