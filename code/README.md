# sp-repo

Privacy risk detection system combining a FastAPI backend with a Chrome extension that surfaces real-time risk feedback while users type.

## Components

- **Backend**: FastAPI app in `backend/` exposing a `/predict` endpoint that returns:
    - `prediction`: `"risk"` or `"safe"`
    - `confidence`: float in `[0, 1]`
    - `assessment_level`: human-readable risk label (e.g., `"High Risk"`)
    - `important_tokens`: list of `[token, score]` pairs
    - `sections`: optional section-level analysis when `use_sections=true`
    - `latency`: end-to-end latency in seconds
- **Extension**: Chrome MV3 extension in `extension/` that:
    - Monitors text inputs and contenteditable fields on pages
    - Debounces typing (~800 ms) and only sends non-empty text longer than a small threshold
    - Calls the backend via the background service worker (`background.js`)
    - Highlights high- and low-risk tokens using an overlay (`content/highlighter.js`)
    - Shows risk level and confidence in the React popup (`popup/index.jsx`).

## Running the system

### 1. Backend + build script (recommended)

From the repository root:

running on ubuntu:
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\\Scripts\\activate

python run.py
```

running on windows:
python run.py


`run.py` will:

- Check and install required Python packages
- Verify the DistilBERT model at `models/distilbert/final_model/model.safetensors`
- Install Node dependencies in `extension/` (once) and build the React popup bundle
- Start the FastAPI backend on `http://127.0.0.1:8000` (with docs at `/docs`).

### 2. Load the Chrome extension

After `run.py` has built the extension:

1. Open Chrome and go to `chrome://extensions/`
2. Enable **Developer mode**
3. Click **Load unpacked**
4. Select the `extension/` directory from this repo

The extension icon will appear in the toolbar as "Privacy Risk Detector".

## Using the extension

- Navigate to any site with a text field (e.g., social media, forms)
- Start typing; after a short pause, the backend is queried
- If the model predicts `risk`, tokens are underlined (red for higher-risk, orange for lower-risk)
- Open the popup to see:
    - Overall risk level and confidence
    - A token breakdown in the `Tokens` view

Clearing the text (e.g., backspace to empty) immediately clears highlights and resets the popup state.

## Tests

To run the evaluation tests:

```bash
python -m evaluation.test
```
