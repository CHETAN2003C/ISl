"""
ISL Translator - Setup Verification & Initialization Script

This script verifies all components are in place and ready to run.

Usage:
    python setup_verify.py
"""

import os
import sys
import json
from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).parent

def check_structure():
    """Verify project directory structure."""
    print("🔍 Checking Project Structure...")
    print("-" * 60)
    
    required_dirs = [
        "frontend",
        "backend",
        "dataset",
        "models",
        "docs"
    ]
    
    required_files = {
        "frontend": ["index.html", "styles.css", "app.js"],
        "backend": ["main.py", "dummy_model.py", "grammar_rules.py", "dataset_generator.py", "requirements.txt"],
        "docs": ["architecture.md"],
        "models": ["README.md"]
    }
    
    all_good = True
    
    # Check directories
    for dir_name in required_dirs:
        dir_path = PROJECT_ROOT / dir_name
        if dir_path.exists() and dir_path.is_dir():
            print(f"  ✅ {dir_name}/ exists")
        else:
            print(f"  ❌ {dir_name}/ missing")
            all_good = False
    
    # Check files
    print()
    for dir_name, files in required_files.items():
        print(f"  {dir_name}/:")
        for file_name in files:
            file_path = PROJECT_ROOT / dir_name / file_name
            if file_path.exists():
                size_kb = file_path.stat().st_size / 1024
                print(f"    ✅ {file_name} ({size_kb:.1f} KB)")
            else:
                print(f"    ❌ {file_name} missing")
                all_good = False
    
    return all_good


def check_dependencies():
    """Check if required packages are available (basic check)."""
    print("\n🔧 Checking Python Dependencies...")
    print("-" * 60)
    
    try:
        import numpy
        print(f"  ✅ numpy {numpy.__version__}")
    except ImportError:
        print("  ❌ numpy not installed")
        return False
    
    try:
        import pandas
        print(f"  ✅ pandas {pandas.__version__}")
    except ImportError:
        print("  ❌ pandas not installed")
        return False
    
    # FastAPI is only needed when running backend
    try:
        import fastapi
        print(f"  ✅ fastapi {fastapi.__version__}")
    except ImportError:
        print("  ⚠️  fastapi not installed (needed to run backend)")
    
    return True


def check_dataset():
    """Check if dummy dataset exists."""
    print("\n📊 Checking Dataset...")
    print("-" * 60)
    
    dataset_path = PROJECT_ROOT / "dataset" / "dummy_isl_dataset.csv"
    
    if dataset_path.exists():
        size_mb = dataset_path.stat().st_size / (1024 * 1024)
        print(f"  ✅ dummy_isl_dataset.csv exists ({size_mb:.2f} MB)")
        
        # Try to read first few lines
        try:
            with open(dataset_path, 'r') as f:
                header = f.readline().strip()
                first_row = f.readline().strip()
                row_count = sum(1 for _ in open(dataset_path)) - 1
                print(f"  ✅ Dataset readable ({row_count} samples)")
                print(f"     Columns: {header[:80]}...")
        except Exception as e:
            print(f"  ⚠️  Could not read dataset: {e}")
    else:
        print("  ⚠️  dummy_isl_dataset.csv not found")
        print("     Run: cd backend && python generate_dataset.py")


def check_ports():
    """Check if required ports are available."""
    print("\n🔌 Checking Available Ports...")
    print("-" * 60)
    
    import socket
    
    ports_to_check = [
        (8000, "FastAPI Backend"),
        (8080, "Frontend Dev Server")
    ]
    
    for port, service in ports_to_check:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('localhost', port))
            if result == 0:
                print(f"  ⚠️  Port {port} ({service}) appears to be in use")
            else:
                print(f"  ✅ Port {port} ({service}) available")
            sock.close()
        except Exception as e:
            print(f"  ⚠️  Could not check port {port}: {e}")


def print_next_steps():
    """Print setup next steps."""
    print("\n" + "=" * 60)
    print("🚀 NEXT STEPS")
    print("=" * 60)
    
    print("""
1. GENERATE DATASET (if not already done):
   cd backend
   python generate_dataset.py

2. START BACKEND (Terminal 1):
   cd backend
   python main.py
   
   Expected output:
   INFO:     Uvicorn running on http://0.0.0.0:8000

3. START FRONTEND (Terminal 2):
   cd frontend
   python -m http.server 8080

4. OPEN BROWSER:
   http://localhost:8080

5. ALLOW CAMERA ACCESS:
   Browser will ask for webcam permission

6. CLICK "START TRANSLATION":
   Watch for live predictions!

---

TROUBLESHOOTING:
- Backend issues? Check: http://localhost:8000/docs
- No webcam? Check permissions in browser settings
- Slow loading? Wait for MediaPipe models to download
- Need help? See README.md for detailed guide

---

For detailed documentation, see:
- README.md (main guide)
- docs/architecture.md (technical details)
    """)


def main():
    """Run all checks."""
    print("\n" + "=" * 60)
    print("ISL TRANSLATOR - SETUP VERIFICATION")
    print("=" * 60)
    
    # Run checks
    structure_ok = check_structure()
    deps_ok = check_dependencies()
    check_dataset()
    check_ports()
    
    print()
    
    # Summary
    if structure_ok:
        print("✅ All required files are present!")
    else:
        print("❌ Some files are missing!")
        return
    
    if not deps_ok:
        print("\n⚠️  Install Python dependencies first:")
        print("   cd backend")
        print("   pip install -r requirements.txt")
    
    print_next_steps()
    
    print("=" * 60)
    print("Setup verification complete!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
