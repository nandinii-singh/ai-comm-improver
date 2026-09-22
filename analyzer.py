"""
Core logic for the AI Technical Communication Improver.

This module builds the prompt, calls the Groq LLM API (free tier),
and parses the model's structured JSON response into a Python dict
that the Streamlit UI can render.
"""

import json
import os
import re
from groq import Groq

# ---------------------------------------------------------------------------
# Model choice: openai/gpt-oss-120b is available on Groq's free developer
# tier, strong at reasoning and structured JSON output, and fast enough for
# a live demo. (Llama 3.3 70B was moved to Groq's Enterprise-only tier and
# is no longer accessible with a regular free API key.)
# ---------------------------------------------------------------------------
MODEL_NAME = "openai/gpt-oss-120b"

SYSTEM_PROMPT = """You are an expert technical communication coach who helps \
engineering students explain technical concepts clearly and professionally \
in interviews, viva voce exams, and presentations.

You are NOT a grammar checker. Your job is to judge and improve:
- Structure (does the answer follow a logical order: definition -> \
  explanation -> example/use-case?)
- Clarity (is it easy for a listener to follow without re-reading?)
- Completeness (does it cover the key technical point without rambling \
  or leaving out something important?)
- Professional tone (does it sound like something a candidate would say \
  confidently in a real interview or viva, not a casual chat message?)
- Conciseness (no unnecessary repetition or filler)

You will be given a student's spoken/written answer to a technical \
question. Analyze it and respond with STRICT JSON ONLY, matching exactly \
this schema, with no markdown fences and no text outside the JSON object:

{
  "improved_version": "string - a rewritten, professional, well-structured version of the answer",
  "clarity_feedback": "string - 2-4 sentences on what was unclear, disorganized, or missing in the original",
  "communication_score": integer from 0 to 100,
  "score_breakdown": {
    "structure": integer 0-25,
    "clarity": integer 0-25,
    "completeness": integer 0-25,
    "professional_tone": integer 0-25
  },
  "wording_suggestions": ["string", "string", "..."],
  "follow_up_questions": ["string", "string", "..."],
  "interviewer_feedback": "string - 2-3 sentences written as if an interviewer or viva examiner is giving verbal feedback directly to the student"
}

Rules:
- wording_suggestions should have 3 to 5 concrete, specific suggestions (not generic advice like "be clearer").
- follow_up_questions should have 2 to 4 questions a real interviewer/examiner might ask next, based on what the student said.
- Keep improved_version realistically speakable in an interview (not an essay) - roughly 3 to 6 sentences.
- Scores in score_breakdown must sum to communication_score.
- Be honest and specific. If the original answer is genuinely good, say so and score it highly - do not manufacture criticism.
"""


def _get_client():
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY not set. Get a free key at https://console.groq.com/keys "
            "and set it as an environment variable or in a .env file."
        )
    return Groq(api_key=api_key)


def _extract_json(text: str) -> dict:
    """Groq's models occasionally wrap JSON in markdown fences despite
    instructions. Strip fences and grab the outermost {...} block."""
    text = text.strip()
    text = re.sub(r"^```(json)?", "", text)
    text = re.sub(r"```$", "", text)
    text = text.strip()
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError(f"Could not find JSON in model response:\n{text}")
    return json.loads(match.group(0))


def transcribe_audio(audio_bytes: bytes, filename: str = "recording.wav") -> str:
    """
    Transcribe a recorded audio clip to text using Groq's free Whisper API
    (same account/key as the analysis calls — no separate signup needed).

    Parameters
    ----------
    audio_bytes : bytes
        Raw audio bytes (e.g. from Streamlit's st.audio_input widget).
    filename : str
        Filename hint sent with the upload; the extension helps the API
        detect the audio format.

    Returns
    -------
    str : the transcribed text.
    """
    client = _get_client()

    transcription = client.audio.transcriptions.create(
        file=(filename, audio_bytes),
        model="whisper-large-v3-turbo",
    )
    return transcription.text.strip()


def analyze_answer(question: str, student_answer: str) -> dict:
    """
    Send the student's answer to Groq and return a parsed feedback dict.

    Parameters
    ----------
    question : str
        The interview/viva question the student was answering (optional
        context, can be empty string).
    student_answer : str
        The student's raw technical answer to analyze.

    Returns
    -------
    dict matching the schema described in SYSTEM_PROMPT.
    """
    if not student_answer or not student_answer.strip():
        raise ValueError("Student answer is empty.")

    client = _get_client()

    user_content = (
        f"Interview/Viva Question: {question.strip() if question else '(not specified)'}\n\n"
        f"Student's Answer:\n{student_answer.strip()}"
    )

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=0.4,
        max_tokens=1500,
    )

    raw_text = response.choices[0].message.content
    data = _extract_json(raw_text)

    # Basic defensive defaults in case the model omits a field
    data.setdefault("improved_version", "")
    data.setdefault("clarity_feedback", "")
    data.setdefault("communication_score", 0)
    data.setdefault("score_breakdown", {})
    data.setdefault("wording_suggestions", [])
    data.setdefault("follow_up_questions", [])
    data.setdefault("interviewer_feedback", "")

    return data