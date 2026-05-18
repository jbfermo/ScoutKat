import os
import subprocess
import sys
import platform
import webbrowser
import time


# step 1: install required packages
REQUIRED_PACKAGES = [
    "fastapi",
    "uvicorn",
    "transformers",
    "torch",
    "pandas",
    "scikit-learn",
    "openpyxl",
    "shap",
    "safetensors",
    "slowapi",
    "requests"
]

print("=" * 50)
print("STEP 1: Checking Python dependencies...")
print("=" * 50)
for pkg in REQUIRED_PACKAGES:
    try:
        __import__(pkg)
        print(f"✓ {pkg} already installed")
    except ImportError:
        print(f"Installing {pkg}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])


# step 2: build frontend assets
print("\n" + "=" * 50)
print("STEP 2: Building frontend assets...")
print("=" * 50)

extension_dir = os.path.join(os.getcwd(), "extension")
if not os.path.exists(extension_dir):
    print(f"Error: Extension directory not found at {extension_dir}")
    sys.exit(1)

subprocess.run(["npx", "webpack", "--config", "webpack.config.js"], cwd=extension_dir, shell=True)


# step 3: verify model exists
print("\n" + "=" * 50)
print("STEP 3: Verifying model files...")
print("=" * 50)

MODEL_DIR = "models/distilbert/final_model"
MODEL_FILE = os.path.join(MODEL_DIR, "model.safetensors")

if not os.path.exists(MODEL_FILE):
    print(f"❌ Model not found at {MODEL_FILE}")
    print("Please train your model first or download it manually.")
    sys.exit(1)
else:
    print(f"✓ Model found at {MODEL_FILE}")


# step 4: check/start Ollama for LLM explanations
print("\n" + "=" * 50)
print("STEP 4: Checking Ollama for AI Explanations...")
print("=" * 50)

import requests
import time as time_module
import shutil

OLLAMA_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama2"

def check_ollama_available():
    """Check if Ollama is running and has llama2 model"""
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=2)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [m.get("name", "").split(":")[0] for m in models]
            return OLLAMA_MODEL in model_names
        return False
    except:
        return False

def is_ollama_installed():
    """Check if ollama command is available in PATH"""
    return shutil.which("ollama") is not None

def try_start_ollama():
    """Attempt to start Ollama in the background"""
    try:
        if platform.system() == "Windows":
            # On Windows, try to start Ollama if it's installed
            subprocess.Popen(
                ["ollama", "run", OLLAMA_MODEL],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
        else:
            # On Linux/Mac, start in background
            subprocess.Popen(
                ["ollama", "run", OLLAMA_MODEL],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True
            )
        print(f"  ↻ Attempting to start Ollama with '{OLLAMA_MODEL}' model...")
        # Wait a moment for Ollama to start
        for i in range(15):
            time_module.sleep(1)
            if check_ollama_available():
                print(f"  ✓ Ollama started successfully!")
                return True
        return False
    except Exception as e:
        return False

if check_ollama_available():
    print(f"✓ Ollama is running with '{OLLAMA_MODEL}' model loaded")
    print("  → AI explanations will be available in the extension")
elif is_ollama_installed():
    print(f"Ollama is installed but not currently running")
    print("  Attempting to auto-start Ollama...")
    if try_start_ollama():
        print("  → AI explanations will be available in the extension")
    else:
        print("\n  ⚠ Ollama failed to auto-start. To enable AI explanations:")
        print("  1. Manually run: ollama run llama2 (in a separate terminal)")
        print("\n  The extension will work without Ollama,")
        print("  but AI explanations will be unavailable.")
else:
    print(f"Ollama is not installed")
    print("\n  To enable AI explanations:")
    print("  1. Install Ollama from https://ollama.ai")
    print("  2. Run: ollama pull llama2")
    print("  3. Run: ollama run llama2 (in a separate terminal)")
    print("\n  The extension will work without Ollama,")
    print("  but AI explanations will be unavailable.")


# step 5: build React extension
print("\n" + "=" * 50)
print("STEP 5: Building Chrome extension...")
print("=" * 50)

extension_dir = "extension"

# determine npm command based on platform
npm_cmd = "npm.cmd" if platform.system() == "Windows" else "npm"

if os.path.exists(os.path.join(extension_dir, "package.json")):
    print("Installing npm dependencies...")
    
    # check if node_modules exists
    if not os.path.exists(os.path.join(extension_dir, "node_modules")):
        try:
            subprocess.run([npm_cmd, "install"], cwd=extension_dir, check=True)
        except FileNotFoundError:
            print("❌ npm not found. Please install Node.js from https://nodejs.org/")
            print("   After installation, restart your terminal and run this script again.")
            sys.exit(1)
        except subprocess.CalledProcessError as e:
            print(f"❌ npm install failed: {e}")
            sys.exit(1)
    else:
        print("✓ node_modules already exists")
    
    print("Building React app...")
    try:
        result = subprocess.run([npm_cmd, "run", "build"], cwd=extension_dir, check=True)
        
        if result.returncode == 0:
            print("✓ Extension built successfully!")
            print(f"  → Bundle created at: {os.path.join(extension_dir, 'popup', 'bundle.js')}")
        else:
            print("❌ Extension build failed")
            sys.exit(1)
    except FileNotFoundError:
        print("❌ npm not found. Please install Node.js from https://nodejs.org/")
        print("   After installation, restart your terminal and run this script again.")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        sys.exit(1)
else:
    print("⚠ package.json not found in extension/ - skipping build")


# step 5: start FastAPI backend
print("\n" + "=" * 50)
print("STEP 6: Starting FastAPI backend...")
print("=" * 50)

print("\nBackend will start on: http://127.0.0.1:8000")
print("API Documentation: http://127.0.0.1:8000/docs")
print("\nPress CTRL+C to stop the server\n")

# optional: open browser automatically
time.sleep(1)
try:
    webbrowser.open("http://127.0.0.1:8000")
except:
    pass

# start the backend
try:
    cmd = [sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8000"]
    subprocess.run(cmd)
except KeyboardInterrupt:
    print("\n\n✓ Backend stopped successfully")
    print("\n" + "=" * 50)
    print("NEXT STEPS - Setting up the Chrome Extension:")
    print("=" * 50)
    print("\n1. Load the extension in Chrome:")
    print(f"   - Go to chrome://extensions/")
    print(f"   - Enable 'Developer mode' (top-right toggle)")
    print(f"   - Click 'Load unpacked'")
    print(f"   - Select: {os.path.abspath(extension_dir)}")
    print("\n2. Test the extension:")
    print("   - Go to any website with text fields")
    print("   - Type some text and watch for risk analysis")
    print("   - Click the extension icon to see details")
    print("\n3. (Optional) Enable AI Explanations:")
    print("   - Open a separate terminal")
    print("   - Run: ollama run llama2")
    print("   - Toggle 'AI Explanation' in the extension popup")
    print("\n" + "=" * 50)