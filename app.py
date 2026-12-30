import os
import base64

import streamlit as st
from dotenv import load_dotenv
from google import genai
from youtube_transcript_api import (
    YouTubeTranscriptApi,
    TranscriptsDisabled,
    VideoUnavailable,
    NoTranscriptFound,
    InvalidVideoId,
    CouldNotRetrieveTranscript,
)

from utils import extract_video_id, normalize_watch_url

# ---------- setup ----------
MODEL_NAME = "gemini-3.5-flash-lite"
MAX_TRANSCRIPT_CHARS = 400_000  # guard against absurdly long transcripts


def get_api_key():
    """Look for the key in Streamlit secrets, then env var, then api.env."""
    try:
        secret_key = st.secrets.get("GEMINI_API_KEY")
        if secret_key:
            return str(secret_key)
    except Exception:
        pass  # no secrets.toml yet

    env_key = os.getenv("GEMINI_API_KEY")
    if env_key:
        return env_key

    if os.path.exists("api.env"):
        load_dotenv("api.env")
        return os.getenv("GEMINI_API_KEY")
    return None


API_KEY = get_api_key()
client = genai.Client(api_key=API_KEY) if API_KEY else None

# ---------- images (all inside the folder called images) ----------
LOGO_FILES = ["images/youtube.png", "images/images.jpg"]  # first one found is used
BG_FILES = ["images/bg.jpg", "images/bg.png"]             # optional background


def find_file(paths):
    for path in paths:
        if os.path.exists(path):
            return path
    return None


def img_to_base64(path):
    with open(path, "rb") as file:
        return base64.b64encode(file.read()).decode()


def mime_of(path):
    return "image/png" if path.lower().endswith(".png") else "image/jpeg"


logo_path = find_file(LOGO_FILES)

# must be the first Streamlit command
st.set_page_config(
    page_title="YouTube Video Summarizer",
    page_icon=logo_path or "▶",
    layout="centered",
)

# ---------- background ----------
bg_css = "background: radial-gradient(circle at 50% 30%, #3a0b0b 0%, #0f0f0f 65%);"
bg_path = find_file(BG_FILES)
if bg_path:
    bg_css = (
        "background-image: linear-gradient(rgba(0,0,0,0.65), rgba(0,0,0,0.65)), "
        f'url("data:{mime_of(bg_path)};base64,{img_to_base64(bg_path)}"); '
        "background-size: cover; background-position: center; background-attachment: fixed;"
    )

style = """
<style>
.stApp { BG_CSS }
[data-testid="stHeader"] {background: transparent;}

.title-row {display: flex; align-items: center; justify-content: center; gap: 14px;}
.title-row img {height: 52px; border-radius: 8px;}
.title-text {font-size: 42px; font-weight: 800;
             background: linear-gradient(90deg, #ff0000, #ff6a4b);
             -webkit-background-clip: text; -webkit-text-fill-color: transparent;}
.subtitle {text-align: center; color: #c5c8d0; margin-bottom: 25px;}

/* one styled container is used for the summary; model text stays as Markdown */
[data-testid="stContainer"] {background: rgba(20, 20, 20, 0.88);
                             padding: 20px; border-radius: 12px;
                             border-left: 5px solid #ff0000; color: #f1f1f1;}

div.stButton > button, div.stDownloadButton > button {width: 100%; background: #ff0000;
    color: white; border-radius: 10px; font-weight: 600; border: none;}
div.stButton > button:hover, div.stDownloadButton > button:hover {background: #cc0000; color: white;}
</style>
"""
st.markdown(style.replace("BG_CSS", bg_css), unsafe_allow_html=True)


# ---------- functions ----------
@st.cache_data(show_spinner=False, ttl=86400)
def fetch_transcript(video_id):
    """Return (text, language_name, is_generated) for a video."""
    api = YouTubeTranscriptApi()
    available = api.list(video_id)

    try:
        chosen = available.find_manually_created_transcript(["en"])
    except NoTranscriptFound:
        try:
            chosen = available.find_generated_transcript(["en"])
        except NoTranscriptFound:
            chosen = next(iter(available))  # any available language

    snippets = chosen.fetch()
    text = " ".join(snippet.text for snippet in snippets)
    return text, getattr(chosen, "language", "unknown"), bool(getattr(chosen, "is_generated", False))


@st.cache_data(show_spinner=False, ttl=7 * 86400)
def make_summary(text):
    prompt = (
        "You summarize YouTube videos for a busy reader. "
        "Using ONLY the transcript below, write in English:\n"
        "1. A short paragraph (3-4 sentences) covering the main idea.\n"
        "2. Then exactly 5 key points as a Markdown bullet list, each one clear and concise.\n"
        "Do not invent facts that are not in the transcript. "
        "Use plain Markdown only — no HTML.\n\n"
        "TRANSCRIPT:\n"
        + text[:MAX_TRANSCRIPT_CHARS]
    )
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    if not getattr(response, "text", None):
        raise RuntimeError("Gemini returned an empty response. Please try again.")
    return response.text


# ---------- title with icon beside it ----------
if logo_path:
    logo_html = f'<img src="data:{mime_of(logo_path)};base64,{img_to_base64(logo_path)}">'
else:
    logo_html = '<span style="font-size:42px;color:#ff0000;">▶</span>'

st.markdown(
    f'<div class="title-row">{logo_html}<span class="title-text">YouTube Video Summarizer</span></div>',
    unsafe_allow_html=True,
)
st.markdown('<div class="subtitle">Turn any long video into a quick summary</div>', unsafe_allow_html=True)

# ---------- main page ----------
link = st.text_input("🔗 Paste a YouTube link", placeholder="https://www.youtube.com/watch?v=...")

if st.button("✨ Summarize", use_container_width=True):
    if not API_KEY:
        st.error("API key not found.")
        st.info(
            "Add `GEMINI_API_KEY` to `.streamlit/secrets.toml` "
            "(see `.streamlit/secrets.toml.example`), set it as an environment variable, "
            "or keep it in `api.env`."
        )
    elif not link.strip():
        st.warning("Please paste a YouTube link first.")
    else:
        video_id = extract_video_id(link)
        if video_id is None:
            st.warning("Please paste a valid YouTube link (watch, youtu.be, shorts, embed, or live).")
        else:
            try:
                with st.spinner("Getting captions..."):
                    transcript, language, generated = fetch_transcript(video_id)
                with st.spinner("Writing summary..."):
                    result = make_summary(transcript)

                st.success("Done!")
                st.video(normalize_watch_url(video_id))
                st.caption(
                    f"Transcript language: {language}"
                    + (" (auto-generated)" if generated else "")
                )
                if len(transcript) > MAX_TRANSCRIPT_CHARS:
                    st.info(
                        "This transcript was unusually long; only the first "
                        f"{MAX_TRANSCRIPT_CHARS:,} characters were summarized."
                    )

                st.subheader("📄 Summary")
                with st.container():
                    st.markdown(result)

                st.download_button(
                    "⬇️ Download summary",
                    data=result,
                    file_name="summary.txt",
                    mime="text/plain",
                )

                with st.expander("Show full transcript"):
                    st.write(transcript)

            except TranscriptsDisabled:
                st.error("Captions are disabled for this video, so there is nothing to summarize.")
            except VideoUnavailable:
                st.error("This video is unavailable (private, removed, or region-blocked).")
            except NoTranscriptFound:
                st.error("No captions were found for this video.")
            except InvalidVideoId:
                st.error("That video ID doesn't look valid. Check the link and try again.")
            except CouldNotRetrieveTranscript as err:
                st.error(f"Couldn't retrieve captions: {err}")
            except Exception as err:
                message = str(err)
                if "quota" in message.lower() or "rate" in message.lower():
                    st.error("Gemini is rate-limited or out of quota. Please try again later.")
                else:
                    st.error("Could not summarize: " + message)
