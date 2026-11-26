import streamlit as st
from openai import OpenAI
import json
import html

st.set_page_config(page_title="Universal AI Assistant", page_icon="🤖", layout="wide", initial_sidebar_state="expanded")

AVAILABLE_MODELS = {
    # OpenRouter automatically routes this to an available free model.
    "⚡ Auto (Free Model)": "openrouter/free",
}

if "messages" not in st.session_state: st.session_state.messages = []
if "dark_mode" not in st.session_state: st.session_state.dark_mode = True
if "header_model" not in st.session_state or st.session_state.header_model not in AVAILABLE_MODELS:
    st.session_state.header_model = list(AVAILABLE_MODELS.keys())[0]
if "pending_prompt" not in st.session_state: st.session_state.pending_prompt = None

if st.session_state.dark_mode:
    T = dict(
        bg="#0B1220",
        surface="#111C2E",
        surface2="#17243A",
        input="#101B2D",
        text="#F3F7FC",
        muted="#A9B8CC",
        border="#2A3B55",
        accent="#60A5FA",
        accent_text="#08111F",
        code="#08111F",
        toggle_off="#334155",
        shadow="0 8px 24px rgba(0, 0, 0, 0.35)",
        alert_err_bg="rgba(239, 68, 68, 0.16)",
        alert_err_border="rgba(248, 113, 113, 0.45)",
        alert_err_text="#FECACA",
        alert_warn_bg="rgba(245, 158, 11, 0.16)",
        alert_warn_border="rgba(251, 191, 36, 0.45)",
        alert_warn_text="#FDE68A",
        orb1="rgba(59, 130, 246, 0.25)",
        orb2="rgba(56, 189, 248, 0.17)",
        orb3="rgba(99, 102, 241, 0.18)",
        grid_dot="rgba(148, 163, 184, 0.15)",
    )
else:
    T = dict(
        bg="#F4F8FE",
        surface="#FFFFFF",
        surface2="#EAF2FC",
        input="#FFFFFF",
        text="#17263D",
        muted="#52647C",
        border="#CBD8EA",
        accent="#2563EB",
        accent_text="#FFFFFF",
        code="#EEF3FA",
        toggle_off="#CBD5E1",
        shadow="0 6px 20px rgba(20, 50, 90, 0.08)",
        alert_err_bg="#FEF2F2",
        alert_err_border="#FCA5A5",
        alert_err_text="#991B1B",
        alert_warn_bg="#FFFBEB",
        alert_warn_border="#FCD34D",
        alert_warn_text="#92400E",
        orb1="rgba(37, 99, 235, 0.14)",
        orb2="rgba(14, 165, 233, 0.13)",
        orb3="rgba(99, 102, 241, 0.10)",
        grid_dot="rgba(37, 99, 235, 0.13)",
    )

st.markdown(f"""
<style>
:root {{
 color-scheme: {"dark" if st.session_state.dark_mode else "light"};
 --bg:{T["bg"]}; --surface:{T["surface"]}; --surface2:{T["surface2"]};
 --input:{T["input"]}; --text:{T["text"]}; --muted:{T["muted"]};
 --border:{T["border"]}; --accent:{T["accent"]}; --accent-text:{T["accent_text"]};
 --code:{T["code"]}; --toggle-off:{T["toggle_off"]}; --shadow:{T["shadow"]};
}}
* {{
 scrollbar-color:var(--border) transparent;
 scrollbar-width:thin;
}}
html, body, .stApp {{
 background:var(--bg)!important; background-color:var(--bg)!important; color:var(--text)!important;
}}
.stApp {{isolation:isolate;}}
.stApp::before {{
 content:""; position:fixed; inset:0; pointer-events:none; z-index:0;
 background-image:radial-gradient({T["grid_dot"]} 1px, transparent 1px);
 background-size:26px 26px;
 -webkit-mask-image:radial-gradient(ellipse 85% 80% at 55% 45%, #000 35%, transparent 100%);
 mask-image:radial-gradient(ellipse 85% 80% at 55% 45%, #000 35%, transparent 100%);
}}
[data-testid="stAppViewContainer"] {{
 background:transparent!important; color:var(--text)!important;
}}
[data-testid="stAppViewContainer"]::before,
[data-testid="stAppViewContainer"]::after {{
 content:""; position:fixed; inset:-15%; pointer-events:none; z-index:0;
 will-change:transform;
}}
[data-testid="stAppViewContainer"]::before {{
 background:
  radial-gradient(42% 38% at 28% 22%, {T["orb1"]} 0%, transparent 72%),
  radial-gradient(38% 36% at 78% 72%, {T["orb2"]} 0%, transparent 72%);
 animation:ambientDriftA 18s ease-in-out infinite alternate;
}}
[data-testid="stAppViewContainer"]::after {{
 background:
  radial-gradient(36% 34% at 74% 24%, {T["orb3"]} 0%, transparent 70%),
  radial-gradient(34% 30% at 32% 78%, {T["orb1"]} 0%, transparent 74%);
 animation:ambientDriftB 24s ease-in-out infinite alternate;
}}
@keyframes ambientDriftA {{
 0% {{transform:translate3d(-2%, -2%, 0) scale(1);}}
 50% {{transform:translate3d(2%, 1.5%, 0) scale(1.04);}}
 100% {{transform:translate3d(-1%, 3%, 0) scale(0.98);}}
}}
@keyframes ambientDriftB {{
 0% {{transform:translate3d(2%, 1%, 0) scale(1.02);}}
 50% {{transform:translate3d(-2.5%, -1.5%, 0) scale(0.97);}}
 100% {{transform:translate3d(1.5%, -2.5%, 0) scale(1.04);}}
}}
@media (prefers-reduced-motion: reduce) {{
 [data-testid="stAppViewContainer"]::before,
 [data-testid="stAppViewContainer"]::after {{animation:none!important;}}
}}
main.stMain, [data-testid="stAppScrollToBottomContainer"], [data-testid="stMain"] {{
 background:transparent!important; color:var(--text)!important; z-index:1;
 overscroll-behavior:contain;
}}
@media (min-width: 768px) {{
 main.stMain, [data-testid="stAppScrollToBottomContainer"], [data-testid="stMain"] {{
  position:relative;
 }}
}}
[data-testid="stHeader"] {{
 background:transparent!important; color:var(--text)!important;
}}
[data-testid="stBottom"] {{
 background:linear-gradient(to top, color-mix(in srgb, var(--bg) 80%, transparent) 0%, transparent 100%)!important;
 color:var(--text)!important;
}}
[data-testid="stBottom"] > div, [data-testid="stBottomBlockContainer"] {{
 background:transparent!important; color:var(--text)!important;
}}
[data-testid="stSidebarContent"] {{
 overscroll-behavior:contain;
}}
[data-testid="stSidebar"], [data-testid="stSidebar"] > div:first-child,
[data-testid="stSidebarContent"], [data-testid="stSidebarHeader"] {{
 background:var(--surface)!important; background-color:var(--surface)!important; color:var(--text)!important;
}}
[data-testid="stSidebar"] {{
 border-right:1px solid var(--border)!important;
}}
[data-testid="stMainBlockContainer"] {{color:var(--text)!important;}}

/* Header, toolbar, sidebar collapse/expand buttons and popovers */
[data-testid="stHeader"] button, [data-testid="stToolbar"] button,
[data-testid="stSidebarCollapseButton"] button, [data-testid="stExpandSidebarButton"] button,
[data-testid="stBaseButton-header"], [data-testid="stBaseButton-headerNoPadding"] {{
 color:var(--text)!important; background:transparent!important; border-radius:8px!important;
}}
[data-testid="stHeader"] button:hover, [data-testid="stToolbar"] button:hover,
[data-testid="stSidebarCollapseButton"] button:hover, [data-testid="stExpandSidebarButton"] button:hover {{
 background:var(--surface2)!important; color:var(--accent)!important;
}}
[data-testid="stHeader"] [data-testid="stIconMaterial"],
[data-testid="stSidebar"] [data-testid="stIconMaterial"],
[data-testid="stSidebarCollapseButton"] span, [data-testid="stExpandSidebarButton"] span {{
 color:var(--text)!important;
}}
[data-testid="stHeader"] button svg, [data-testid="stToolbar"] button svg,
[data-testid="stSidebarCollapseButton"] svg, [data-testid="stExpandSidebarButton"] svg {{
 color:var(--text)!important; fill:currentColor!important;
}}
[data-testid="stStatusWidget"], [data-testid="stStatusWidget"] * {{color:var(--muted)!important;}}
[data-testid="stMainMenuPopover"], [data-testid="stMainMenuList"],
[data-testid="stTooltipContent"], [role="tooltip"] {{
 background:var(--surface)!important; color:var(--text)!important;
 border:1px solid var(--border)!important; box-shadow:var(--shadow)!important;
}}
[data-testid="stMainMenuPopover"] *, [data-testid="stMainMenuList"] *, [data-testid="stTooltipContent"] * {{
 color:var(--text)!important;
}}
[data-testid="stMainMenuList"] [role="menuitem"]:hover {{
 background:var(--surface2)!important; color:var(--accent)!important;
}}

/* Typography, headings, labels, captions */
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown span,
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li, [data-testid="stMarkdownContainer"] strong,
[data-testid="stMarkdownContainer"] em, [data-testid="stHeading"], [data-testid="stHeading"] *,
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] span,
label, h1, h2, h3, h4, h5, h6 {{
 color:var(--text)!important;
}}
.stMarkdown a, [data-testid="stMarkdownContainer"] a {{color:var(--accent)!important;}}
.stCaption, .stCaption *, [data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p, [data-testid="stCaptionContainer"] span {{
 color:var(--muted)!important;
}}
.main-title {{text-align:center;font-size:clamp(26px,3vw,38px);font-weight:800;color:var(--text)!important;margin:6px 0;}}
.subtitle {{text-align:center;color:var(--muted)!important;font-size:15px;margin-bottom:24px;}}
hr, [data-testid="stMarkdownContainer"] hr {{border-color:var(--border)!important;opacity:1!important;}}

/* Cards and chat messages */
.st-key-header_options {{
 background:var(--surface)!important;border:1px solid var(--border)!important;
 border-radius:16px!important;padding:16px 18px 12px!important;
 box-shadow:var(--shadow);margin-bottom:22px!important;
}}
.st-key-header_options .stButton > button {{white-space:nowrap!important;padding-left:8px!important;padding-right:8px!important;}}
[data-testid="stChatMessage"] {{
 background:var(--surface)!important;border:1px solid var(--border)!important;
 border-radius:16px!important;padding:14px 16px!important;margin-bottom:12px!important;
 box-shadow:var(--shadow);
}}
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] span, [data-testid="stChatMessage"] td, [data-testid="stChatMessage"] th {{
 color:var(--text)!important;
}}
[data-testid="stChatMessage"] blockquote {{
 border-left:3px solid var(--accent)!important;background:var(--surface2)!important;
 color:var(--muted)!important;padding:8px 12px!important;border-radius:0 8px 8px 0!important;
}}
[data-testid="stChatMessage"] table, [data-testid="stChatMessage"] th, [data-testid="stChatMessage"] td {{
 border-color:var(--border)!important;
}}
[data-testid="stChatMessage"] th {{background:var(--surface2)!important;}}

/* Inputs (chat input, text input, text area) without double borders */
[data-testid="stChatInput"] {{background:transparent!important;border:none!important;box-shadow:none!important;}}
[data-testid="stChatInput"] > div {{
 background:var(--input)!important;border:1px solid var(--border)!important;
 border-radius:16px!important;box-shadow:var(--shadow)!important;
}}
[data-testid="stChatInput"] > div:focus-within {{border-color:var(--accent)!important;}}
[data-testid="stChatInput"] > div div {{background:transparent!important;border:none!important;box-shadow:none!important;}}
[data-testid="stTextInputRootElement"], [data-testid="stTextAreaRootElement"],
[data-baseweb="input"], [data-baseweb="textarea"] {{
 background:var(--input)!important;border:1px solid var(--border)!important;
 border-radius:10px!important;box-shadow:none!important;
}}
[data-testid="stTextInputRootElement"]:focus-within, [data-testid="stTextAreaRootElement"]:focus-within,
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within {{
 border-color:var(--accent)!important;
}}
[data-testid="stTextInputRootElement"] > div, [data-testid="stTextAreaRootElement"] > div {{
 background:transparent!important;border:none!important;
}}
[data-testid="stChatInput"] textarea, [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea {{
 background:transparent!important;color:var(--text)!important;
 -webkit-text-fill-color:var(--text)!important;caret-color:var(--text)!important;
 border:none!important;outline:none!important;box-shadow:none!important;
}}
input::placeholder, textarea::placeholder,
[data-testid="stChatInput"] textarea::placeholder,
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {{
 color:var(--muted)!important;-webkit-text-fill-color:var(--muted)!important;opacity:1!important;
}}
[data-testid="stChatInputSubmitButton"]:disabled {{
 background:var(--surface2)!important;color:var(--muted)!important;
 border:1px solid var(--border)!important;opacity:0.85!important;
}}
[data-testid="stChatInputSubmitButton"]:not(:disabled), [data-testid="stChatInputStopButton"] {{
 background:var(--accent)!important;color:var(--accent-text)!important;border:1px solid var(--accent)!important;
}}
[data-testid="stChatInputSubmitButton"] svg, [data-testid="stChatInputStopButton"] svg {{
 color:inherit!important;fill:currentColor!important;
}}

/* Selectbox (react-aria ComboBox + BaseWeb fallback) and dropdown menu */
[data-testid="stSelectbox"] [role="group"], [data-baseweb="select"] > div {{
 background:var(--input)!important;background-color:var(--input)!important;
 color:var(--text)!important;border:1px solid var(--border)!important;
 border-radius:10px!important;box-shadow:none!important;
}}
[data-testid="stSelectbox"] [role="group"]:hover, [data-baseweb="select"] > div:hover {{
 border-color:var(--accent)!important;
}}
[data-testid="stSelectbox"] [role="group"][data-focus-within],
[data-testid="stSelectbox"] [role="group"]:focus-within,
[data-baseweb="select"] > div:focus-within {{
 border-color:var(--accent)!important;box-shadow:0 0 0 1px var(--accent)!important;
}}
[data-testid="stSelectbox"] input[role="combobox"],
[data-testid="stSelectbox"] [role="group"] > div,
[data-baseweb="select"] span, [data-baseweb="select"] div {{
 background:transparent!important;color:var(--text)!important;
 -webkit-text-fill-color:var(--text)!important;caret-color:var(--text)!important;
}}
[data-testid="stSelectbox"] button, [data-testid="stSelectbox"] [data-testid="stSelectboxIcon"] {{
 background:transparent!important;color:var(--muted)!important;border:none!important;
}}
[data-testid="stSelectbox"] svg {{color:var(--muted)!important;fill:currentColor!important;}}
.react-aria-Popover, [data-testid="stSelectboxVirtualDropdown"],
[data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"] {{
 background:var(--surface)!important;background-color:var(--surface)!important;
 border:1px solid var(--border)!important;border-radius:10px!important;
 color:var(--text)!important;box-shadow:var(--shadow)!important;
}}
[role="option"], .react-aria-ListBoxItem {{
 background:var(--surface)!important;color:var(--text)!important;border-radius:6px!important;
}}
[role="option"] *, .react-aria-ListBoxItem * {{color:inherit!important;}}
[role="option"]:hover, [role="option"][data-focused="true"], [role="option"][aria-selected="true"],
.react-aria-ListBoxItem:hover, .react-aria-ListBoxItem[data-focused="true"], .react-aria-ListBoxItem[data-selected="true"] {{
 background:var(--surface2)!important;color:var(--accent)!important;
}}

/* Toggle, slider, buttons */
label[data-testid="stCheckbox"] > div:first-of-type {{
 background-color:var(--toggle-off)!important;border:1px solid var(--border)!important;
}}
label[data-testid="stCheckbox"][data-selected="true"] > div:first-of-type,
label[data-testid="stCheckbox"]:has(input:checked) > div:first-of-type {{
 background-color:var(--accent)!important;border-color:var(--accent)!important;
}}
label[data-testid="stCheckbox"] > div:first-of-type > div {{background-color:#FFFFFF!important;}}
[data-testid="stSlider"] [role="slider"] {{
 background-color:var(--accent)!important;border:2px solid var(--surface)!important;
}}
[data-testid="stSliderThumbValue"] {{color:var(--accent)!important;font-weight:600!important;}}
[data-testid="stSliderTickBar"], [data-testid="stSliderTickBar"] * {{color:var(--muted)!important;}}
.stButton > button, .stDownloadButton > button {{
 background:var(--surface2)!important;color:var(--text)!important;
 border:1px solid var(--border)!important;border-radius:10px!important;font-weight:600!important;
 transition:border-color 150ms ease, color 150ms ease, background 150ms ease;
}}
.stButton > button *, .stDownloadButton > button * {{color:inherit!important;}}
.stButton > button:hover, .stDownloadButton > button:hover {{
 border-color:var(--accent)!important;color:var(--accent)!important;background:var(--surface)!important;
}}

/* Code, alerts, spinner, badge, footer */
code {{background:var(--code)!important;color:var(--accent)!important;border-radius:5px!important;padding:0.15em 0.35em!important;}}
pre, [data-testid="stCode"], [data-testid="stCode"] > div {{
 background:var(--code)!important;border:1px solid var(--border)!important;border-radius:12px!important;
}}
pre code, [data-testid="stCode"] code {{color:var(--text)!important;background:transparent!important;padding:0!important;}}
[data-testid="stCode"] button {{color:var(--muted)!important;}}
[data-testid="stCode"] button:hover {{color:var(--accent)!important;}}
.stMarkdown li::marker {{color:var(--accent)!important;}}
[data-testid="stSpinner"], [data-testid="stSpinner"] * {{color:var(--muted)!important;}}
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) > div {{
 background:{T["alert_err_bg"]}!important;border:1px solid {T["alert_err_border"]}!important;
 color:{T["alert_err_text"]}!important;border-radius:12px!important;
}}
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) * {{color:{T["alert_err_text"]}!important;}}
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) > div {{
 background:{T["alert_warn_bg"]}!important;border:1px solid {T["alert_warn_border"]}!important;
 color:{T["alert_warn_text"]}!important;border-radius:12px!important;
}}
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) * {{color:{T["alert_warn_text"]}!important;}}
.active-model-badge {{background:var(--surface2)!important;color:var(--text)!important;border:1px solid var(--border)!important;border-radius:10px;padding:10px 12px;margin:8px 0 12px;font-size:13px;}}
.active-model-badge small {{color:var(--muted)!important;}}
.footer, .footer * {{text-align:center;color:var(--muted)!important;font-size:12px;line-height:1.5;}}
.footer {{padding:12px 4px;}}
@media(max-width:650px) {{.main-title{{font-size:27px;}}.subtitle{{font-size:13px;}}}}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("🤖 Universal AI")
    st.caption("Your Personal AI Assistant")
    st.divider()
    st.subheader("🎨 Appearance")
    st.toggle("🌙 Dark Mode", key="dark_mode")
    st.caption("Turn on for Dark Mode; turn off for Light Mode.")
    st.divider()
    if st.button("➕ New Chat", use_container_width=True, key="sidebar_new"):
        st.session_state.messages = []
        st.rerun()
    st.subheader("⚙️ AI Settings")
    st.markdown(
        f'<div class="active-model-badge"><small style="color:{T["muted"]}">ACTIVE MODEL</small><br><b>{html.escape(st.session_state.header_model)}</b></div>',
        unsafe_allow_html=True,
    )
    temperature = st.slider("Creativity (Temperature)", 0.0, 1.0, 0.7, 0.1)
    system_prompt = st.text_area(
        "AI Instructions",
        value=("You are Universal AI Assistant, created by Maulik. Answer clearly and accurately. "
               "Help with education, programming, technology and general knowledge. "
               "If unsure, say so instead of inventing facts."),
        height=175,
    )
    st.divider()
    if st.button("🗑️ Clear Chat History", use_container_width=True, key="sidebar_clear"):
        st.session_state.messages = []
        st.rerun()
    if st.session_state.messages:
        st.download_button(
            "📥 Download Chat",
            data=json.dumps(st.session_state.messages, indent=2, ensure_ascii=False),
            file_name="universal_ai_chat.json", mime="application/json", use_container_width=True,
        )
    st.divider()
    st.caption("🔒 API key is configured privately in Streamlit secrets.")
    st.markdown('<div class="footer"><div><b>Universal AI Assistant</b></div><div>Developed by Maulik · © 2026</div></div>', unsafe_allow_html=True)

st.markdown('<div class="main-title">🤖 Universal AI Assistant</div><div class="subtitle">Ask anything. Learn anything. Create anything.</div>', unsafe_allow_html=True)

with st.container(key="header_options"):
    c1, c2, c3 = st.columns([1.7, 1.15, 1.15], vertical_alignment="bottom")
    with c1:
        selected_label = st.selectbox("⚡ Select AI Model", list(AVAILABLE_MODELS.keys()), key="header_model")
    with c2:
        if st.button("➕ New Chat", key="header_new", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    with c3:
        if st.button("🗑️ Clear Chat", key="header_clear", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    model = AVAILABLE_MODELS[selected_label]

try:
    api_key = st.secrets["OPENROUTER_API_KEY"]
except Exception:
    api_key = ""

if not st.session_state.messages:
    st.markdown("### 👋 Welcome to Universal AI!")
    st.write("I am your personal AI assistant. Ask about programming, education, technology and general knowledge.")
    st.markdown("### 💡 Try asking")
    suggestions = ["Explain Python Programming", "What is Artificial Intelligence?", "Create a Java Calculator Program", "Explain React JS"]
    cols = st.columns(2)
    for i, suggestion in enumerate(suggestions):
        with cols[i % 2]:
            if st.button(suggestion, use_container_width=True, key=f"suggestion_{i}"):
                st.session_state.pending_prompt = suggestion
                st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Message Universal AI...")
if st.session_state.pending_prompt:
    prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if prompt:
    if not api_key:
        st.error("API key not configured. Add OPENROUTER_API_KEY to .streamlit/secrets.toml.")
    else:
        with st.chat_message("user"):
            st.markdown(prompt)
        conversation = ([{"role": "system", "content": system_prompt}]
                        + st.session_state.messages
                        + [{"role": "user", "content": prompt}])
        try:
            client = OpenAI(
                api_key=api_key,
                base_url="https://openrouter.ai/api/v1",
                default_headers={"X-Title": "Universal AI Assistant"},
                timeout=90.0,
            )
            with st.chat_message("assistant"):
                placeholder = st.empty()
                full_response = ""
                with st.spinner("🤖 AI is thinking..."):
                    stream = client.chat.completions.create(
                        model=model, messages=conversation,
                        temperature=temperature, stream=True,
                    )
                    for chunk in stream:
                        if not chunk.choices:
                            continue
                        content = chunk.choices[0].delta.content
                        if isinstance(content, str):
                            full_response += content
                            placeholder.markdown(full_response + "▌")
                if full_response:
                    placeholder.markdown(full_response)
                else:
                    placeholder.warning("The AI returned an empty response.")
            if full_response:
                st.session_state.messages.extend([
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": full_response},
                ])
        except Exception as error:
            st.error(f"AI Error: {error}")

st.divider()
st.markdown('<div class="footer">Universal AI Assistant © 2026 | Developed by Maulik</div>', unsafe_allow_html=True)
