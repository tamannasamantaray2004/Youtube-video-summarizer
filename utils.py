"""Small helpers for the YouTube Summarizer app (no Streamlit dependency)."""

import re
from urllib.parse import parse_qs, urlparse

_YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtube-nocookie.com",
    "www.youtube-nocookie.com",
    "youtu.be",
}

_VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")
_ID_AT_START = re.compile(r"^([A-Za-z0-9_-]{11})(?:[/?&#]|$)")


def _clean_id(raw):
    """Return an 11-character video id from the start of *raw*, or None."""
    if not raw:
        return None
    raw = raw.strip()
    match = _ID_AT_START.match(raw)
    if match and _VIDEO_ID.fullmatch(match.group(1)):
        return match.group(1)
    return None


def extract_video_id(link):
    """Extract a video id from common YouTube URL forms (or a bare id).

    Handles watch URLs, youtu.be links, /shorts/, /embed/, /live/,
    extra query parameters in any order, and bare 11-character ids.
    Returns None when nothing valid is found.
    """
    if not isinstance(link, str) or not link.strip():
        return None

    candidate = link.strip()
    if not re.match(r"^https?://", candidate, re.IGNORECASE):
        candidate = "https://" + candidate

    parsed = urlparse(candidate)
    host = (parsed.hostname or "").lower()

    if host == "youtu.be":
        return _clean_id(parsed.path.lstrip("/"))

    if host in _YOUTUBE_HOSTS:
        path = parsed.path
        for prefix in ("/shorts/", "/embed/", "/live/", "/v/"):
            if path.startswith(prefix):
                return _clean_id(path[len(prefix) :])

        values = parse_qs(parsed.query).get("v")
        if values:
            return _clean_id(values[0])
        return None

    # A bare video id typed directly into the box.
    return _clean_id(link.strip())


def normalize_watch_url(video_id):
    """Build a canonical watch URL, useful for stable embeds/caching."""
    return f"https://www.youtube.com/watch?v={video_id}"
