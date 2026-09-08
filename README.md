# 🌿 GreenLens — AI-Powered Green Building Retrofit Advisor

An intelligent, multi-agent pipeline that analyzes building photographs and generates GRIHA/IGBC-aligned retrofit recommendations with cost-benefit estimates. Built with **Gemini 2.5 Flash** and deployed via **Streamlit**.

## 🎯 What It Does

Upload a photo of any Indian building, specify the city and building type, and GreenLens will:

1. **Analyze** the building's physical characteristics from the photo
2. **Match** findings to specific GRIHA and IGBC certification criteria
3. **Recommend** prioritized retrofits with cost estimates and payback periods

---

## 🏗️ Architecture

```mermaid
flowchart LR
    subgraph Input
        A[📷 Building Photo] --> P
        B[🏙️ City + Type] --> P
    end

    subgraph Pipeline["Three-Stage Pipeline"]
        direction TB
        P[Gemini 2.5 Flash] --> S1
        S1["🔍 Stage 1: Analyzer<br/><i>Visual building analysis</i>"] --> S2
        S2["📋 Stage 2: Standards Matcher<br/><i>GRIHA/IGBC gap analysis</i>"] --> S3
        S3["💡 Stage 3: Recommender<br/><i>Costed retrofit recommendations</i>"]
    end

    subgraph Output
        S3 --> R1[📊 Retrofit Cards]
        S3 --> R2[💰 Cost-Benefit Table]
        S3 --> R3[📈 Savings Chart]
        S2 --> R4[📋 Standards Gaps]
    end

    style S1 fill:#1a3a1a,stroke:#6ad26a,color:#edf4ed
    style S2 fill:#1a2a3a,stroke:#5471c7,color:#edf4ed
    style S3 fill:#3a2a1a,stroke:#d0a04f,color:#edf4ed
```

### Data Flow

| Stage | Input | Model Call | Output | Validation |
|-------|-------|-----------|--------|------------|
| **Analyzer** | Photo + city + type | Gemini (multimodal) | `BuildingAnalysis` | Pydantic v2 |
| **Standards Matcher** | `BuildingAnalysis` | Gemini (text) | `StandardsMatch` | Pydantic v2 (≥3 criteria) |
| **Recommender** | Analysis + Standards | Gemini (text) | `RecommenderOutput` | Pydantic v2 (≥1 recommendation) |

### Key Design Decisions

- **Pydantic v2 structured output** — every Gemini response is validated against strict schemas; malformed JSON triggers automatic retries
- **Exponential backoff retries** (3 attempts) — handles rate limits (429), timeouts, and transient API failures
- **JSON response mode** — Gemini is configured with `response_mime_type: application/json` and the Pydantic model's JSON schema
- **Specific GRIHA/IGBC criteria** — prompts reference real criterion numbers (e.g., "GRIHA Criterion 8: Renewable Energy Utilization") instead of generic placeholders

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| **AI Model** | Gemini 2.5 Flash (`google-genai` SDK) |
| **Frontend** | Streamlit |
| **Validation** | Pydantic v2 |
| **Charts** | Plotly |
| **Standards** | GRIHA v2019, IGBC Green New Buildings v3.0 |
| **Language** | Python 3.11+ |

---

## ⚙️ Setup & Installation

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

Create `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your-api-key-here"
```

Get a key from [Google AI Studio](https://aistudio.google.com/apikey).

### 4. Run the app

```bash
streamlit run app.py
```

---

## 🧪 Testing

```bash
# Unit tests (no API key needed)
python -m pytest tests/test_models.py -v

# Integration tests (requires GEMINI_API_KEY)
GEMINI_API_KEY=<key> python -m pytest tests/test_pipeline.py -v -m integration
```

**Test coverage:**
- 20 unit tests for Pydantic model validation
- 5 integration test scenarios covering Standards Matcher and Recommender
- 5 realistic sample building descriptions (Delhi, Bangalore, Jaipur, Chennai, Mumbai)

---

## 📂 Project Structure

```
greenlens/
├── app.py                          # Streamlit UI
├── pipeline/
│   ├── __init__.py                 # Package exports
│   ├── models.py                   # Pydantic models for all 3 stages
│   ├── prompts.py                  # Stage-specific prompts with GRIHA/IGBC
│   ├── gemini_client.py            # Retry-enabled Gemini wrapper
│   ├── analyzer.py                 # Stage 1: Visual building analysis
│   ├── standards_matcher.py        # Stage 2: GRIHA/IGBC gap analysis
│   └── recommender.py             # Stage 3: Costed recommendations
├── tests/
│   ├── test_models.py              # Unit tests for Pydantic models
│   ├── test_pipeline.py            # Integration tests (API calls)
│   └── sample_buildings.py         # 5 realistic test scenarios
├── requirements.txt
├── pytest.ini
├── .streamlit/
│   └── secrets.toml                # API key (git-ignored)
└── README.md
```

---

## 🌍 Standards Referenced

### GRIHA v2019
- Criterion 3: Design to Mitigate UHIE
- Criterion 7: Energy Optimization (envelope, HVAC, lighting)
- Criterion 8: Renewable Energy Utilization
- Criterion 10: Visual Comfort (daylighting)
- Criterion 11: Thermal and Acoustic Comfort
- Criterion 12: Indoor Air Quality
- Criterion 13: Water Demand Reduction
- Criterion 15: Rainwater Management
- Criterion 19: Utilization of Alternative Materials

### IGBC Green New Buildings v3.0
- SSP Credits 6-7: Heat Island Reduction
- WC Credits 1-5: Water Conservation & Rainwater Harvesting
- EE Credits 1-5: Energy Efficiency & Renewables
- BMR Credits 1, 4: Sustainable Building Materials
- IEQ Credits 1-5: Indoor Environmental Quality

---

## 🚀 Live Demo

[greenlens-c45csrsejjp4vkxnth6ady.streamlit.app](https://greenlens-c45csrsejjp4vkxnth6ady.streamlit.app/)

---

## 📝 License

This project is for educational and demonstration purposes.
