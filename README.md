# GreenLens

GreenLens is a Streamlit app that analyzes building facade or rooftop photos and turns them into practical green retrofit guidance.

It uses Google Gemini vision analysis to generate:

- a green potential score
- building context such as roof type, facade material, and orientation
- visible issues spotted in the photo
- an executive summary
- retrofit recommendations aligned with GRIHA and IGBC-style sustainability thinking

## Features

- Upload a JPG, PNG, or WebP building photo
- Add city and building type context
- Get an image-based sustainability assessment
- Review recommendation cards with priority and estimated energy savings
- Cache repeated analyses for the same input

## Requirements

- Python 3.10 or newer
- A valid `GEMINI_API_KEY`

## Local Setup

1. Clone the repository.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your-api-key-here"
```

4. Run the app:

```bash
streamlit run app.py
```

## How To Use

1. Upload a clear facade or rooftop image.
2. Enter the city or location.
3. Choose the building type.
4. Click **Analyze building**.

For best results, use:

- daylight photos
- minimal tilt or distortion
- a view that includes as much of the roof or facade as possible

## Output

The app displays:

- a green potential score out of 100
- counts of high-priority recommendations
- average estimated savings across recommendations
- roof type, facade material, and estimated orientation
- visible issues detected in the image
- an executive summary
- retrofit recommendation cards

## Project Structure

```text
greenlens/
├── app.py
├── requirements.txt
├── README.md
└── .streamlit/
    └── secrets.toml
```

## Deployment Notes

- Keep `.streamlit/secrets.toml` out of version control.
- Add `GEMINI_API_KEY` in your deployment environment if you publish to Streamlit Cloud or another host.
- Set the app entrypoint to `app.py`.

## License

No license has been added yet.
