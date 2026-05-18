# sp-repo

Privacy risk detection system combining a FastAPI backend with a Chrome extension that surfaces real-time risk feedback while users type.

## Prerequisites

Before running this system, ensure you have the following installed on your computer:
- **Python 3.8+** - Required for the FastAPI backend and model inference
- **Node.js & npm** - Required to build the Chrome extension (install both together from [nodejs.org](https://nodejs.org/))

You can verify your installations by running:
```bash
python --version
npm --version
```

## Components

- **Backend**: FastAPI app in `backend/` exposing a `/predict` endpoint that returns:
    - `prediction`: `"risk"` or `"safe"`
    - `confidence`: float in `[0, 1]`
    - `assessment_level`: human-readable risk label (e.g., `"High Risk"`)
    - `important_tokens`: list of `{token, score, direction}` objects where `direction` is `"risk"` or `"safe"`
    - `sections`: optional section-level analysis when `use_sections=true`
    - `llm_interpretation`: optional AI-generated explanation (2 sentences) when `include_llm_explanation=true`
    - `latency`: end-to-end latency in seconds
- **Extension**: Chrome MV3 extension in `extension/` that:
    - Monitors text inputs and contenteditable fields on pages
    - Debounces typing (~800 ms) and only sends non-empty text longer than a small threshold
    - Calls the backend via the background service worker (`background.js`)
    - Highlights high- and low-risk tokens using an overlay (`content/highlighter.js`)
    - Shows risk level and confidence in the React popup (`popup/index.jsx`)
    - Provides an "AI Explanation" toggle to request LLM-generated interpretations of risk patterns
    - Re-triggers classification when the toggle is activated to fetch fresh explanations

## LLM Integration

The system includes an optional AI-powered explanation feature that generates human-readable summaries of detected privacy risks:

- **Local LLM**: Uses [Ollama](https://ollama.ai/) with `llama2` model running on `http://localhost:11434`
- **SHAP Analysis**: Extracts the top 3 most important tokens contributing to the risk classification
- **Prompt Engineering**: Crafted prompts that produce exactly 2 sentences per explanation (no numbering, no bullets)
- **Privacy-First**: LLM runs locally; no data is sent to external APIs
- **Temperature Control**: Set to 0.1 for deterministic, consistent output
- **Optional Feature**: Users can toggle AI explanations on/off in the extension popup; preference is saved but no sensitive data is persisted

### Using LLM Explanations

1. Ensure Ollama is running with llama2 model: `ollama run llama2`
2. In the extension popup, click the "AI Explanation" toggle
3. The system will re-classify the current text and fetch an LLM-generated explanation
4. The explanation appears below the token breakdown showing why the detected tokens are privacy risks

## Running the system

### Optional: Enable AI Explanations with Ollama

Before starting the backend, you can optionally set up Ollama for AI-powered explanations:

**Option 1: Auto-start Ollama (if installed)**
- If you have Ollama installed, `run.py` will automatically detect and start it
- No extra steps needed

**Option 2: Manual Ollama setup**
If you prefer to manage Ollama separately:

1. **Install Ollama** from [ollama.ai](https://ollama.ai)
2. **Download the llama2 model** (one-time):
   ```bash
   ollama pull llama2
   ```
3. **Start Ollama in a separate terminal** (before or after running `run.py`):
   ```bash
   ollama run llama2
   ```
   - This starts Ollama on `http://localhost:11434`
   - Leave this terminal open while using the extension

**Without Ollama**: The extension works fine without Ollama; you just won't see AI explanations for detected risks.

---

### 1. Backend + build script (recommended)

From the repository root:

**On Linux/Mac:**
```bash
python -m venv .venv
source .venv/bin/activate
python run.py
```

**On Windows (PowerShell):**
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
python run.py
```

**On Windows (Command Prompt):**
```bash
python -m venv .venv
.venv\Scripts\activate.bat
python run.py
```

`run.py` will:

- Check and install required Python packages
- Verify the DistilBERT model at `models/distilbert/final_model/model.safetensors`
- Install Node dependencies in `extension/` (once) and build the React popup bundle
- Check if Ollama is running (for AI explanations)
- Start the FastAPI backend on `http://127.0.0.1:8000` (with docs at `/docs`)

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
