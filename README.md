# AI Technical Communication Improver

A tool that helps engineering students turn technically-correct-but-poorly-explained
answers into clear, structured, professional responses — built for interview, viva,
and presentation preparation.

## Overview

Given a student's raw answer to a technical question (e.g. *"DBMS is used for storing
data and it has tables and SQL is used to get data from it..."*), the system returns:

- **Improved version** — a professional, well-structured rewrite
- **Clarity feedback** — what was unclear or poorly organized in the original
- **Technical communication score** (0–100), broken down by structure, clarity,
  completeness, and professional tone
- **Wording suggestions** — specific, actionable phrasing improvements
- **Likely follow-up questions** — what a real interviewer/examiner might ask next
- **Interviewer-style feedback** — verbal-style feedback as if from an examiner

The tool deliberately does not act as a grammar checker. It evaluates structure,
clarity, completeness, and professional tone — the qualities that actually matter
in a live interview or viva setting.

## Tech Stack

- **Frontend:** Streamlit
- **AI Model:** Groq API (`openai/gpt-oss-120b`)
- **Language:** Python

## Project Structure

```
ai-comm-improver/
├── app.py              # Streamlit UI
├── analyzer.py          # Prompt design, API call, response parsing
├── requirements.txt      # Python dependencies
├── .env.example          # Template for the API key
└── README.md
```

## Setup & Installation

1. Get a free API key at https://console.groq.com/keys
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and add your key
4. Run the app:
   ```
   streamlit run app.py
   ```

## Future Scope

- Voice input (speech-to-text) for a closer-to-real interview experience
- A history/dashboard tracking score trends across multiple practice sessions
- Subject-specific evaluation modes (DBMS, OS, Networks, OOP)
- Multi-turn mock interview mode using the generated follow-up questions
- A "Share result" option to send the improved answer and score directly to
  WhatsApp, email, or notes via the browser's native share sheet
