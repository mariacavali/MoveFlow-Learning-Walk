"""MoveFlow subject feature — simple 6-character version.

Detects the subject of study material, provides subject-flavored prompt
instructions, and renders one of six character PNGs. No hat overlays.
Never crashes the app: if an image is missing, a friendly emoji fallback
is shown instead.
"""

import base64
import html
import mimetypes
import re
from dataclasses import dataclass
from pathlib import Path


AUTO_DETECT = "Auto Detect"
MISCELLANEOUS = "miscellaneous"
GENERAL = MISCELLANEOUS  # backward-compatible alias

SUBJECT_CHOICES = [
    AUTO_DETECT,
    "Science",
    "Music",
    "Business",
    "Psychology",
    "Language",
    "Miscellaneous",
]


@dataclass(frozen=True)
class SubjectProfile:
    key: str
    label: str
    icon: str
    theme: str
    character: str
    accent: str
    keywords: tuple


SUBJECT_PROFILES = {
    "science": SubjectProfile(
        key="science",
        label="Science",
        icon="⚛",
        theme="curious, evidence-based, experimental, and discovery-focused",
        character="an enthusiastic science guide who explains causes and effects",
        accent="#0891b2",
        keywords=(
            "atom", "biology", "cell", "chemical", "chemistry", "climate",
            "dna", "ecology", "electricity", "energy", "experiment",
            "force", "genetics", "gravity", "laboratory", "molecule",
            "organism", "physics", "planet", "scientific", "species",
        ),
    ),
    "music": SubjectProfile(
        key="music",
        label="Music",
        icon="♫",
        theme="rhythmic, expressive, vivid, and easy to hear as a performance",
        character="a creative music host who uses rhythm and memorable examples",
        accent="#db2777",
        keywords=(
            "album", "artist", "beat", "chord", "composer", "composition",
            "harmony", "instrument", "lyrics", "melody", "music", "musical",
            "note", "orchestra", "piano", "rhythm", "scale", "song",
            "tempo", "vocal",
        ),
    ),
    "business": SubjectProfile(
        key="business",
        label="Business",
        icon="▥",
        theme="practical, strategic, concise, and focused on decisions and outcomes",
        character="a confident business mentor who explains trade-offs and actions",
        accent="#b45309",
        keywords=(
            "accounting", "business", "company", "consumer", "customer",
            "economics", "entrepreneur", "finance", "investment", "leadership",
            "management", "market", "marketing", "operations", "organization",
            "profit", "revenue", "sales", "strategy", "startup",
        ),
    ),
    "psychology": SubjectProfile(
        key="psychology",
        label="Psychology",
        icon="Ψ",
        theme="empathetic, reflective, practical, and grounded in human behavior",
        character="a calm psychology guide who connects concepts to everyday life",
        accent="#9333ea",
        keywords=(
            "anxiety", "attention", "behavior", "brain", "cognition",
            "cognitive", "consciousness", "development", "emotion", "habit",
            "learning", "memory", "mental", "motivation", "personality",
            "psychological", "psychology", "stress", "therapy", "trauma",
        ),
    ),
    "language": SubjectProfile(
        key="language",
        label="Language",
        icon="AΩ",
        theme="conversational, example-rich, vocabulary-aware, and pronunciation-friendly",
        character="a supportive language tutor who models natural usage",
        accent="#2563eb",
        keywords=(
            "adjective", "adverb", "alphabet", "conversation", "english",
            "french", "grammar", "language", "linguistics", "meaning",
            "noun", "paragraph", "pronunciation", "reading", "sentence",
            "spanish", "speaking", "translation", "verb", "vocabulary",
            "writing",
        ),
    ),
    MISCELLANEOUS: SubjectProfile(
        key=MISCELLANEOUS,
        label="Learning",
        icon="✦",
        theme="friendly, clear, flexible, and easy to follow while walking",
        character="an adaptable learning-walk host who explains unfamiliar topics clearly",
        accent="#d97706",
        keywords=(),
    ),
}

_MANUAL_CHOICES = {
    "science": "science",
    "music": "music",
    "business": "business",
    "psychology": "psychology",
    "language": "language",
    "miscellaneous": MISCELLANEOUS,
}


def _normalize_text(value):
    return re.sub(r"\s+", " ", value or "").strip().casefold()


def detect_subject(text):
    """Deterministic keyword scoring with word boundaries."""
    normalized = _normalize_text(text)
    if not normalized:
        return MISCELLANEOUS

    scores = {}
    for key, profile in SUBJECT_PROFILES.items():
        if key == MISCELLANEOUS:
            continue

        score = 0
        for keyword in profile.keywords:
            pattern = rf"(?<!\w){re.escape(keyword)}(?!\w)"
            occurrences = len(re.findall(pattern, normalized))
            if occurrences:
                score += min(occurrences, 3)
        scores[key] = score

    best_key = max(scores, key=scores.get)

    if scores[best_key] < 2:
        return MISCELLANEOUS

    return best_key


def resolve_subject(text, selected_subject=None):
    """Manual selection wins; otherwise auto-detect."""
    selected = _normalize_text(selected_subject)
    if selected and selected != AUTO_DETECT.casefold():
        return _MANUAL_CHOICES.get(selected, MISCELLANEOUS)
    return detect_subject(text)


def get_subject_profile(subject_key):
    return SUBJECT_PROFILES.get(
        _normalize_text(subject_key), SUBJECT_PROFILES[MISCELLANEOUS]
    )


def build_subject_prompt(subject_key):
    """Additive instructions for the podcast-script prompt."""
    profile = get_subject_profile(subject_key)
    return (
        "\n\nSUBJECT CUSTOMIZATION — preserve all existing podcast requirements:\n"
        f"Subject: {profile.label}.\n"
        f"Theme: Make the episode {profile.theme}.\n"
        f"Host character: Write as {profile.character}.\n"
        "Keep facts faithful to the source. Do not invent specialist claims. "
        "Use short spoken sentences, natural transitions, and occasional "
        "walking-friendly reflection prompts only where they fit the existing structure."
    )


def image_to_data_uri(image_path):
    """Convert a local image to a data URI. Returns '' if missing — never raises."""
    try:
        path = Path(image_path).expanduser().resolve()
        if not path.is_file():
            return ""
        mime_type, _ = mimetypes.guess_type(path.name)
        mime_type = mime_type or "image/png"
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:{mime_type};base64,{encoded}"
    except Exception:
        return ""


def build_character_html(
    image_path,
    subject_key=MISCELLANEOUS,
    walking=True,
    status="Preparing your learning walk…",
):
    """Render the subject character card. No hats, no overlays, crash-proof."""
    profile = get_subject_profile(subject_key)
    image_uri = image_to_data_uri(image_path)
    safe_status = html.escape(status)
    safe_label = html.escape(profile.label)
    safe_icon = html.escape(profile.icon)

    animation_style = ""
    if walking:
        animation_style = "animation: mf-bob 0.9s ease-in-out infinite alternate;"

    if image_uri:
        image_html = (
            f'<img src="{image_uri}" alt="MoveFlow character" '
            f'style="width: 200px; max-width: 75%; border-radius: 22px; '
            f'user-select: none; pointer-events: none; {animation_style}" />'
        )
    else:
        image_html = (
            f'<div style="font-size: 72px; {animation_style}">🚶</div>'
            f'<div style="font-size: 20px; color: #9a9890;">{safe_icon}</div>'
        )

    dots = '<span class="mf-dots"></span>' if walking else ""

    return f"""
<div style="
    text-align: center;
    padding: 20px;
    background: #ffffff;
    border: 1px solid #f0eee8;
    border-radius: 24px;
">
  <style>
    @keyframes mf-bob {{
      from {{ transform: translateY(0px); }}
      to   {{ transform: translateY(-8px); }}
    }}
    .mf-dots::after {{
      content: "";
      display: inline-block;
      width: 1.2em;
      text-align: left;
      animation: mf-dots 1.2s steps(4, end) infinite;
    }}
    @keyframes mf-dots {{
      0%   {{ content: ""; }}
      25%  {{ content: "."; }}
      50%  {{ content: ".."; }}
      75%, 100% {{ content: "..."; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      img, div {{ animation: none !important; }}
    }}
  </style>
  {image_html}
  <div style="margin-top: 12px;">
    <span style="
        display: inline-block;
        padding: 7px 14px;
        border-radius: 999px;
        background: linear-gradient(135deg, #e7c2d6, #c7d3f7);
        font-weight: 800;
        font-size: 13.5px;
        color: #211f1a;
    ">{safe_label}</span>
  </div>
  <div style="
      font-size: 13.5px;
      color: #9a9890;
      font-weight: 600;
      margin-top: 8px;
  ">{safe_status}{dots}</div>
</div>
"""


def begin_animation_html(image_path, selected_subject=None):
    """Kept for backward compatibility."""
    manual_key = resolve_subject("", selected_subject)
    if manual_key == MISCELLANEOUS:
        status = "Reading your material"
    else:
        status = f"Preparing a {get_subject_profile(manual_key).label} episode"
    return build_character_html(
        image_path, manual_key, walking=True, status=status
    )


def classify_and_render(extracted_text, selected_subject, image_path):
    """Kept for backward compatibility."""
    subject_key = resolve_subject(extracted_text, selected_subject)
    profile = get_subject_profile(subject_key)
    character = build_character_html(
        image_path,
        subject_key,
        walking=True,
        status=f"{profile.label} detected — creating your podcast",
    )
    return subject_key, build_subject_prompt(subject_key), character


def finish_animation_html(image_path, subject_key):
    """Kept for backward compatibility."""
    profile = get_subject_profile(subject_key)
    return build_character_html(
        image_path,
        profile.key,
        walking=False,
        status=f"Your {profile.label.lower()} podcast is ready",
    )
