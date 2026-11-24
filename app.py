"""
AI Technical Communication Improver — Streamlit Prototype

Run with:
    streamlit run app.py

Requires GROQ_API_KEY to be set (see README.md for the free key setup).
Optional: set APP_URL (e.g. https://your-app.streamlit.app) so share links
always use your public address.
"""

import base64
import hashlib
import html
import os
from pathlib import Path
from urllib.parse import quote

import streamlit as st
from dotenv import load_dotenv
from PIL import Image

from analyzer import analyze_answer, transcribe_audio
from share import MAX_SHARE_TOKEN_LEN, clean_result, decode_share, encode_share
from styles import CSS_THEME

load_dotenv()  # picks up GROQ_API_KEY from a local .env file if present

ASSETS = Path(__file__).parent / "assets"


def _favicon():
    """Robot mascot as the browser-tab icon; falls back to an emoji if missing."""
    try:
        return Image.open(ASSETS / "favicon.png")
    except Exception:
        return "🎓"


st.set_page_config(
    page_title="AI Technical Communication Improver",
    page_icon=_favicon(),
    layout="wide",
)

# --------------------------------------------------------------------------
# Styling
# --------------------------------------------------------------------------
# Claymorphism theme lives in styles.py (it also contains the original
# PC-only mic-button layout rules, so phones keep their original layout).
st.markdown(CSS_THEME, unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def _html(markup: str) -> str:
    """Flatten markup to one line so Markdown never mistakes it for a code block."""
    return " ".join(line.strip() for line in markup.splitlines() if line.strip())


def _esc(value) -> str:
    """Escape model/user text for safe HTML and keep its line breaks."""
    return html.escape(str(value or "")).replace("\n", "<br>")


def _int(value, default=0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _asset_b64(name: str) -> str:
    try:
        return base64.b64encode((ASSETS / name).read_bytes()).decode()
    except Exception:
        return ""


def loading_screen_html() -> str:
    """Full robot illustration shown while the answer is being analysed."""
    img = _asset_b64("robot-full.png")
    pic = f'<img src="data:image/png;base64,{img}" alt="Mascot robot thinking">' if img else "🤖"
    return _html(
        f"""
        <div class="loading-screen" role="status" aria-live="polite">
          <div class="loading-card">
            {pic}
            <div class="loading-text">Analyzing your answer<span class="dots"><i>.</i><i>.</i><i>.</i></span></div>
            <div class="pill-bar"><span class="indeterminate"></span></div>
          </div>
        </div>
        """
    )


def render_hero(compact=False):
    """Big friendly headline with floating clay props."""
    badge = "" if compact else '<div class="hero-badge">🎓 Interview &amp; viva practice</div>'
    st.markdown(
        _html(
            f"""
            <div class="hero {'compact' if compact else ''}">
              <div class="props">
                <div class="prop orb">💬</div>
                <div class="prop cloud">✨</div>
                <div class="prop ring"></div>
                <div class="prop pill">⭐</div>
              </div>
              <div class="hero-text">
                {badge}
                <h1><span class="l1">Say it clearly.</span><span class="l2">Sound like you know it.</span></h1>
                <p class="lead">Paste an answer you'd give in an interview, viva or presentation.
                Get a score, a stronger rewrite and the questions an examiner might ask next.</p>
              </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_how_it_works():
    st.markdown(
        _html(
            """
            <div class="steps-title">How it works</div>
            <div class="step s1"><div class="chip-icon">🎤</div>
              <div><b>Type or speak your answer</b><span>Tap the mic beside a field to talk instead of typing.</span></div></div>
            <div class="step s2"><div class="chip-icon">🚀</div>
              <div><b>Click Analyze my answer</b><span>It checks structure, clarity, completeness and tone.</span></div></div>
            <div class="step s3"><div class="chip-icon">🏆</div>
              <div><b>Get your score and a better answer</b><span>Plus wording tips and likely follow-up questions.</span></div></div>
            <div class="tip">💡 Add the question above for more accurate feedback. You can also share your result as a link afterwards.</div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_score(result):
    """Clay score ring, progress pill and the four-part breakdown."""
    score = max(0, min(100, _int(result.get("communication_score", 0))))
    if score >= 80:
        tier = "Interview-ready"
    elif score >= 60:
        tier = "Getting there"
    else:
        tier = "Needs more structure"

    st.markdown(
        _html(
            f"""
            <div class="clay-score">
              <div class="score-ring" style="--p:{score}">
                <div class="hole"><span class="num">{score}</span><span class="of">out of 100</span></div>
              </div>
              <div class="score-meta">
                <div class="label">Technical Communication Score</div>
                <div class="tier">{tier}</div>
                <div class="pill-bar"><span style="width:{score}%"></span></div>
              </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    breakdown = result.get("score_breakdown", {})
    if breakdown:
        parts = [
            ("b1", "Structure", "structure"),
            ("b2", "Clarity", "clarity"),
            ("b3", "Completeness", "completeness"),
            ("b4", "Tone", "professional_tone"),
        ]
        tiles = ""
        for css, label, key in parts:
            raw = breakdown.get(key, "-")
            pts = max(0, min(25, _int(raw, 0)))
            shown = html.escape(str(raw))
            tiles += (
                f'<div class="bd {css}"><div class="name">{label}</div>'
                f'<div class="val">{shown}<small>/25</small></div>'
                f'<div class="pill-bar"><span style="width:{pts / 25 * 100:.0f}%"></span></div></div>'
            )
        st.markdown(f'<div class="breakdown">{tiles}</div>', unsafe_allow_html=True)


def _card(css, icon, title, body_html):
    return _html(
        f"""
        <div class="clay-card {css}">
          <div class="card-head"><span class="chip-icon">{icon}</span>{title}</div>
          <div class="body">{body_html}</div>
        </div>
        """
    )


def _list_html(items):
    items = [i for i in (items or []) if str(i).strip()]
    if not items:
        return "<em>Nothing to show.</em>"
    return "<ul>" + "".join(f"<li>{_esc(i)}</li>" for i in items) + "</ul>"


def render_details(result):
    """Everything below the score: rewrite, feedback, suggestions, follow-ups."""
    st.markdown(
        _card("good", "✨", "Improved Version", _esc(result.get("improved_version", ""))),
        unsafe_allow_html=True,
    )
    st.markdown(
        _card("info", "💡", "Clarity Feedback", _esc(result.get("clarity_feedback", ""))),
        unsafe_allow_html=True,
    )

    sug_col, follow_col = st.columns(2)
    with sug_col:
        st.markdown(
            _card("pink", "🎯", "Wording Suggestions", _list_html(result.get("wording_suggestions"))),
            unsafe_allow_html=True,
        )
    with follow_col:
        st.markdown(
            _card("info", "❓", "Likely Follow-up Questions", _list_html(result.get("follow_up_questions"))),
            unsafe_allow_html=True,
        )

    st.markdown(
        _card("warm", "🎙️", "Interviewer/Examiner Feedback", _esc(result.get("interviewer_feedback", ""))),
        unsafe_allow_html=True,
    )


def get_base_url() -> str:
    """
    Public address of this app, used to build share links.
    Uses APP_URL if set, otherwise works it out from the request headers.
    Returns "" if it can't be determined.
    """
    configured = os.environ.get("APP_URL", "").strip()
    if configured:
        return configured.rstrip("/")
    try:
        headers = st.context.headers
        host = (headers.get("X-Forwarded-Host") or headers.get("Host") or "").split(",")[0].strip()
        if not host:
            return ""
        proto = (headers.get("X-Forwarded-Proto") or "").split(",")[0].strip()
        if not proto:
            proto = "http" if host.startswith(("localhost", "127.0.0.1")) else "https"
        return f"{proto}://{host}"
    except Exception:
        return ""


def render_share_section(question, answer, result):
    """Link + one-tap share buttons for the current result."""
    st.divider()
    st.subheader("🔗 Share this result")

    token = encode_share(question, answer, result)
    if len(token) > MAX_SHARE_TOKEN_LEN:
        st.info(
            "This answer is too long to fit in a share link. "
            "Try sharing a shorter answer."
        )
        return

    base = get_base_url()
    link = f"{base}/?s={token}"
    st.caption(
        "Send this link instead of a screenshot — anyone who opens it sees your "
        "question, answer, score and feedback. Use the copy icon at the right of the box."
    )
    st.code(link, language=None)
    if not base:
        st.warning(
            "Couldn't detect this app's web address, so the link above is incomplete. "
            "Set the `APP_URL` environment variable to your app's address to fix it."
        )

    score = result.get("communication_score", 0)
    message = f"My Technical Communication score is {score}/100. See my improved answer and feedback: {link}"
    b1, b2 = st.columns(2)
    b1.link_button(
        "Share on WhatsApp",
        f"https://wa.me/?text={quote(message)}",
        use_container_width=True,
    )
    b2.link_button(
        "Share via email",
        "mailto:?subject=" + quote("My Technical Communication Improver result")
        + "&body=" + quote(message),
        use_container_width=True,
    )


# --------------------------------------------------------------------------
# Sidebar
# --------------------------------------------------------------------------
with st.sidebar:
    if (ASSETS / "logo-full.png").exists():
        st.image(str(ASSETS / "logo-full.png"), use_container_width=True)
    else:
        st.title("Tech Comm Improver")
    st.markdown(
        "Turn a technically-correct-but-messy answer into a clear, "
        "structured, interview-ready response."
    )
    st.divider()

    st.markdown("**Example questions to try:**")
    st.code("What is DBMS?", language=None)
    st.code("Explain how a hash table works.", language=None)
    st.code("What is the difference between TCP and UDP?", language=None)

# --------------------------------------------------------------------------
# Main layout
# --------------------------------------------------------------------------

# --- Shared-link view -----------------------------------------------------
# Opening a link like  https://<app>/?s=<token>  shows that result read-only.
shared_token = st.query_params.get("s")
if shared_token:
    shared = decode_share(shared_token)
    if shared:
        render_hero(compact=True)
        st.info("👀 You're viewing a shared result.")
        if shared["question"].strip():
            st.markdown("**Question**")
            st.text(shared["question"])
        st.markdown("**Original answer**")
        st.text(shared["answer"])
        st.divider()
        render_score(shared["result"])
        st.divider()
        render_details(shared["result"])
        st.divider()
        if st.button("✏️ Try it with your own answer", type="primary"):
            st.query_params.clear()
            st.rerun()
        st.stop()
    else:
        st.warning(
            "That share link looks damaged or incomplete, so it couldn't be opened. "
            "You can still use the app below."
        )

render_hero()


def mic_field(text_widget_fn, label, session_key, audio_key, **widget_kwargs):
    """
    Render a text input/area with a compact mic button beside it. Clicking
    the mic opens a small recorder; once recorded, the transcript replaces
    the field's current text (editable afterward, same as typing).
    """
    if session_key not in st.session_state:
        st.session_state[session_key] = ""

    # The key gives this row a CSS class (st-key-microw-...) so the PC-only
    # styling above can target it without touching anything else.
    with st.container(key=f"microw-{session_key}"):
        field_col, mic_col = st.columns([12, 1])

        with mic_col:
            st.write("")  # nudges the button down to roughly align with the field
            with st.popover("🎤", use_container_width=True):
                audio_value = st.audio_input(f"Record: {label}", key=audio_key)
                if audio_value is not None:
                    audio_bytes = audio_value.getvalue()
                    audio_hash = hashlib.md5(audio_bytes).hexdigest()
                    hash_key = f"{audio_key}_hash"
                    if st.session_state.get(hash_key) != audio_hash:
                        with st.spinner("Transcribing..."):
                            try:
                                st.session_state[session_key] = transcribe_audio(audio_bytes)
                            except Exception as e:
                                st.error(f"Transcription failed: {e}")
                        st.session_state[hash_key] = audio_hash
                        st.rerun()

        with field_col:
            return text_widget_fn(label, key=session_key, **widget_kwargs)


col_left, col_right = st.columns([1, 1])

with col_left, st.container(border=True, key="input_card"):
    question = mic_field(
        st.text_input,
        "Question being answered (optional but recommended)",
        "question_text",
        "question_audio",
        placeholder="e.g. What is DBMS?",
    )

    student_answer = mic_field(
        st.text_area,
        "Your answer",
        "answer_text",
        "answer_audio",
        height=200,
        placeholder=(
            "e.g. DBMS is used for storing data and it has tables and "
            "SQL is used to get data from it..."
        ),
    )

    analyze_clicked = st.button("Analyze my answer", type="primary", use_container_width=True)

# Right column: a short guide until a result exists, then the score.
with col_right:
    right_slot = st.empty()

if analyze_clicked:
    if not os.environ.get("GROQ_API_KEY"):
        st.error(
            "No API key found. Add your free key to a `.env` file in this "
            "folder as `GROQ_API_KEY=your_key_here`, then restart the app."
        )
    elif not student_answer.strip():
        st.warning("Please type an answer to analyze.")
    else:
        loading_slot = st.empty()
        loading_slot.markdown(loading_screen_html(), unsafe_allow_html=True)
        try:
            analysis = analyze_answer(question, student_answer)
            # Saved so the result survives reruns (e.g. clicking Share).
            st.session_state["last_result"] = {
                "question": question.strip(),
                "answer": student_answer.strip(),
                "result": clean_result(analysis),
            }
        except Exception as e:
            st.error(f"Something went wrong: {e}")
        finally:
            loading_slot.empty()

last = st.session_state.get("last_result")

if last:
    with right_slot.container():
        render_score(last["result"])
    st.divider()
    render_details(last["result"])
    render_share_section(last["question"], last["answer"], last["result"])
else:
    # Fills the empty right side on PC; hidden on phones via CSS above.
    with right_slot.container(border=True, key="info_panel"):
        render_how_it_works()
