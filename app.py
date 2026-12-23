import html

import base64
from pathlib import Path

import streamlit as st

from analyzer import analyze_bias, detect_language, extract_article, translate_to_english
from predict import predict_news
from generator import generate_fake_headline, generate_fake_article

# -------------------- PAGE CONFIG --------------------

st.set_page_config(
    page_title="VeriNews AI | News Analysis",
    page_icon="📰",
    layout="wide"
)

# -------------------- HEADER --------------------

def art(name):
    data = base64.b64encode(Path(__file__).with_name("assets").joinpath(name).read_bytes())
    return f"data:image/svg+xml;base64,{data.decode()}"


css = """
<style>
.stApp {background:url(BG) center/cover fixed;}
[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:1180px; background:rgba(248,250,252,.94); border-radius:32px; padding:28px; margin:56px auto 24px;}
.top {display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;}
.top b {font-size:1.9rem; color:#334155;}
.top span {background:#334155; color:#fff; border-radius:99px; padding:10px 22px;}
.st-key-hello, .st-key-form, .st-key-gen {background:#fff; border-radius:24px; padding:22px;}
.side {border-radius:24px; min-height:540px; background:url(SIDE) center/cover; display:flex; align-items:flex-end; padding:16px;}
.side div {background:#fff; color:#1f2937; border-radius:18px; padding:18px;}
.stTabs [role="tablist"] {gap:12px; border:0;}
.stTabs [role="tab"] {flex:1; height:62px; justify-content:center; border-radius:99px;}
.stTabs [role="tab"]:nth-of-type(1) {background:#4c6a92;}
.stTabs [role="tab"]:nth-of-type(2) {background:#9a7286;}
.stTabs [role="tab"] p {color:#fff; font-size:1.25rem; font-weight:700;}
.stTabs [role="tab"][aria-selected="false"] {opacity:.55;}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {display:none;}
.stButton button {background:#334155; color:#fff; border-radius:99px; min-height:52px;}
.stButton button:hover {background:#4c6a92; color:#fff;}
</style>
<div class="top"><b>📰 VeriNews AI</b><span>Detect • Analyse • Understand</span></div>
"""
st.markdown(css.replace("BG", art("bg.svg")).replace("SIDE", art("side.svg")), unsafe_allow_html=True)

analyse_tab, make_tab = st.tabs(["🔍 News Analyser", "✨ News Generator"])

with analyse_tab:
    hello, form, picture = st.columns([1, 1.6, 1])
    with hello, st.container(key="hello"):
        st.subheader("Hello! What news are you checking?")
        st.write("English, Hindi and Punjabi are supported.")
        source = st.radio("How will you add it?", ["Paste text", "News URL"])
    with form, st.container(key="form"):
        st.subheader("Your news article")
        value = st.text_area("Article text", height=220) if source == "Paste text" else st.text_input("Article URL")
        want_bias = st.checkbox("Political and media bias (uses Gemini)")
        clicked = st.button("🔍 Analyse News", use_container_width=True)
    picture.markdown('<div class="side"><div><b>Read before you share</b><br>Check the writing style and bias of a story.</div></div>', unsafe_allow_html=True)

    if clicked:
        try:
            if not value.strip():
                raise ValueError("Please enter some text or a link.")
            text = value
            if source == "News URL":
                with st.spinner("Reading the page..."):
                    article = extract_article(value.strip())
                st.subheader(article["title"] or "Untitled")
                st.text(f"Publisher: {article['publisher']}   Date: {article['date'] or 'not found'}")
                text = article["text"]
                with st.expander("Extracted text"):
                    st.text(text)

            language = detect_language(text)
            if language == "Unsupported":
                raise ValueError("Only English, Hindi and Punjabi are supported.")
            st.markdown("#### Analysis results")
            st.write(f"**Detected language:** {language}")

            try:
                english = text
                if language != "English":
                    with st.spinner("Translating..."):
                        english = translate_to_english(text)
                    st.warning("Result is based on a machine translation, so it is less reliable.")
                    with st.expander("English translation"):
                        st.text(english)
                label, confidence = predict_news(english)
                if confidence is None:
                    st.warning(label)
                else:
                    (st.success if "Real" in label else st.error)(label)
                    st.metric("🎯 Prediction Confidence", f"{confidence:.2f}%")
                    st.progress(min(int(confidence), 100))
                    col1, col2 = st.columns(2)
                    col1.metric("📝 Words", len(text.split()))
                    col2.metric("🔠 Characters", len(text))
                    st.caption("The model judges writing style. It does not check facts.")
            except ValueError as error:
                st.error(str(error))

            if want_bias:
                with st.spinner("Checking bias..."):
                    bias = analyze_bias(text, language)
                left, right = st.columns(2)
                left.metric("Political leaning", bias["political_leaning"])
                right.metric("Media bias", bias["media_bias"])
                st.text(bias["reason"])
                for item in bias["evidence"]:
                    st.text(f"• “{item['quote']}” : {item.get('issue', '')}")
                st.caption("AI opinion, not a measured or verified rating.")
        except ValueError as error:
            st.error(str(error))


with make_tab, st.container(key="gen"):
    st.header("Create Fictional News")
    st.caption("AI-written examples for learning how misleading news can sound. Not real reporting.")

    st.markdown("#### 1. Choose a topic")
    topic = st.text_input(
        "🎯 Topic",
        placeholder="Example: Artificial Intelligence"
    )

    st.markdown("#### 2. Choose format and tone")
    generation_type = st.radio(
        "Generation Type",
        ["Headline", "Short News Article"],
        horizontal=True
    )

    tone = st.selectbox(
        "Tone",
        [
            "Shocking",
            "Clickbait",
            "Neutral",
            "Professional"
        ]
    )

    if st.button("✨ Generate", use_container_width=True):

        if topic.strip() == "":
            st.warning("Please enter a topic.")

        else:

            with st.spinner("Generating..."):
                if generation_type == "Headline":
                    content = generate_fake_headline(topic, tone)
                else:
                    content = generate_fake_article(topic, tone)

            # Check if generation failed
            if content.startswith("⚠️"):

                st.error(content)

            else:

                st.success("✅ Content Generated Successfully")

                st.markdown("### 📰 Generated Content")

                st.markdown(
                    f"""
            <div style="
            padding:20px;
            border-radius:10px;
            background-color:#ffffff;
            border-left:6px solid #ff9800;
            font-size:20px;
            font-weight:500;
            color:#000000;
            line-height:1.7;
            white-space:pre-wrap;">

            {html.escape(content)}

            </div>
            """,
                    unsafe_allow_html=True,
                )

                st.warning(
                    "⚠️ This content is AI-generated and intended only for educational purposes."
                )
