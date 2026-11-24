"""
Claymorphism theme for the AI Technical Communication Improver.

Clay look = chunky rounded shapes + a soft light from the top-left:
  - a coloured drop shadow underneath (the object sits on the page)
  - a white inset highlight top-left (the surface is puffy)
  - a tinted inset shadow bottom-right (the surface curves away)
Inputs do the reverse (pressed-in "wells"), buttons squash when clicked.

Everything lives in CSS_THEME so app.py stays about layout and logic.
"""

CSS_THEME = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@400;600;700;800&display=swap');

:root {
    --ink: #2B1B5E;
    --ink-soft: #6B5B9A;
    --violet: #6D3BFF;
    --violet-light: #9B8CFF;
    --pink: #FF6B9D;
    --pink-light: #FFB3CE;
    --peach: #FFCBA4;
    --sky: #B5D3FF;
    --mint: #BDF0D8;
    --white: #FFFFFF;

    --r-lg: 34px;
    --r-md: 24px;
    --r-sm: 18px;

    --clay-out:
        14px 18px 34px rgba(122, 60, 170, 0.28),
        -10px -10px 24px rgba(255, 255, 255, 0.80),
        inset -7px -9px 16px rgba(150, 90, 210, 0.16),
        inset 7px 9px 16px rgba(255, 255, 255, 0.95);
    --clay-out-sm:
        8px 10px 20px rgba(122, 60, 170, 0.26),
        -6px -6px 14px rgba(255, 255, 255, 0.75),
        inset -4px -5px 10px rgba(150, 90, 210, 0.16),
        inset 4px 5px 10px rgba(255, 255, 255, 0.95);
    --clay-in:
        inset 7px 8px 14px rgba(150, 90, 210, 0.22),
        inset -6px -6px 12px rgba(255, 255, 255, 0.95);
}

/* ---------- Page ---------- */
html, body, [data-testid="stApp"], [class*="css"] {
    font-family: 'Nunito', system-ui, sans-serif;
    color: var(--ink);
}
[data-testid="stApp"] {
    background:
        radial-gradient(circle at 12% 8%, rgba(190, 160, 255, 0.55) 0, transparent 38%),
        radial-gradient(circle at 92% 30%, rgba(255, 200, 160, 0.55) 0, transparent 34%),
        radial-gradient(circle at 20% 95%, rgba(181, 211, 255, 0.70) 0, transparent 40%),
        linear-gradient(165deg, #FFD9E8 0%, #FFB8D0 45%, #E2B8FF 100%);
    background-attachment: fixed;
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"], .block-container {
    padding-top: 2.5rem;
    max-width: 1180px;
}

h1, h2, h3, h4 {
    font-family: 'Fredoka', 'Nunito', sans-serif !important;
    color: var(--ink);
    letter-spacing: -0.01em;
}
h3 { margin-top: 0.6rem; }

/* ---------- Hero ---------- */
.hero {
    position: relative;
    padding: 1.2rem 0 2.2rem;
}
.hero.compact { padding-bottom: 1rem; }
.hero-text { position: relative; z-index: 2; max-width: 700px; }
.hero h1 {
    font-size: clamp(2.3rem, 5.2vw, 3.9rem);
    line-height: 1.05;
    margin: 0 0 1rem;
    padding: 0;
    font-weight: 700;
    text-wrap: balance;
}
.hero h1 .l1 { color: var(--violet); display: block; }
.hero h1 .l2 { color: var(--ink); display: block; }
.hero p.lead {
    font-size: 1.15rem;
    line-height: 1.55;
    color: var(--ink-soft);
    font-weight: 600;
    max-width: 30em;
    margin: 0;
}
.hero-badge {
    display: inline-flex; align-items: center; gap: .5rem;
    padding: .45rem 1rem;
    border-radius: 999px;
    background: var(--white);
    box-shadow: var(--clay-out-sm);
    font-family: 'Fredoka', sans-serif;
    font-weight: 600; font-size: .95rem; color: var(--violet);
    margin-bottom: 1.1rem;
}

/* Floating clay props on the right of the hero */
.props { position: absolute; inset: 0; z-index: 1; pointer-events: none; }
.prop {
    position: absolute;
    display: flex; align-items: center; justify-content: center;
    animation: bob 6s ease-in-out infinite;
}
.prop.orb {
    width: 150px; height: 150px; right: 6%; top: 4%;
    border-radius: 50%;
    background: radial-gradient(circle at 30% 28%, #FFFFFF 0, #D9CCFF 28%, #8B6CFF 78%, #6D3BFF 100%);
    box-shadow: 18px 22px 36px rgba(90, 40, 190, .35), inset -10px -12px 22px rgba(60, 20, 160, .35), inset 8px 10px 18px rgba(255,255,255,.8);
    font-size: 3.4rem;
}
.prop.ring {
    width: 96px; height: 96px; right: 30%; top: 58%;
    border-radius: 50%;
    border: 24px solid #FFE0EE;
    box-shadow: 10px 14px 24px rgba(200, 60, 120, .32), inset 4px 5px 10px rgba(255,255,255,.9), inset -5px -6px 10px rgba(255, 107, 157, .45);
    background: transparent;
    animation-delay: -2s;
}
.prop.pill {
    width: 118px; height: 56px; right: 2%; top: 64%;
    border-radius: 999px;
    background: linear-gradient(160deg, #FFE2C8, #FFB98A);
    box-shadow: 10px 14px 24px rgba(200, 110, 40, .32), inset -5px -6px 12px rgba(220, 120, 50, .35), inset 5px 6px 12px rgba(255,255,255,.9);
    font-size: 1.5rem;
    animation-delay: -4s;
}
.prop.cloud {
    width: 108px; height: 108px; right: 38%; top: 6%;
    border-radius: 42% 58% 55% 45% / 50% 45% 55% 50%;
    background: linear-gradient(160deg, #D5FFEE, #8FE3C0);
    box-shadow: 10px 14px 24px rgba(40, 150, 110, .30), inset -6px -8px 14px rgba(40, 150, 110, .30), inset 6px 8px 14px rgba(255,255,255,.9);
    font-size: 2.2rem;
    animation-delay: -1s;
}
@keyframes bob {
    0%, 100% { transform: translateY(0) rotate(0deg); }
    50% { transform: translateY(-14px) rotate(3deg); }
}
@media (max-width: 900px) {
    .prop.cloud, .prop.ring { display: none; }
    .prop.orb { display: none; }
    .prop.pill { display: none; }
}

/* ---------- Generic clay surfaces ---------- */
.st-key-input_card,
.st-key-info_panel {
    background: rgba(255, 255, 255, 0.78) !important;
    border: none !important;
    border-radius: var(--r-lg) !important;
    box-shadow: var(--clay-out) !important;
    padding: 1.4rem 1.4rem 1.2rem !important;
}
.st-key-info_panel { background: transparent !important; box-shadow: none !important; padding: 0 !important; }

.clay-card {
    background: var(--white);
    border-radius: var(--r-lg);
    box-shadow: var(--clay-out);
    padding: 1.35rem 1.5rem;
    margin: .4rem 0 1.4rem;
    line-height: 1.6;
    font-size: 1.02rem;
    font-weight: 600;
}
.clay-card .card-head {
    display: flex; align-items: center; gap: .7rem;
    font-family: 'Fredoka', sans-serif;
    font-size: 1.25rem; font-weight: 600; color: var(--ink);
    margin-bottom: .7rem;
}
.clay-card .chip-icon {
    width: 2.6rem; height: 2.6rem; border-radius: 50%;
    display: inline-flex; align-items: center; justify-content: center;
    font-size: 1.3rem;
    box-shadow: var(--clay-out-sm);
    flex: 0 0 auto;
}
.clay-card .body { white-space: normal; overflow-wrap: anywhere; }
.clay-card.good { background: linear-gradient(160deg, #FFFFFF 0%, #E8FFF5 100%); }
.clay-card.good .chip-icon { background: var(--mint); }
.clay-card.info { background: linear-gradient(160deg, #FFFFFF 0%, #EAF3FF 100%); }
.clay-card.info .chip-icon { background: var(--sky); }
.clay-card.warm { background: linear-gradient(160deg, #FFFFFF 0%, #FFF0E3 100%); }
.clay-card.warm .chip-icon { background: var(--peach); }
.clay-card.pink { background: linear-gradient(160deg, #FFFFFF 0%, #FFEAF2 100%); }
.clay-card.pink .chip-icon { background: var(--pink-light); }
.clay-card ul { margin: 0; padding-left: 0; list-style: none; }
.clay-card li {
    position: relative;
    padding: .65rem .9rem .65rem 2.3rem;
    margin-bottom: .6rem;
    border-radius: var(--r-sm);
    background: rgba(255, 255, 255, .85);
    box-shadow: var(--clay-in);
    font-weight: 600;
}
.clay-card li::before {
    content: ""; position: absolute; left: .85rem; top: 1.05rem;
    width: .8rem; height: .8rem; border-radius: 50%;
    background: radial-gradient(circle at 30% 30%, #fff, var(--violet-light) 70%);
    box-shadow: 2px 3px 5px rgba(109, 59, 255, .35);
}
.clay-card li:last-child { margin-bottom: 0; }
.clay-card.pink li::before { background: radial-gradient(circle at 30% 30%, #fff, var(--pink) 70%); box-shadow: 2px 3px 5px rgba(255, 107, 157, .4); }

/* ---------- How it works steps ---------- */
.steps-title {
    font-family: 'Fredoka', sans-serif; font-weight: 600; font-size: 1.6rem;
    color: var(--violet); margin: 0 0 .9rem .3rem;
}
.step {
    display: flex; gap: 1rem; align-items: center;
    background: var(--white);
    border-radius: var(--r-lg);
    box-shadow: var(--clay-out);
    padding: 1rem 1.2rem;
    margin-bottom: 1.1rem;
}
.step .chip-icon {
    width: 3.4rem; height: 3.4rem; border-radius: 22px; font-size: 1.7rem;
    display: inline-flex; align-items: center; justify-content: center; flex: 0 0 auto;
    box-shadow: var(--clay-out-sm);
}
.step.s1 .chip-icon { background: var(--sky); }
.step.s2 .chip-icon { background: var(--pink-light); }
.step.s3 .chip-icon { background: var(--peach); }
.step b { font-family: 'Fredoka', sans-serif; font-size: 1.12rem; color: var(--violet); display: block; }
.step span { color: var(--ink-soft); font-weight: 600; font-size: .95rem; line-height: 1.4; display: block; }
.tip {
    margin: .2rem .3rem 0;
    color: var(--ink-soft); font-weight: 700; font-size: .92rem;
}

/* ---------- Score ---------- */
.clay-score {
    display: flex; align-items: center; gap: 1.6rem; flex-wrap: wrap;
    background: var(--white);
    border-radius: var(--r-lg);
    box-shadow: var(--clay-out);
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.2rem;
}
.score-ring {
    --p: 0;
    width: 148px; height: 148px; border-radius: 50%; flex: 0 0 auto;
    background: conic-gradient(var(--violet) calc(var(--p) * 1%), #EDE6FF 0);
    display: flex; align-items: center; justify-content: center;
    box-shadow: var(--clay-out-sm);
}
.score-ring .hole {
    width: 108px; height: 108px; border-radius: 50%;
    background: linear-gradient(160deg, #fff, #F4EEFF);
    box-shadow: var(--clay-in);
    display: flex; flex-direction: column; align-items: center; justify-content: center;
}
.score-ring .num { font-family: 'Fredoka', sans-serif; font-size: 2.5rem; font-weight: 700; color: var(--violet); line-height: 1; }
.score-ring .of { font-size: .85rem; font-weight: 800; color: var(--ink-soft); }
.score-meta { flex: 1 1 200px; min-width: 0; }
.score-meta .label { font-family: 'Fredoka', sans-serif; font-size: 1.15rem; font-weight: 600; color: var(--ink-soft); }
.score-meta .tier { font-family: 'Fredoka', sans-serif; font-size: 1.8rem; font-weight: 700; color: var(--ink); margin: .15rem 0 .8rem; line-height: 1.15; }

.pill-bar {
    height: 18px; border-radius: 999px;
    background: #EDE6FF;
    box-shadow: var(--clay-in);
    overflow: hidden;
}
.pill-bar > span {
    display: block; height: 100%; border-radius: 999px;
    background: linear-gradient(180deg, #A99BFF, #6D3BFF);
    box-shadow: inset 0 3px 5px rgba(255,255,255,.55), inset 0 -3px 5px rgba(60,20,160,.35);
}

.breakdown { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin-bottom: 1.2rem; }
@media (max-width: 800px) { .breakdown { grid-template-columns: repeat(2, 1fr); } }
.bd {
    border-radius: var(--r-md);
    box-shadow: var(--clay-out-sm);
    padding: .9rem 1rem 1rem;
    background: var(--white);
}
.bd.b1 { background: linear-gradient(160deg, #fff, #EAF3FF); }
.bd.b2 { background: linear-gradient(160deg, #fff, #FFEAF2); }
.bd.b3 { background: linear-gradient(160deg, #fff, #FFF0E3); }
.bd.b4 { background: linear-gradient(160deg, #fff, #E8FFF5); }
.bd .name { font-weight: 800; color: var(--ink-soft); font-size: .92rem; }
.bd .val { font-family: 'Fredoka', sans-serif; font-weight: 700; font-size: 1.7rem; color: var(--ink); margin: .1rem 0 .5rem; }
.bd .val small { font-size: .9rem; color: var(--ink-soft); font-weight: 600; }
.bd .pill-bar { height: 10px; }
.bd.b1 .pill-bar > span { background: linear-gradient(180deg, #8FC0FF, #3B86F0); }
.bd.b2 .pill-bar > span { background: linear-gradient(180deg, #FF9DBF, #F0457F); }
.bd.b3 .pill-bar > span { background: linear-gradient(180deg, #FFC08F, #F08A3B); }
.bd.b4 .pill-bar > span { background: linear-gradient(180deg, #7DE3B8, #26B37C); }

/* ---------- Inputs: pressed-in clay wells ---------- */
[data-testid="stTextInput"] label p,
[data-testid="stTextArea"] label p {
    font-family: 'Fredoka', sans-serif; font-weight: 600; font-size: 1.05rem; color: var(--ink);
}
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="base-input"] {
    background: #F7F2FF !important;
    border: none !important;
    border-radius: var(--r-md) !important;
    box-shadow: var(--clay-in) !important;
}
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea, [data-baseweb="base-input"] textarea {
    background: transparent !important;
    color: var(--ink) !important;
    font-family: 'Nunito', sans-serif; font-weight: 600; font-size: 1.02rem;
    padding: .8rem 1rem !important;
}
[data-baseweb="input"] input::placeholder, [data-baseweb="textarea"] textarea::placeholder {
    color: #A596D0 !important; font-weight: 600;
}
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within {
    outline: 3px solid rgba(109, 59, 255, .45);
    outline-offset: 2px;
}

/* ---------- Buttons: puffy, squash on press ---------- */
button[data-testid*="utton-primary"],
.stButton > button[kind="primary"] {
    background: radial-gradient(ellipse at 50% 18%, #A99BFF 0, #7B63FF 55%, #5B3BF0 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 26px !important;
    min-height: 3.5rem;
    box-shadow:
        10px 14px 26px rgba(80, 40, 220, .40),
        -6px -6px 16px rgba(255, 255, 255, .65),
        inset 0 6px 10px rgba(255, 255, 255, .45),
        inset 0 -8px 14px rgba(40, 10, 160, .55) !important;
    transition: transform .15s ease, box-shadow .15s ease;
}
button[data-testid*="utton-primary"] p {
    font-family: 'Fredoka', sans-serif; font-weight: 600; font-size: 1.2rem; color: #fff !important;
}
button[data-testid*="utton-primary"]:hover { transform: translateY(-3px); }
button[data-testid*="utton-primary"]:active {
    transform: translateY(2px) scale(.985);
    box-shadow:
        4px 6px 12px rgba(80, 40, 220, .35),
        inset 0 6px 12px rgba(40, 10, 160, .55),
        inset 0 -4px 8px rgba(255, 255, 255, .25) !important;
}

button[data-testid*="utton-secondary"],
[data-testid="stLinkButton"] a,
a[data-testid*="stBaseLinkButton"] {
    background: linear-gradient(160deg, #FFFFFF, #F1EAFF) !important;
    color: var(--violet) !important;
    border: none !important;
    border-radius: 22px !important;
    min-height: 3rem;
    box-shadow: var(--clay-out-sm) !important;
    transition: transform .15s ease;
}
button[data-testid*="utton-secondary"] p,
[data-testid="stLinkButton"] a p,
a[data-testid*="stBaseLinkButton"] p {
    font-family: 'Fredoka', sans-serif; font-weight: 600; font-size: 1.05rem; color: var(--violet) !important;
}
button[data-testid*="utton-secondary"]:hover,
[data-testid="stLinkButton"] a:hover,
a[data-testid*="stBaseLinkButton"]:hover { transform: translateY(-2px); }
button[data-testid*="utton-secondary"]:active,
[data-testid="stLinkButton"] a:active,
a[data-testid*="stBaseLinkButton"]:active { transform: translateY(2px); box-shadow: var(--clay-in) !important; }

button:focus-visible, a:focus-visible {
    outline: 3px solid var(--violet) !important;
    outline-offset: 3px;
}

/* Mic popover button */
[data-testid="stPopover"] button {
    background: radial-gradient(circle at 32% 28%, #FFFFFF, #FFD0E2) !important;
    border: none !important;
    border-radius: 50% !important;
    box-shadow: var(--clay-out-sm) !important;
}
[data-testid="stPopoverBody"], [data-testid="stPopover"] + div [data-baseweb="popover"] > div {
    border-radius: var(--r-md) !important;
    box-shadow: var(--clay-out) !important;
    border: none !important;
}

/* ---------- Streamlit alerts, code, dividers, sidebar ---------- */
[data-testid="stAlert"] {
    border-radius: var(--r-md) !important;
    border: none !important;
    box-shadow: var(--clay-out-sm);
    font-weight: 600;
}
[data-testid="stCode"], [data-testid="stCode"] pre, .stCodeBlock pre {
    border-radius: var(--r-sm) !important;
    background: #F7F2FF !important;
    box-shadow: var(--clay-in);
}
[data-testid="stCode"] code { color: var(--ink) !important; font-weight: 700; }
hr { border: none !important; height: 6px; border-radius: 999px; background: rgba(255,255,255,.55); box-shadow: var(--clay-in); margin: 1.6rem 0 !important; }
[data-testid="stSpinner"] { font-weight: 700; color: var(--violet); }

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(255,255,255,.72), rgba(240,228,255,.72));
    border-radius: 0 var(--r-lg) var(--r-lg) 0;
    box-shadow: 12px 0 30px rgba(122, 60, 170, .18);
}
[data-testid="stSidebar"] h1 {
    font-size: 1.7rem; color: var(--violet);
}

/* ---------- Existing mic-row layout (PC only) ---------- */
@media (min-width: 641px) {
    [class*="st-key-microw-"] [data-testid="stHorizontalBlock"] {
        gap: 0.6rem; align-items: flex-start; flex-wrap: nowrap;
    }
    [class*="st-key-microw-"] [data-testid="stColumn"]:first-child,
    [class*="st-key-microw-"] [data-testid="column"]:first-child {
        flex: 1 1 0% !important; width: auto !important; min-width: 0 !important;
    }
    [class*="st-key-microw-"] [data-testid="stColumn"]:last-child,
    [class*="st-key-microw-"] [data-testid="column"]:last-child {
        flex: 0 0 3rem !important; width: 3rem !important; min-width: 3rem !important;
    }
    [class*="st-key-microw-"] [data-testid="stPopover"] { width: 3rem; margin-top: 1.9rem; }
    [class*="st-key-microw-"] [data-testid="stPopover"] button {
        width: 3rem !important; min-width: 3rem !important;
        height: 3rem; min-height: 3rem; padding: 0 !important;
        justify-content: center; font-size: 1.25rem;
    }
    [class*="st-key-microw-"] [data-testid="stPopover"] button [data-testid="stIconMaterial"],
    [class*="st-key-microw-"] [data-testid="stPopover"] button svg { display: none !important; }
}

/* The right-hand guide only exists to fill the empty side on PC */
@media (max-width: 640px) {
    [data-testid="stElementContainer"]:has(> .st-key-info_panel),
    .st-key-info_panel { display: none !important; }
}

@media (prefers-reduced-motion: reduce) {
    .prop { animation: none; }
    button, a { transition: none !important; }
}
/* ---------- Force light rendering (works even without .streamlit/config.toml) ---------- */
:root, [data-testid="stApp"] { color-scheme: light; }

/* Every layer of both fields gets the same clay well, so nothing dark shows through */
[data-testid="stTextInput"] [data-baseweb],
[data-testid="stTextArea"] [data-baseweb],
[data-testid="stTextInput"] > div > div,
[data-testid="stTextArea"] > div > div {
    background: #F7F2FF !important;
    border: none !important;
}
[data-testid="stTextInput"] [data-baseweb="input"],
[data-testid="stTextArea"] [data-baseweb="textarea"] {
    border-radius: var(--r-md) !important;
    box-shadow: var(--clay-in) !important;
}
/* One text colour for typed text AND text filled in by the microphone */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background: transparent !important;
    color: var(--ink) !important;
    -webkit-text-fill-color: var(--ink) !important;
    caret-color: var(--violet);
    border: none !important;
    box-shadow: none !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
    color: #A596D0 !important;
    -webkit-text-fill-color: #A596D0 !important;
}
[data-testid="InputInstructions"], [data-testid="stTextArea"] small { color: var(--ink-soft) !important; }

/* Sidebar + body copy stay readable in any browser theme */
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] label p { color: var(--ink) !important; font-weight: 600; }
.stApp [data-testid="stMarkdownContainer"] li { color: var(--ink); }
/* ---------- Answer box: paint EVERY layer of the text area, whatever Streamlit version builds it ---------- */
.stApp [data-testid="stTextArea"] div,
.stApp [data-testid="stTextArea"] textarea,
.stApp [data-testid="stTextArea"] [data-baseweb] {
    background: #F7F2FF !important;
    background-color: #F7F2FF !important;
    background-image: none !important;
    border: none !important;
    outline: none !important;
    color: var(--ink) !important;
    -webkit-text-fill-color: var(--ink) !important;
}
.stApp [data-testid="stTextArea"] textarea {
    background: transparent !important;
    background-color: transparent !important;
    box-shadow: none !important;
    caret-color: var(--violet);
    opacity: 1 !important;
}
.stApp [data-testid="stTextArea"] textarea::placeholder {
    color: #A596D0 !important;
    -webkit-text-fill-color: #A596D0 !important;
    opacity: 1 !important;
}
/* rounded clay well on the outer box only; inner layers stay flat so no double shadows */
.stApp [data-testid="stTextArea"] [data-baseweb="textarea"] {
    border-radius: var(--r-md) !important;
    box-shadow: var(--clay-in) !important;
    overflow: hidden;
}
.stApp [data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within {
    box-shadow: var(--clay-in), 0 0 0 3px rgba(109, 59, 255, .45) !important;
}
.stApp [data-testid="stTextArea"] [data-testid="InputInstructions"] {
    -webkit-text-fill-color: var(--ink-soft) !important;
    color: var(--ink-soft) !important;
}
/* ---------- Logo (sidebar) ---------- */
[data-testid="stSidebar"] [data-testid="stImage"] img {
    border-radius: var(--r-lg);
    box-shadow: var(--clay-out);
}

/* ---------- Loading screen ---------- */
.loading-screen {
    position: fixed; inset: 0; z-index: 9999;
    display: flex; align-items: center; justify-content: center;
    background: rgba(255, 214, 232, .72);
    backdrop-filter: blur(6px);
}
.loading-card {
    width: min(420px, 88vw);
    background: var(--white);
    border-radius: var(--r-lg);
    box-shadow: var(--clay-out);
    padding: 1rem 1rem 1.4rem;
    text-align: center;
}
.loading-card img {
    width: 100%; height: auto; display: block;
    border-radius: var(--r-md);
    box-shadow: var(--clay-out-sm);
    animation: bob 3.2s ease-in-out infinite;
}
.loading-text {
    font-family: 'Fredoka', sans-serif; font-weight: 600; font-size: 1.3rem;
    color: var(--ink); margin: 1.1rem 0 .8rem;
}
.loading-text .dots i { font-style: normal; animation: blink 1.2s infinite; }
.loading-text .dots i:nth-child(2) { animation-delay: .2s; }
.loading-text .dots i:nth-child(3) { animation-delay: .4s; }
@keyframes blink { 0%, 100% { opacity: .2; } 50% { opacity: 1; } }
.pill-bar > span.indeterminate { width: 40%; animation: slide 1.4s ease-in-out infinite; }
@keyframes slide { 0% { margin-left: -40%; } 100% { margin-left: 100%; } }
@media (prefers-reduced-motion: reduce) {
    .loading-card img, .loading-text .dots i, .pill-bar > span.indeterminate { animation: none; }
}
</style>
"""
