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
    "slowapi"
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


# step 4: build React extension
print("\n" + "=" * 50)
print("STEP 4: Building Chrome extension...")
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
print("STEP 5: Starting FastAPI backend...")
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
    print("\nNext steps:")
    print("1. Load the extension in Chrome:")
    print(f"   - Go to chrome://extensions/")
    print(f"   - Enable 'Developer mode'")
    print(f"   - Click 'Load unpacked'")
    print(f"   - Select: {os.path.abspath(extension_dir)}")
    print("\n2. Test the extension on any website with text fields")