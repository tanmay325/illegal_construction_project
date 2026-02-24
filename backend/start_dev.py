"""
Simple startup script for development
Installs only essential dependencies and starts the server
"""
import subprocess
import sys

# Essential packages for basic API functionality
ESSENTIAL_PACKAGES = [
    "fastapi",
    "uvicorn[standard]",
    "sqlalchemy",
    "pydantic",
    "pydantic-settings",
    "python-dotenv",
]

def install_package(package):
    """Install a package using pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])
        return True
    except:
        return False

def check_and_install():
    """Check and install essential packages"""
    print("Checking essential dependencies...")
    for package in ESSENTIAL_PACKAGES:
        try:
            __import__(package.split("[")[0].replace("-", "_"))
        except ImportError:
            print(f"Installing {package}...")
            if not install_package(package):
                print(f"Warning: Could not install {package}")

if __name__ == "__main__":
    check_and_install()
    print("\nStarting FastAPI server...")
    print("Note: Some features (YOLOv8, GIS) may not work without full dependencies")
    print("Install all dependencies with: pip install -r requirements.txt\n")
    
    # Start uvicorn
    subprocess.call([
        sys.executable, "-m", "uvicorn",
        "app.main:app",
        "--reload",
        "--host", "0.0.0.0",
        "--port", "8000"
    ])
