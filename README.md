# 🌱 GreenLens — AI Green Building Retrofit Advisor

## 📌 Overview

GreenLens is a Streamlit web app that analyzes a photo of a building's facade or rooftop and returns structured, actionable retrofit recommendations aligned with **GRIHA** (Green Rating for Integrated Habitat Assessment) and **IGBC** standards — India's two major green building certification frameworks.

You upload a photo, tell it the city and building type, and it returns a green-potential score, a list of prioritized retrofit recommendations (solar, insulation, rainwater harvesting, ventilation, lighting, etc.), and climate-specific guidance for that location.

**Live demo:** https://greenlens-c45csrsejjp4vkxnth6ady.streamlit.app/

## 🧠 How it works

1. User uploads a building photo (JPG/PNG/WebP) and enters city + building type.
2. The image is base64-encoded and sent to **Gemini 2.5 Flash** (`gemini-2.5-flash`) via the `google-generativeai` SDK, along with a system prompt that forces the model to act as a GRIHA/IGBC-aligned green building consultant.
3. The prompt constrains Gemini to return **only valid JSON** in a fixed schema (roof type, facade material, visible issues, green potential score, a list of prioritized retrofit recommendations, climate considerations, summary).
4. The raw model response is run through `extract_json_payload()`, which strips markdown code fences or stray text around the JSON before parsing — because LLMs don't always return clean JSON even when told to.
5. `normalize_result()` then defensively coerces every field (missing keys, wrong types, out-of-range scores) into safe defaults so a malformed model response never crashes the UI.
6. Results are cached in `st.session_state` keyed by a SHA-256 hash of the image bytes + city + building type, so re-rendering the same input doesn't trigger a duplicate API call.
7. The Gemini client itself is wrapped in `@st.cache_resource` so it's only initialized once per session, not on every rerun.

## 🏗️ Tech stack

- **Python 3**
- **Streamlit** — UI and app framework
- **Google Generative AI SDK** (`google-generativeai`) — Gemini 2.5 Flash for vision + reasoning
- **Pillow** — image handling/preview
- Custom CSS injected via `st.markdown` for a fully custom dark, editorial-style UI (Streamlit's default theming is overridden almost entirely)

## 📂 Project structure

```
Green_lens/
├── app.py              # entire application: UI, prompt, API call, parsing, rendering
├── requirements.txt
├── .gitignore
└── README.md
```

Everything currently lives in a single `app.py`. There's no separate `model/` or `utils/` — the "model" is a hosted Gemini API call, not a locally trained classifier.

## ⚙️ Installation & setup

### 1. Clone the repository

```bash
git clone https://github.com/Kartik-loop/Green_lens.git
cd Green_lens
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add your Gemini API key

Create `.streamlit/secrets.toml` in the project root:

```toml
GEMINI_API_KEY = "your-api-key-here"
```

Get a key from [Google AI Studio](https://aistudio.google.com/apikey).

### 4. Run the app

```bash
streamlit run app.py
```

## 🔑 Design decisions worth knowing

- **Strict JSON-schema prompting** rather than free-text generation, so the UI can render structured cards/scores instead of parsing prose.
- **Defensive parsing** (`extract_json_payload`, `normalize_result`) exists because Gemini occasionally wraps JSON in markdown fences or adds stray text — the app has to handle that gracefully rather than crash.
- **Hash-based caching** avoids re-billing an API call for an image/city/type combination the user has already analyzed in the same session.
- **No persistent database** — analysis results only live in `st.session_state` for the current session; nothing is stored server-side.

## 🚧 Known limitations

- Single-session state only — no history across visits.
- No automated tests yet.
- No local/offline fallback if the Gemini API is unavailable.
