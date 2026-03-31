import subprocess
import json
import os
import tempfile
import re
import sys

# Define buggy code snippets with metadata
# varied scenarios to cover different classes of errors
CODE_SNIPPETS = [
    # --- C++ Snippets ---
    {
        "language": "cpp",
        "code": """
#include <iostream>
int main() {
    int x = 10
    std::cout << x << std::endl;
    return 0;
}
""",
        "description": "Missing semicolon",
        "error_type": "SyntaxError"
    },
    {
        "language": "cpp",
        "code": """
#include <iostream>
int main() {
    std::cout << x << std::endl;
    return 0;
}
""",
        "description": "Undeclared variable",
        "error_type": "DeclarationError"
    },
    {
        "language": "cpp",
        "code": """
int main() {
    int* ptr = "hello";
    return 0;
}
""",
        "description": "Invalid conversion (Type Mismatch)",
        "error_type": "TypeError"
    },
    {
        "language": "cpp",
        "code": """
#include <vector>
int main() {
    std::vector<int> v;
    v.push_back("string");
    return 0;
}
""",
        "description": "Template type mismatch",
        "error_type": "TypeError"
    },
    {
        "language": "cpp",
        "code": """
void foo();
int main() {
    foo();
    return 0;
}
""",
        "description": "Undefined reference (Linker Error)",
        "error_type": "LinkerError"
    },

    # --- Python Snippets ---
    {
        "language": "python",
        "code": """
def greet(name)
    print("Hello " + name)
""",
        "description": "Missing colon",
        "error_type": "SyntaxError"
    },
    {
        "language": "python",
        "code": """
def greet(name):
print("Hello " + name)
""",
        "description": "Indentation error",
        "error_type": "IndentationError"
    },
    {
        "language": "python",
        "code": """
print(unknown_var)
""",
        "description": "Name not defined",
        "error_type": "NameError"
    },
    {
        "language": "python",
        "code": """
x = "10"
y = x + 5
""",
        "description": "Type error (str + int)",
        "error_type": "TypeError"
    },
    {
        "language": "python",
        "code": """
import non_existent_module
""",
        "description": "Import error",
        "error_type": "ImportError"
    },
    {
        "language": "python",
        "code": """
def func():
    return
  print("Unreachable")
""",
        "description": "Unexpected indent",
        "error_type": "IndentationError"
    }
]

OUTPUT_FILE = "compiler_errors.jsonl"

def normalize_output(text, file_path):
    """
    Removes temporary file paths and standardizes the error message.
    """
    if not text:
        return ""

    # Normalize file paths
    # Handle both forward and backward slashes for regex
    escaped_path = re.escape(file_path)
    text = re.sub(escaped_path, "<source_file>", text, flags=re.IGNORECASE)
    
    # Also catch just the filename if the full path isn't used by the compiler
    filename = os.path.basename(file_path)
    text = text.replace(filename, "<source_file>")

    # Clean up common C++ noise
    text = re.sub(r'In file included from .*:', '', text)
    
    # Clean up Python file path in tracebacks: File "<source_file>", line 2
    text = re.sub(r'File ".*?",', 'File "<source_file>",', text)

    return text.strip()

def compile_cpp(code):
    with tempfile.NamedTemporaryFile(suffix=".cpp", delete=False, mode='w') as tmp:
        tmp.write(code)
        tmp_path = tmp.name
    
    try:
        # Check both compile and link
        result = subprocess.run(
            ["g++", tmp_path, "-o", tmp_path + ".out"],
            capture_output=True,
            text=True
        )
        return normalize_output(result.stderr, tmp_path)
    except Exception as e:
        return f"System Error: {str(e)}"
    finally:
        clean_temp_files(tmp_path, [".out", ".exe"])

def check_python(code):
    with tempfile.NamedTemporaryFile(suffix=".py", delete=False, mode='w') as tmp:
        tmp.write(code)
        tmp_path = tmp.name
    
    try:
        result = subprocess.run(
            [sys.executable, tmp_path],
            capture_output=True,
            text=True
        )
        return normalize_output(result.stderr, tmp_path)
    except Exception as e:
        return f"System Error: {str(e)}"
    finally:
        clean_temp_files(tmp_path)

def clean_temp_files(base_path, extensions=[]):
    if os.path.exists(base_path):
        os.remove(base_path)
    for ext in extensions:
        p = base_path + ext
        if os.path.exists(p):
            os.remove(p)

def main():
    results = []
    print(f"Generating data from {len(CODE_SNIPPETS)} snippets...")
    
    for i, snippet in enumerate(CODE_SNIPPETS):
        lang = snippet["language"]
        code = snippet["code"]
        desc = snippet["description"]
        
        print(f"[{i+1}/{len(CODE_SNIPPETS)}] processing {lang}: {desc}")
        
        if lang == "cpp":
            raw_error = compile_cpp(code)
        elif lang == "python":
            raw_error = check_python(code)
        else:
            raw_error = ""

        # Construct the final training sample
        # We format it as an input/output pair suitable for instruction tuning
        # Input: The code + instructions
        # Output: The explanation or just the error? User asked for "cleaned dataset".
        # We'll provide a clear structured object.
        
        entry = {
            "id": f"error_{i:03d}",
            "language": lang,
            "broken_code": code.strip(),
            "description": desc,
            "error_type": snippet["error_type"],
            "compiler_output_cleaned": raw_error,
            # Prompt format suggestion for the AI
            "ai_prompt": f"Analyze the following {lang} code and explain the error:\n\n{code.strip()}\n\nCompiler Output:\n{raw_error}",
        }
        results.append(entry)

    # Validate output
    valid_count = sum(1 for r in results if r["compiler_output_cleaned"])
    print(f"\nSuccessfully generated errors for {valid_count}/{len(results)} snippets.")

    with open(OUTPUT_FILE, "w") as f:
        for entry in results:
            f.write(json.dumps(entry) + "\n")
            
    print(f"Saved dataset to {os.path.abspath(OUTPUT_FILE)}")

if __name__ == "__main__":
    main()
