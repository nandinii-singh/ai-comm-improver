"""
AI Technical Communication Improver — Streamlit Prototype

Run with:
    streamlit run app.py

Requires GROQ_API_KEY to be set (see README.md for the free key setup).
"""

import hashlib
import os
import streamlit as st
from dotenv import load_dotenv
from analyzer import analyze_answer, transcribe_audio

load_dotenv()  # picks up GROQ_API_KEY from a local .env file if present

st.set_page_config(
    page_title="AI Technical Communication Improver",
    page_icon="🎤",
    layout="wide",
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
st.markdown(
    "Paste a technical answer you'd give in an **interview, viva, or "
    "presentation** — get structured feedback on how to say it better."
)

col_left, col_right = st.columns([1, 1])

with col_left:
    question = st.text_input(
        "Question being answered (optional but recommended)",
        placeholder="e.g. What is DBMS?",
    )

    input_mode = st.radio(
        "How do you want to answer?",
        ["Type", "Record voice"],
        horizontal=True,
    )

    if input_mode == "Record voice":
        audio_value = st.audio_input("Record your answer")

        if audio_value is not None:
            audio_bytes = audio_value.getvalue()
            audio_hash = hashlib.md5(audio_bytes).hexdigest()

            # Only transcribe once per new recording — not on every rerun.
            if st.session_state.get("last_audio_hash") != audio_hash:
                with st.spinner("Transcribing your recording..."):
                    try:
                        transcript = transcribe_audio(audio_bytes)
                        st.session_state["voice_transcript"] = transcript
                    except Exception as e:
                        st.error(f"Transcription failed: {e}")
                        st.session_state["voice_transcript"] = ""
                st.session_state["last_audio_hash"] = audio_hash
                # Reset the text box so it picks up the fresh transcript.
                st.session_state.pop("voice_answer_box", None)

        student_answer = st.text_area(
            "Review & edit the transcribed text before analyzing",
            value=st.session_state.get("voice_transcript", ""),
            height=200,
            key="voice_answer_box",
        )
    else:
        student_answer = st.text_area(
            "Your answer",
            height=200,
            placeholder=(
                "e.g. DBMS is used for storing data and it has tables and "
                "SQL is used to get data from it..."
            ),
            key="typed_answer_box",
        )

    analyze_clicked = st.button("Analyze my answer", type="primary", use_container_width=True)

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
                result = analyze_answer(question, student_answer)
            except Exception as e:
                st.error(f"Something went wrong: {e}")
                result = None

        if result:
            with col_right:
                score = result.get("communication_score", 0)
                st.metric("Technical Communication Score", f"{score}/100")
                st.progress(min(max(score, 0), 100) / 100)

                breakdown = result.get("score_breakdown", {})
                if breakdown:
                    b1, b2, b3, b4 = st.columns(4)
                    b1.metric("Structure", f"{breakdown.get('structure', '-')}/25")
                    b2.metric("Clarity", f"{breakdown.get('clarity', '-')}/25")
                    b3.metric("Completeness", f"{breakdown.get('completeness', '-')}/25")
                    b4.metric("Tone", f"{breakdown.get('professional_tone', '-')}/25")

            st.divider()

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