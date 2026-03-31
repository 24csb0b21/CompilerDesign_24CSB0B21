import sys
import subprocess
import os
import urllib.request
import json
import argparse

# Backend URL
API_URL = "http://127.0.0.1:8000/analyze"

def analyze_error(source_code, error_message, language):
    """Sends the error to the local AI backend for analysis."""
    data = {
        "source_code": source_code,
        "error_message": error_message,
        "language": language
    }
    
    try:
        req = urllib.request.Request(
            API_URL,
            data=json.dumps(data).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception:
        return None

def main():
    parser = argparse.ArgumentParser(description="AI Compiler Tutor CLI")
    parser.add_argument("file", help="The source file to run (e.g., script.py or main.cpp)")
    args, unknown_args = parser.parse_known_args()

    filepath = args.file
    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' not found.")
        sys.exit(1)

    # Detect language and build command
    ext = os.path.splitext(filepath)[1].lower()
    command = []
    language = "unknown"

    if ext == ".py":
        command = [sys.executable, filepath] + unknown_args
        language = "python"
    elif ext == ".cpp" or ext == ".cc":
        # Compile first
        output_exe = "a.exe" if os.name == 'nt' else "./a.out"
        compile_cmd = ["g++", filepath, "-o", output_exe]
        
        print(f"🔨 Compiling {filepath}...")
        result = subprocess.run(compile_cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            # Compilation failed! output the error and analyze it
            print(result.stderr)
            print("\n" + "="*50)
            print("🤖  AI COMPILER TUTOR ANALYZING...")
            print("="*50 + "\n")
            
            with open(filepath, 'r') as f:
                code = f.read()
            
            analysis = analyze_error(code, result.stderr, "cpp")
            if analysis:
                print(f"💡 RECOMMENDATION: {analysis['fix_suggestion']}")
                print(f"📘 EXPLANATION:    {analysis['simplified_explanation']}")
                if analysis.get('relevant_concept'):
                    print(f"🎓 CONCEPT:        {analysis['relevant_concept']}")
            else:
                 print("❌ Could not connect to AI Backend (is run.py running?)")
            
            sys.exit(result.returncode)
        
        # If compilation succeeded, run the executable
        command = [output_exe] + unknown_args
        language = "cpp"
    else:
        print(f"Unsupported file extension: {ext}")
        sys.exit(1)

    # Run the actual program
    print(f"🚀 Running {filepath}...")
    result = subprocess.run(command, capture_output=True, text=True)

    # Print output
    print(result.stdout)
    print(result.stderr, file=sys.stderr)

    # If runtime error, analyze it
    if result.returncode != 0:
        print("\n" + "="*50)
        print("🤖  AI COMPILER TUTOR ANALYZING RUNTIME ERROR...")
        print("="*50 + "\n")
        
        with open(filepath, 'r') as f:
            code = f.read()
        
        analysis = analyze_error(code, result.stderr, language)
        if analysis:
            print(f"💡 FIX:     {analysis['fix_suggestion']}")
            print(f"📘 WHY:     {analysis['simplified_explanation']}")
        else:
             print("❌ Could not connect to AI Backend (is run.py running?)")

if __name__ == "__main__":
    main()
