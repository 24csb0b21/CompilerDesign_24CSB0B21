import sys
import subprocess
import requests
import json
import os

API_URL = "http://127.0.0.1:8000/analyze"

def print_banner():
    print("="*60)
    print("🤖 CompilerWhisperer - Auto-Analysis Tool")
    print("="*60)

def read_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return None

def main():
    if len(sys.argv) < 2:
        print("Usage: python ai_compile.py <your_file.cpp or your_file.py>")
        sys.exit(1)

    filepath = sys.argv[1]
    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' not found.")
        sys.exit(1)

    code_content = read_file(filepath)
    if not code_content:
        sys.exit(1)

    # Determine command based on extension
    ext = filepath.split('.')[-1].lower()
    if ext == "cpp":
        cmd = ["g++", filepath, "-o", "temp_exec"]
        language = "cpp"
    elif ext == "c":
        cmd = ["gcc", filepath, "-o", "temp_exec"]
        language = "c"
    elif ext == "py":
        cmd = ["python", filepath]
        language = "python"
    else:
        print("Unsupported file type. Use .c, .cpp, or .py")
        sys.exit(1)

    print(f"Running: {' '.join(cmd)}...\n")
    
    # Run the compiler/interpreter
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    stdout, stderr = process.communicate()

    if process.returncode == 0:
        print("✅ Compilation/Execution Successful!")
        if stdout:
            print("\nOutput:\n" + stdout)
    else:
        print("❌ Compilation Failed! Intercepting error for AI analysis...\n")
        print_banner()
        print(f"RAW ERROR:\n{stderr.strip()}\n")
        
        # Automate sending to our backend!
        print("📡 Sending to AI Backend for translation...\n")
        try:
            response = requests.post(API_URL, json={
                "source_code": code_content,
                "error_message": stderr.strip(),
                "language": language
            })
            
            if response.status_code == 200:
                data = response.json()
                print(f"💡 TRANSLATION:\n  {data.get('simplified_explanation')}\n")
                print(f"🛠️ SUGGESTED FIX:\n  {data.get('fix_suggestion')}\n")
                
                if data.get('relevant_concept'):
                    print(f"📚 CORE CONCEPT: {data.get('relevant_concept')}")
                
                if data.get('accuracy_score'):
                    print(f"📊 AI CONFIDENCE: {float(data.get('accuracy_score')) * 100:.1f}%")

                warnings = data.get('security_warnings', [])
                if warnings:
                    print(f"\n🚨 SECURITY WARNINGS ({len(warnings)} found):")
                    for w in warnings:
                        print(f"  - {w}")
            else:
                print(f"Backend returned an error: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("⚠️ Could not connect to the FastAPI backend! Make sure it is running on http://127.0.0.1:8000")
            
    # Cleanup temp executable if it exists
    if os.path.exists("temp_exec.exe"):
        os.remove("temp_exec.exe")
    elif os.path.exists("temp_exec"):
        os.remove("temp_exec")

if __name__ == "__main__":
    main()
