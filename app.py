"""
AI Technical Communication Improver — Streamlit Prototype

Run with:
    streamlit run app.py

Requires GROQ_API_KEY to be set (see README.md for the free key setup).
Optional: set APP_URL (e.g. https://your-app.streamlit.app) so share links
always use your public address.
"""

import hashlib
import os
from urllib.parse import quote

import streamlit as st
from dotenv import load_dotenv

from analyzer import analyze_answer, transcribe_audio
from share import MAX_SHARE_TOKEN_LEN, clean_result, decode_share, encode_share

load_dotenv()  # picks up GROQ_API_KEY from a local .env file if present

st.set_page_config(
    page_title="AI Technical Communication Improver",
    page_icon="🎤",
    layout="wide",
)

# --------------------------------------------------------------------------
# Styling
# --------------------------------------------------------------------------
# Everything below sits inside a min-width media query, so it only applies on
# screens wider than 640px (Streamlit's own breakpoint for stacking columns).
# On phones the original layout is left completely untouched.
st.markdown(
    """
    <style>
    @media (min-width: 641px) {
        /* Question/answer row: field takes the space, mic is a fixed square */
        [class*="st-key-microw-"] [data-testid="stHorizontalBlock"] {
            gap: 0.5rem;
            align-items: flex-start;
            flex-wrap: nowrap;
        }
        [class*="st-key-microw-"] [data-testid="stColumn"]:first-child,
        [class*="st-key-microw-"] [data-testid="column"]:first-child {
            flex: 1 1 0% !important;
            width: auto !important;
            min-width: 0 !important;
        }
        [class*="st-key-microw-"] [data-testid="stColumn"]:last-child,
        [class*="st-key-microw-"] [data-testid="column"]:last-child {
            flex: 0 0 2.75rem !important;
            width: 2.75rem !important;
            min-width: 2.75rem !important;
        }

        /* Mic button: standard 2.5rem square showing only the emoji */
        [class*="st-key-microw-"] [data-testid="stPopover"] {
            width: 2.75rem;
            margin-top: 0.7rem; /* lines it up with the input box, not its label */
        }
        [class*="st-key-microw-"] [data-testid="stPopover"] button {
            width: 2.75rem !important;
            min-width: 2.75rem !important;
            height: 2.5rem;
            min-height: 2.5rem;
            padding: 0 !important;
            justify-content: center;
            font-size: 1.15rem;
        }
        /* hide the dropdown chevron that was showing as a bare "down arrow" */
        [class*="st-key-microw-"] [data-testid="stPopover"] button [data-testid="stIconMaterial"],
        [class*="st-key-microw-"] [data-testid="stPopover"] button svg {
            display: none !important;
        }
    }

    /* The right-hand info panel only exists to fill the empty side on PC */
    @media (max-width: 640px) {
        [data-testid="stElementContainer"]:has(> .st-key-info_panel),
        .st-key-info_panel {
            display: none !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def render_score(result):
    """Score metric, progress bar and the four-part breakdown."""
    score = result.get("communication_score", 0)
    try:
        score = int(score)
    except (TypeError, ValueError):
        score = 0

    st.metric("Technical Communication Score", f"{score}/100")
    st.progress(min(max(score, 0), 100) / 100)

    breakdown = result.get("score_breakdown", {})
    if breakdown:
        b1, b2, b3, b4 = st.columns(4)
        b1.metric("Structure", f"{breakdown.get('structure', '-')}/25")
        b2.metric("Clarity", f"{breakdown.get('clarity', '-')}/25")
        b3.metric("Completeness", f"{breakdown.get('completeness', '-')}/25")
        b4.metric("Tone", f"{breakdown.get('professional_tone', '-')}/25")


def render_details(result):
    """Everything below the score: rewrite, feedback, suggestions, follow-ups."""
    st.subheader("Improved Version")
    st.success(result.get("improved_version", ""))

    st.subheader("Clarity Feedback")
    st.info(result.get("clarity_feedback", ""))

    sug_col, follow_col = st.columns(2)
    with sug_col:
        st.subheader("Wording Suggestions")
        for s in result.get("wording_suggestions", []):
            st.markdown(f"- {s}")
    with follow_col:
        st.subheader("Likely Follow-up Questions")
        for q in result.get("follow_up_questions", []):
            st.markdown(f"- {q}")

    st.subheader("Interviewer/Examiner Feedback")
    st.warning(result.get("interviewer_feedback", ""))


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
    st.title("🎤 Tech Comm Improver")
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
st.title("AI Technical Communication Improver")

# --- Shared-link view -----------------------------------------------------
# Opening a link like  https://<app>/?s=<token>  shows that result read-only.
shared_token = st.query_params.get("s")
if shared_token:
    shared = decode_share(shared_token)
    if shared:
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

st.markdown(
    "Paste a technical answer you'd give in an **interview, viva, or "
    "presentation** — get structured feedback on how to say it better."
)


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

with col_left:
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
        with st.spinner("Analyzing your answer..."):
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
        st.markdown("#### How it works")
        st.markdown(
            "1. Type your answer, or tap 🎤 to speak it\n"
            "2. Click **Analyze my answer**\n"
            "3. Get a score out of 100, a stronger rewrite, wording tips "
            "and the follow-up questions an examiner might ask"
        )
        st.caption(
            "💡 Add the question above for more accurate feedback. "
            "You can also share your result as a link afterwards."
        )
