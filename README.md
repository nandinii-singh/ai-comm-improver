# AI Technical Communication Improver

A mini project that helps engineering students turn technically-correct-but-poorly-explained
answers into clear, structured, professional responses — built for interview, viva, and
presentation prep.

Given a student's raw answer (e.g. *"DBMS is used for storing data and it has tables and
SQL is used to get data from it..."*), the tool returns:

- **Improved version** — a professional, well-structured rewrite
- **Clarity feedback** — what was unclear or poorly organized
- **Technical communication score** (0–100, with a structure/clarity/completeness/tone breakdown)
- **Wording suggestions** — specific phrasing improvements
- **Follow-up questions** — what a real interviewer/examiner might ask next
- **Interviewer-style feedback** — verbal-style feedback as if from an examiner

---

## 1. Get a free Groq API key

Groq gives free API access to fast open models (we use Llama 3.3 70B).

1. Go to https://console.groq.com/keys
2. Sign in (Google/GitHub login works)
3. Click **Create API Key**, copy it

No credit card, no cost — the free tier's rate limits are more than enough for a project demo.

## 2. Install dependencies

```bash
cd ai-comm-improver
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Set your API key

Either:

- Copy `.env.example` to `.env` and paste your key in, **or**
- Just paste the key directly into the sidebar text box when the app opens (fine for a demo)

```bash
cp .env.example .env
# then edit .env and paste your key
```

## 4. Run the app

```bash
streamlit run app.py
```

This opens the prototype in your browser at `http://localhost:8501`.

---

## Project structure

```
ai-comm-improver/
├── app.py            # Streamlit UI (the prototype students/examiners will see)
├── analyzer.py        # Core logic: prompt design + Groq API call + response parsing
├── requirements.txt   # Python dependencies
├── .env.example        # Template for your API key
└── README.md
```

## How it works (for your report/viva)

1. The student types a question (optional) and their raw answer into the UI.
2. `analyzer.py` sends both to Groq's `llama-3.3-70b-versatile` model with a carefully
   engineered **system prompt** that instructs it to act as a technical communication coach —
   judging structure, clarity, completeness, and professional tone (explicitly *not* grammar).
3. The model is instructed to return **strict JSON** matching a fixed schema, so the output is
   always structured the same way regardless of what the student typed.
4. `app.py` parses that JSON and renders it as score cards, an improved answer, and lists of
   suggestions/follow-ups in the Streamlit UI.

## Ideas for extending this (good "future scope" section for your report)

- Voice input (speech-to-text) so students can literally speak their answer, closer to a real interview
- A history/dashboard tracking a student's score over multiple practice sessions
- Subject-specific modes (DBMS, OS, Networks, OOP) with tailored evaluation criteria
- Multi-turn mock interview mode where the AI asks the generated follow-up questions live
