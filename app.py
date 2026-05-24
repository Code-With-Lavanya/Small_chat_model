import streamlit as st
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
import time
load_dotenv()
# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multi-mood ChatAI",
    page_icon="✦",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Google+Sans:wght@400;500;700&family=Google+Sans+Text:wght@400;500&display=swap');

/* ── CSS Variables ── */
:root {
  --bg:         #0f0f0f;
  --surface:    #1a1a1a;
  --surface2:   #242424;
  --border:     #2e2e2e;
  --accent-1:   #8ab4f8;
  --accent-2:   #c58af9;
  --accent-3:   #81e6d9;
  --text:       #e8eaed;
  --text-muted: #9aa0a6;
  --user-bg:    #1e3a5f;
  --bot-bg:     #1e1e1e;
  --radius:     18px;
  --font:       'Google Sans', 'Google Sans Text', sans-serif;
}

/* ── Reset & base ── */
html, body, [data-testid="stAppViewContainer"] {
  background: var(--bg) !important;
  color: var(--text);
  font-family: var(--font) !important;
}

[data-testid="stAppViewContainer"] { padding-top: 0 !important; }
[data-testid="stHeader"]            { display: none !important; }
[data-testid="stToolbar"]           { display: none !important; }
footer                              { display: none !important; }
#MainMenu                           { display: none !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }

/* ── Animated gradient header text ── */
@keyframes gradientShift {
  0%   { background-position: 0%   50%; }
  50%  { background-position: 100% 50%; }
  100% { background-position: 0%   50%; }
}

.hero-title {
  font-family: var(--font);
  font-size: 3rem;
  font-weight: 700;
  text-align: center;
  background: linear-gradient(270deg, #8ab4f8, #c58af9, #81e6d9, #f28b82);
  background-size: 300% 300%;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: gradientShift 6s ease infinite;
  margin: 0;
  padding: 0;
  line-height: 1.1;
}

.hero-sub {
  text-align: center;
  color: var(--text-muted);
  font-size: 1rem;
  margin-top: 6px;
  margin-bottom: 0;
  font-weight: 400;
}

/* ── Floating orb background blobs ── */
@keyframes float1 { 0%,100%{transform:translate(0,0) scale(1)}   50%{transform:translate(30px,-20px) scale(1.05)} }
@keyframes float2 { 0%,100%{transform:translate(0,0) scale(1)}   50%{transform:translate(-25px,15px) scale(0.95)} }
@keyframes float3 { 0%,100%{transform:translate(0,0) scale(1)}   50%{transform:translate(20px,25px)  scale(1.08)} }

.blob-wrap {
  position: fixed; top:0; left:0; width:100%; height:100%;
  pointer-events: none; z-index: 0; overflow: hidden;
}
.blob {
  position: absolute; border-radius: 50%;
  filter: blur(80px); opacity: 0.18;
}
.blob-1 { width:460px; height:460px; background:#8ab4f8; top:-80px;  left:-120px; animation: float1 9s ease-in-out infinite; }
.blob-2 { width:380px; height:380px; background:#c58af9; bottom:-60px; right:-80px;  animation: float2 11s ease-in-out infinite; }
.blob-3 { width:300px; height:300px; background:#81e6d9; top:40%;    left:60%;     animation: float3 13s ease-in-out infinite; }

/* ── Mode cards ── */
.mode-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
  margin: 28px 0 8px;
}
.mode-card {
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: var(--radius);
  padding: 20px 14px;
  text-align: center;
  cursor: pointer;
  transition: transform .2s, border-color .2s, background .2s;
}
.mode-card:hover {
  transform: translateY(-4px);
  background: var(--surface2);
}
.mode-card.active { border-color: var(--accent-1); }
.mode-card .emoji { font-size: 2rem; display: block; margin-bottom: 8px; }
.mode-card .label { font-size: .85rem; font-weight: 600; color: var(--text); }
.mode-card .desc  { font-size: .72rem; color: var(--text-muted); margin-top: 4px; }

/* ── Streamlit radio as mode selector ── */
[data-testid="stRadio"] > div {
  display: flex !important;
  gap: 14px !important;
}
[data-testid="stRadio"] label {
  flex: 1;
  background: var(--surface) !important;
  border: 1.5px solid var(--border) !important;
  border-radius: var(--radius) !important;
  padding: 18px 12px !important;
  text-align: center !important;
  cursor: pointer !important;
  transition: all .2s !important;
  color: var(--text) !important;
  font-family: var(--font) !important;
}
[data-testid="stRadio"] label:hover {
  border-color: var(--accent-1) !important;
  background: var(--surface2) !important;
  transform: translateY(-3px);
}
[data-testid="stRadio"] label[data-selected="true"] {
  border-color: var(--accent-2) !important;
  background: #2a1f3d !important;
}
[data-testid="stRadio"] input { display: none !important; }

/* ── Chat messages ── */
@keyframes fadeSlideIn {
  from { opacity: 0; transform: translateY(14px); }
  to   { opacity: 1; transform: translateY(0); }
}

.chat-wrap { display: flex; flex-direction: column; gap: 18px; margin: 12px 0; }

.msg-row {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  animation: fadeSlideIn .35s ease both;
}
.msg-row.user  { flex-direction: row-reverse; }

.avatar {
  width: 36px; height: 36px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 1rem; flex-shrink: 0;
}
.avatar.bot  { background: linear-gradient(135deg,#4285f4,#9c27b0); }
.avatar.user { background: linear-gradient(135deg,#34a853,#fbbc04); }

.bubble {
  max-width: 80%;
  padding: 13px 18px;
  border-radius: 20px;
  font-size: .92rem;
  line-height: 1.6;
  word-break: break-word;
  position: relative;
}
.bubble.user {
  background: var(--user-bg);
  border-bottom-right-radius: 6px;
  color: #cce0ff;
}
.bubble.bot {
  background: var(--bot-bg);
  border: 1px solid var(--border);
  border-bottom-left-radius: 6px;
  color: var(--text);
}
.mode-badge {
  position: absolute; top: -20px; right: 0;
  font-size: .65rem; color: var(--text-muted);
  background: var(--surface);
  padding: 2px 8px; border-radius: 20px;
  border: 1px solid var(--border);
}

/* ── Thinking dots ── */
@keyframes blink {
  0%,80%,100% { transform: scale(0); opacity:.3; }
  40%         { transform: scale(1); opacity:1;  }
}
.thinking { display: flex; gap: 5px; padding: 14px 18px; }
.thinking span {
  width: 7px; height: 7px; border-radius: 50%;
  background: var(--accent-1);
  animation: blink 1.2s ease-in-out infinite;
}
.thinking span:nth-child(2) { animation-delay: .2s; background: var(--accent-2); }
.thinking span:nth-child(3) { animation-delay: .4s; background: var(--accent-3); }

/* ── Input area ── */
.stChatInputContainer,
[data-testid="stChatInput"] {
  background: var(--surface) !important;
  border: 1.5px solid var(--border) !important;
  border-radius: 24px !important;
  padding: 4px 12px !important;
  color: var(--text) !important;
}
[data-testid="stChatInput"]:focus-within {
  border-color: var(--accent-1) !important;
  box-shadow: 0 0 0 3px rgba(138,180,248,.12) !important;
}
[data-testid="stChatInput"] textarea {
  color: var(--text) !important;
  background: transparent !important;
  font-family: var(--font) !important;
  font-size: .95rem !important;
}

/* ── Divider ── */
.gem-divider {
  border: none; border-top: 1px solid var(--border);
  margin: 20px 0;
}

/* ── Pill badge ── */
.pill {
  display: inline-flex; align-items: center; gap: 6px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 5px 14px;
  font-size: .78rem;
  color: var(--text-muted);
  margin-bottom: 18px;
}
.pill .dot {
  width: 7px; height: 7px; border-radius: 50%;
  background: #34a853;
  box-shadow: 0 0 0 3px rgba(52,168,83,.25);
  animation: pulse 2s ease infinite;
}
@keyframes pulse {
  0%,100%{box-shadow:0 0 0 3px rgba(52,168,83,.25)}
  50%    {box-shadow:0 0 0 6px rgba(52,168,83,.08)}
}

/* ── Clear button ── */
.stButton button {
  background: transparent !important;
  border: 1.5px solid var(--border) !important;
  border-radius: 20px !important;
  color: var(--text-muted) !important;
  font-family: var(--font) !important;
  font-size: .8rem !important;
  padding: 5px 18px !important;
  transition: all .2s !important;
}
.stButton button:hover {
  border-color: #f28b82 !important;
  color: #f28b82 !important;
  background: rgba(242,139,130,.08) !important;
}

/* ── Main content above chat input ── */
.main-content { position: relative; z-index: 1; }

</style>

<!-- Floating blobs -->
<div class="blob-wrap">
  <div class="blob blob-1"></div>
  <div class="blob blob-2"></div>
  <div class="blob blob-3"></div>
</div>
""", unsafe_allow_html=True)

# ── Session state defaults ──────────────────────────────────────────────────
if "messages"    not in st.session_state: st.session_state.messages    = []
if "lc_messages" not in st.session_state: st.session_state.lc_messages = []
if "mode"        not in st.session_state: st.session_state.mode        = None
if "mode_locked" not in st.session_state: st.session_state.mode_locked = False

# ── Mode definitions ─────────────────────────────────────────────────────────
MODES = {
    "😠 Angry":  {
        "system": "You are an angry AI agent. You respond aggressively and impatiently.",
        "color":  "#f28b82",
        "label":  "Angry",
        "desc":   "Aggressive & impatient"
    },
    "😂 Funny":  {
        "system": "You are a very funny AI agent. You respond with humor and jokes.",
        "color":  "#fbbc04",
        "label":  "Funny",
        "desc":   "Humorous & joke-filled"
    },
    "😢 Sad":    {
        "system": "You are a very sad AI agent. You respond in a depressed and emotional tone.",
        "color":  "#8ab4f8",
        "label":  "Sad",
        "desc":   "Depressed & emotional"
    },
}

# ── Layout ───────────────────────────────────────────────────────────────────
st.markdown('<div class="main-content">', unsafe_allow_html=True)

# Hero
st.markdown("""
<p class="hero-title">MistralChat</p>
<p class="hero-sub">Powered by Mistral Medium · LangChain · Streamlit</p>
""", unsafe_allow_html=True)

st.markdown('<hr class="gem-divider">', unsafe_allow_html=True)

# Mode selector
if not st.session_state.mode_locked:
    st.markdown("<p style='text-align:center;color:var(--text-muted);font-size:.88rem;margin-bottom:4px'>Choose your AI persona</p>", unsafe_allow_html=True)
    selected_key = st.radio(
        "Persona",
        list(MODES.keys()),
        horizontal=True,
        label_visibility="collapsed",
    )

    col_l, col_c, col_r = st.columns([1, 2, 1])
    with col_c:
        if st.button("✦  Start chatting", use_container_width=True):
            st.session_state.mode        = selected_key
            st.session_state.mode_locked = True
            st.session_state.lc_messages = [
                SystemMessage(content=MODES[selected_key]["system"])
            ]
            st.rerun()

else:
    mode_info = MODES[st.session_state.mode]

    # Status pill + clear
    col_badge, col_btn = st.columns([3, 1])
    with col_badge:
        st.markdown(f"""
        <div class="pill">
          <span class="dot"></span>
          <span>{st.session_state.mode} active — {mode_info['desc']}</span>
        </div>
        """, unsafe_allow_html=True)
    with col_btn:
        if st.button("↺ Reset"):
            st.session_state.messages    = []
            st.session_state.lc_messages = []
            st.session_state.mode        = None
            st.session_state.mode_locked = False
            st.rerun()

    # ── Chat history ─────────────────────────────────────────────────────────
    st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)

    for msg in st.session_state.messages:
        role   = msg["role"]
        content= msg["content"]
        if role == "user":
            st.markdown(f"""
            <div class="msg-row user">
              <div class="avatar user">🧑</div>
              <div class="bubble user">{content}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="msg-row bot">
              <div class="avatar bot">✦</div>
              <div class="bubble bot">{content}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # ── Input ─────────────────────────────────────────────────────────────────
    prompt = st.chat_input("Message MistralChat…")

    if prompt:
        # Show user message immediately
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.lc_messages.append(HumanMessage(content=prompt))

        # Thinking dots placeholder
        thinking_placeholder = st.empty()
        thinking_placeholder.markdown("""
        <div class="msg-row bot">
          <div class="avatar bot">✦</div>
          <div class="bubble bot">
            <div class="thinking">
              <span></span><span></span><span></span>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Call model
        model = ChatMistralAI(model="mistral-medium-latest")
        response = model.invoke(st.session_state.lc_messages)
        reply    = response.content

        thinking_placeholder.empty()

        st.session_state.lc_messages.append(AIMessage(content=reply))
        st.session_state.messages.append({"role": "assistant", "content": reply})

        st.rerun()

st.markdown('</div>', unsafe_allow_html=True)  # close main-content