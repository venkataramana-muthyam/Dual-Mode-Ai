import streamlit as st

st.markdown("""
<style>
/* Hide header menu */
#MainMenu {visibility: hidden;}
header {visibility: hidden;}
footer {visibility: hidden;}

/* Hide the bottom right profile + Hosted button */
div[data-testid="stToolbar"] {display: none !important;}
div[data-testid="stDecoration"] {display: none !important;}
div[data-testid="stStatusWidget"] {display: none !important;}
.viewerBadge_container__1QSob {display: none !important;}
.viewerBadge_link__1S137 {display: none !important;}
div[class*="viewerBadge"] {display: none !important;}
a[href*="streamlit.io"] {display: none !important;}
.stAppDeployButton {display: none !important;}
button[kind="headerNoPadding"] {display: none !important;}
</style>
""", unsafe_allow_html=True)
import uuid
import os
import pandas as pd
from dotenv import load_dotenv

from src.chat_engine import stream_chat_response
from src.transcriber import transcribe_audio, extract_text_from_document
from src.extractor import extract_summary_and_tasks
from utils.audio_processor import split_audio
from utils.rag_engine import create_knowledge_base, query_knowledge_base
from utils.database import save_session, load_session, list_sessions, delete_session

load_dotenv()

st.set_page_config(page_title="Dual-Mode AI", page_icon="🤖", layout="wide", initial_sidebar_state="expanded")

# --- Beautiful Custom CSS (Theme Setup) ---
if "theme" not in st.session_state:
    st.session_state.theme = "Dark"

if st.session_state.theme == "Dark":
    app_bg = "#0B1020"
    sidebar_bg = "#11182B"
    panel_bg = "#151F35"
    text_color = "#E8EEFF"
    muted_color = "#9AA8C7"
    border_color = "rgba(148, 163, 184, 0.18)"
    input_bg = "#121B30"
    user_bubble = "#263B68"
    assistant_bubble = "#151F35"
    code_bg = "#1E1E1E"
else:
    app_bg = "#F4F7FC"
    sidebar_bg = "#FFFFFF"
    panel_bg = "#FFFFFF"
    text_color = "#18233B"
    muted_color = "#64748B"
    border_color = "rgba(100, 116, 139, 0.20)"
    input_bg = "#FFFFFF"
    user_bubble = "#E4EDFF"
    assistant_bubble = "#FFFFFF"
    code_bg = "#F0F2F6"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {{
    --app-bg: {app_bg};
    --sidebar-bg: {sidebar_bg};
    --panel-bg: {panel_bg};
    --text: {text_color};
    --muted: {muted_color};
    --border: {border_color};
    --input-bg: {input_bg};
    --user-bubble: {user_bubble};
    --assistant-bubble: {assistant_bubble};
    --code-bg: {code_bg};
    --accent: #8B5CF6;
    --accent-2: #4F8CFF;
}}

html, body, [class*="css"], button, input, textarea {{
    font-family: 'Inter', sans-serif !important;
}}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {{
    background: var(--app-bg) !important;
    color: var(--text) !important;
}}

[data-testid="stHeader"] {{ background: transparent !important; }}

header, footer, #MainMenu, .stDeployButton {{
    visibility: hidden;
    display: none;
}}

.block-container {{
    max-width: 1200px;
    padding-top: 2.2rem;
    padding-bottom: 6rem;
}}

.stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp label, .stApp span, .stApp li {{
    color: var(--text);
}}

.stCaption, [data-testid="stCaptionContainer"] {{ color: var(--muted) !important; }}

/* Sidebar */
section[data-testid="stSidebar"] {{
    background: var(--sidebar-bg) !important;
    border-right: 1px solid var(--border);
}}

section[data-testid="stSidebar"] > div {{
    background: transparent !important;
    padding: 1.35rem 1rem 1rem;
}}

section[data-testid="stSidebar"] h1 {{
    font-size: 1.65rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.7px;
}}

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{ color: var(--muted) !important; }}
section[data-testid="stSidebar"] hr {{ border-color: var(--border) !important; margin: 1.2rem 0; }}

/* Radio controls */
.stRadio [role="radiogroup"] {{ gap: 0.65rem; }}
.stRadio label {{ color: var(--text) !important; }}

/* Buttons */
.stButton > button, .stDownloadButton > button {{
    min-height: 2.65rem;
    border-radius: 11px !important;
    border: 1px solid var(--border) !important;
    background: var(--panel-bg) !important;
    color: var(--text) !important;
    font-weight: 600 !important;
    transition: all 160ms ease;
}}

.stButton > button:hover, .stDownloadButton > button:hover {{
    border-color: var(--accent) !important;
    color: var(--text) !important;
    transform: translateY(-1px);
    box-shadow: 0 7px 22px rgba(79, 70, 229, 0.16);
}}

/* Sidebar history buttons */
section[data-testid="stSidebar"] .stButton > button {{
    text-align: left !important;
    justify-content: flex-start !important;
    background: transparent !important;
    border-color: transparent !important;
    white-space: normal !important;
    overflow-wrap: anywhere;
}}

section[data-testid="stSidebar"] .stButton > button:hover {{
    background: rgba(139, 92, 246, 0.12) !important;
    border-color: rgba(139, 92, 246, 0.25) !important;
}}

/* Inputs */
.stTextInput input, .stTextArea textarea, [data-testid="stChatInput"] textarea {{
    background: var(--input-bg) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
}}

.stTextInput input::placeholder, .stTextArea textarea::placeholder, [data-testid="stChatInput"] textarea::placeholder {{
    color: var(--muted) !important;
}}

.stTextInput input:focus, .stTextArea textarea:focus {{
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.14) !important;
}}

/* Chat area */
[data-testid="stChatMessage"] {{
    background: var(--assistant-bubble) !important;
    border: 1px solid var(--border);
    border-radius: 16px !important;
    padding: 1.1rem 1.25rem !important;
    margin: 0.75rem 0 !important;
}}

[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {{
    background: var(--user-bubble) !important;
}}

[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p {{ line-height: 1.7; }}

/* Code Block Fix for Dark Mode */
.stApp pre, .stApp code {{
    background-color: var(--code-bg) !important;
    color: #E0E0E0 !important;
    border-radius: 8px !important;
    border: 1px solid var(--border) !important;
}}
.stApp pre code {{ color: #E0E0E0 !important; }}
.stApp .token.comment {{ color: #6A9955 !important; }}
.stApp .token.keyword {{ color: #569CD6 !important; }}
.stApp .token.string {{ color: #CE9178 !important; }}
.stApp .token.function {{ color: #DCDCAA !important; }}

/* Chat composer */
[data-testid="stBottom"] {{
    background: linear-gradient(180deg, transparent, var(--app-bg) 35%) !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0.8rem 1rem 1.1rem !important;
}}

[data-testid="stBottom"] > div, [data-testid="stBottomBlockContainer"] {{
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}}

/* Center Chat Input */
[data-testid="stChatInput"] {{
    position: fixed !important;
    left: calc(21rem + (100vw - 21rem) / 2) !important;
    bottom: 1.5rem !important;
    transform: translateX(-50%) !important;
    width: min(820px, calc(100vw - 23rem)) !important;
    max-width: 820px !important;
    margin: 0 !important;
    z-index: 9999 !important;
}}

[data-testid="stChatInput"] > div {{
    width: 100% !important;
    background: var(--input-bg) !important;
    border: 1px solid #6474A0 !important;
    border-radius: 16px !important;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.25) !important;
}}

[data-testid="stChatInput"] > div:focus-within {{
    border-color: #8B5CF6 !important;
    box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.2) !important;
}}

[data-testid="stChatInput"] textarea {{
    color: var(--text) !important;
    background: transparent !important;
}}

/* Responsive layout */
@media (max-width: 900px) {{
    [data-testid="stChatInput"] {{
        left: 50% !important;
        width: calc(100vw - 2rem) !important;
        max-width: 820px !important;
    }}
}}

/* Welcome screen */
.welcome-wrap {{
    min-height: 62vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 2rem;
}}

.welcome-wrap h1 {{
    font-size: clamp(2rem, 4vw, 3.1rem) !important;
    font-weight: 800 !important;
    letter-spacing: -1.5px;
    background: linear-gradient(100deg, #A78BFA, #60A5FA, #2DD4BF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.6rem;
}}

.welcome-wrap p {{ color: var(--muted) !important; font-size: 1rem; }}

/* Meeting mode panels */
[data-testid="stAlert"], [data-testid="stExpander"], [data-testid="stFileUploader"] section {{ border-radius: 14px !important; }}
[data-testid="stDataFrame"] {{ border: 1px solid var(--border); border-radius: 12px; overflow: hidden; }}

/* File Uploader Fix */
[data-testid="stFileUploader"] section {{
    background-color: var(--panel-bg) !important;
    border: 1px dashed var(--border) !important;
    color: var(--text) !important;
}}
[data-testid="stFileUploader"] section > div, [data-testid="stFileUploader"] section small {{ color: var(--text) !important; }}
[data-testid="stFileUploaderFile"] {{
    background-color: var(--input-bg) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
}}
[data-testid="stFileUploaderFile"] div {{ color: var(--text) !important; }}
[data-testid="stFileUploader"] button {{
    background-color: var(--input-bg) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
}}
[data-testid="stFileUploader"] button:hover {{ border-color: var(--accent) !important; color: var(--accent) !important; }}

/* Scrollbars */
::-webkit-scrollbar {{ width: 8px; height: 8px; }}
::-webkit-scrollbar-thumb {{ background: rgba(148, 163, 184, 0.35); border-radius: 20px; }}
</style>
""", unsafe_allow_html=True)

# ---------- Session State Initialization ----------
defaults = {
    "mode": "AI Assistant Mode",  
    "current_session": None,
    "chat": [],
    "meeting_data": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("<h1 style='text-align: center; font-size: 1.8rem; margin-bottom: 0;'>🤖 <span style='color: #10a37f;'>Dual-Mode AI</span></h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 0.8rem; opacity: 0.7;'>AI Assistant & Meeting Bot</p>", unsafe_allow_html=True)

    st.divider()

    # Theme Toggle
    theme_choice = st.radio("Theme", ["Light", "Dark"], index=0 if st.session_state.theme == "Light" else 1, horizontal=True, label_visibility="collapsed")
    if theme_choice != st.session_state.theme:
        st.session_state.theme = theme_choice
        st.rerun()
    
    st.divider()

    # Mode Selection
    modes_list = ["AI Assistant Mode", "Meeting Mode"]
    mode = st.radio("Mode", modes_list, index=modes_list.index(st.session_state.mode))

    if mode != st.session_state.mode:
        st.session_state.mode = mode
        st.session_state.current_session = None
        st.session_state.chat = []
        st.session_state.meeting_data = None
        st.rerun()

    # New Chat Button
    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.current_session = None
        st.session_state.chat = []
        st.session_state.meeting_data = None
        st.rerun()

    st.divider()

    # Search and History
    search = st.text_input("🔍", placeholder="Search chats...", label_visibility="collapsed")

    st.markdown("<p style='font-size: 0.9rem; font-weight: 600; margin-top: 1rem;'>Chat History</p>", unsafe_allow_html=True)
    sessions = list_sessions(search)

    if not sessions:
        st.caption("No previous chats")

    for s in sessions:
        icon = "💬" if s["mode"] == "AI Assistant Mode" else "📄"
        col1, col2 = st.columns([0.85, 0.15])
        with col1:
            if st.button(f"{icon} {s['title']}", key=s["id"], use_container_width=True, type="secondary"):
                data = load_session(s["id"])
                st.session_state.current_session = s["id"]
                st.session_state.mode = s["mode"]
                st.session_state.chat = data.get("chat", [])
                st.session_state.meeting_data = data.get("meeting")
                st.rerun()
        with col2:
            if st.button("🗑️", key=f"del_{s['id']}", help="Delete Chat", type="secondary"):
                delete_session(s["id"])
                if st.session_state.current_session == s["id"]:
                    st.session_state.current_session = None
                    st.session_state.chat = []
                    st.session_state.meeting_data = None
                st.rerun()

# ---------- Main: AI Assistant Mode ----------
if st.session_state.mode == "AI Assistant Mode":
    if not st.session_state.chat:
        st.markdown("""
        <div class="welcome-wrap">
            <h1>How can I help you today?</h1>
            <p>Type your message below and let’s get started.</p>
        </div>
        """, unsafe_allow_html=True)

    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prompt = st.chat_input("Message Dual-Mode AI...")
    if prompt:
        st.session_state.chat.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            placeholder = st.empty()
            full = ""
            for token in stream_chat_response(prompt, st.session_state.chat[:-1]):
                full += token
                placeholder.markdown(full + "▌")
            placeholder.markdown(full)
        st.session_state.chat.append({"role": "assistant", "content": full})

        if not st.session_state.current_session:
            st.session_state.current_session = str(uuid.uuid4())
        title = prompt[:40] + ("..." if len(prompt) > 40 else "")
        save_session(st.session_state.current_session, title, "AI Assistant Mode", {"chat": st.session_state.chat})
        st.rerun()

# ---------- Main: Meeting Mode (UPDATED PROFESSIONAL UI) ----------
elif st.session_state.mode == "Meeting Mode":
    st.markdown("<h2 style='font-weight: 600;'>Upload Documents, Code, Audio, or Video</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #9AA8C7; font-size: 0.9rem; margin-bottom: 10px;'>Supported formats: PDF, Images, Audio, Video, and Code files.</p>", unsafe_allow_html=True)

    uploaded_files = st.file_uploader(
        "Drag and drop files here", 
        accept_multiple_files=True,
        label_visibility="collapsed"
    )

    if uploaded_files and st.session_state.meeting_data is None:
        if st.button("Process Files", use_container_width=True):
            
            all_transcripts = []
            combined_filename = f"{len(uploaded_files)} files"

            with st.spinner(f"Processing {len(uploaded_files)} files... This may take a while."):
                
                for index, uploaded_file in enumerate(uploaded_files):
                    os.makedirs("data/uploads", exist_ok=True)
                    
                    # --- FIX: Rename the file to prevent ascii errors ---
                    ext = uploaded_file.name.split('.')[-1].lower()
                    safe_filename = f"uploaded_file_{index}.{ext}"
                    path = f"data/uploads/{safe_filename}"
                    
                    with open(path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    try:
                        # If audio/video
                        if ext in ["mp3", "wav", "m4a", "mp4"]:
                            chunks = split_audio(path)
                            transcript = "\n".join(transcribe_audio(c) for c in chunks)
                            all_transcripts.append(f"--- File: {uploaded_file.name} ---\n{transcript}")
                        
                        # If image or PDF
                        elif ext in ["jpg", "jpeg", "png", "pdf"]:
                            transcript = extract_text_from_document(path)
                            all_transcripts.append(f"--- File: {uploaded_file.name} ---\n{transcript}")
                        
                        # If programming code file
                        elif ext in ["py", "js", "java", "c", "cpp", "html", "css", "json", "txt", "md"]:
                            with open(path, "r", encoding="utf-8") as code_file:
                                code_content = code_file.read()
                            all_transcripts.append(f"--- File: {uploaded_file.name} ---\n{code_content}")
                            
                    except Exception as e:
                        st.warning(f"Failed to process {uploaded_file.name}: {str(e)}")
                    finally:
                        # Clean up the temporary file
                        if os.path.exists(path):
                            os.remove(path)

                # Combine all extracted text
                combined_transcript = "\n\n".join(all_transcripts)
                
                if combined_transcript:
                    # Extract summary from the combined text
                    summary = extract_summary_and_tasks(combined_transcript)
                    
                    # Create session and knowledge base
                    sid = str(uuid.uuid4())
                    create_knowledge_base(sid, combined_transcript)

                    st.session_state.current_session = sid
                    st.session_state.meeting_data = {
                        "transcript": combined_transcript,
                        "objective": summary.objective,
                        "summary": summary.summary,
                        "decisions": summary.decisions,
                        "pending_items": summary.pending_items,
                        "action_items": [a.model_dump() for a in summary.action_items],
                        "next_steps": summary.next_steps,
                        "file": combined_filename,
                    }
                    save_session(sid, combined_filename, "Meeting Mode", {
                        "meeting": st.session_state.meeting_data,
                        "chat": [],
                    })
                    st.rerun()
                else:
                    st.error("Could not extract text from any of the uploaded files.")

    # Display the analyzed results if meeting_data exists
    md = st.session_state.meeting_data
    if md:
        st.success("✅ Files Analyzed successfully!")

        st.markdown(f"### 🎯 **Meeting Objective**\n{md.get('objective', 'N/A')}")
        st.markdown(f"### 📝 **Detailed Summary**\n{md.get('summary', 'N/A')}")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### ✅ **Decisions Taken**")
            decisions = md.get("decisions", [])
            if decisions:
                for dec in decisions:
                    st.markdown(f"- {dec}")
            else:
                st.caption("No explicit decisions recorded.")

        with col2:
            st.markdown("### ⏳ **Pending Items**")
            pending = md.get("pending_items", [])
            if pending:
                for item in pending:
                    st.markdown(f"- {item}")
            else:
                st.caption("No pending items recorded.")

        df = pd.DataFrame(md.get("action_items", []))
        if not df.empty:
            st.markdown("### 📋 **Action Items**")
            st.dataframe(df, use_container_width=True)
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button("⬇️ Download CSV", csv, "action_items.csv", "text/csv", use_container_width=True)

        st.markdown(f"### 🚀 **Next Steps**\n{md.get('next_steps', 'N/A')}")

        with st.expander("📜 View Full Transcript / Extracted Text"):
            st.text_area("Transcript", md["transcript"], height=200, label_visibility="collapsed")

        st.divider()

        st.markdown("<h3 style='margin-top: 2rem;'>💬 Ask questions about these files</h3>", unsafe_allow_html=True)
        for msg in st.session_state.chat:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        q = st.chat_input("Ask a question about the content...")
        if q:
            st.session_state.chat.append({"role": "user", "content": q})
            with st.chat_message("user"):
                st.markdown(q)
            with st.chat_message("assistant"):
                with st.spinner("Searching content..."):
                    ans = query_knowledge_base(st.session_state.current_session, q)
                st.markdown(ans)
            st.session_state.chat.append({"role": "assistant", "content": ans})
            save_session(st.session_state.current_session, md["file"], "Meeting Mode", {
                "meeting": md, "chat": st.session_state.chat,
            })
            st.rerun()
