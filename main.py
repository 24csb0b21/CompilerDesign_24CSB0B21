import subprocess
import json
import os
import tempfile
import random
import re
import sys

# Define expanded buggy code snippets with metadata and assistant explanations
CODE_SNIPPETS = [
    # --- C++ Snippets ---
    {
        "language": "cpp",
        "code": "#include <iostream>\nint main() {\n    int x = 10\n    std::cout << x << std::endl;\n    return 0;\n}",
        "description": "Missing semicolon",
        "error_type": "SyntaxError",
        "explanation": "You are missing a semicolon (`;`) at the end of the line `int x = 10`. In C++, every statement must be terminated with a semicolon."
    },
    {
        "language": "cpp",
        "code": "#include <iostream>\nint main() {\n    std::cout << x << std::endl;\n    return 0;\n}",
        "description": "Undeclared variable",
        "error_type": "DeclarationError",
        "explanation": "The variable `x` is being used before it is declared. You need to declare `x` (e.g., `int x;`) and assign it a value before printing it."
    },
    {
        "language": "cpp",
        "code": "int main() {\n    int* ptr = \"hello\";\n    return 0;\n}",
        "description": "Invalid conversion (Type Mismatch)",
        "error_type": "TypeError",
        "explanation": "You are trying to assign a string literal `\"hello\"` (which is of type `const char*`) to an integer pointer `int*`. These types are incompatible. If you want a string, use `const char* ptr = \"hello\";` or `std::string ptr = \"hello\";` instead."
    },
    {
        "language": "cpp",
        "code": "#include <vector>\nint main() {\n    std::vector<int> v;\n    v.push_back(\"string\");\n    return 0;\n}",
        "description": "Template type mismatch",
        "error_type": "TypeError",
        "explanation": "You initialized a `std::vector` of integers (`std::vector<int>`), but you are trying to push a string literal (`\"string\"`) into it. The `push_back` method expects an integer."
    },
    {
        "language": "cpp",
        "code": "void foo();\nint main() {\n    foo();\n    return 0;\n}",
        "description": "Undefined reference (Linker Error)",
        "error_type": "LinkerError",
        "explanation": "You declared a function `foo()` and called it, but you never provided its definition (the actual body of the function). The linker is failing because it cannot find the implementation of `foo()`."
    },
    {
        "language": "cpp",
        "code": "#include <iostream>\nint main() {\n    int a = 5;\n    int b = 0;\n    int c = a / b;\n    return 0;\n}",
        "description": "Division by zero warning/error",
        "error_type": "Warning/Runtime",
        "explanation": "You are attempting to divide an integer `a` by `b`, where `b` is exactly 0. In C++, integer division by zero is undefined behavior and often causes a runtime crash or compiler warning."
    },
    {
        "language": "cpp",
        "code": "int main() {\n    for (int i = 0; i < 10; i++) {\n        int sum = 0;\n    }\n    return sum;\n}",
        "description": "Out of scope variable",
        "error_type": "ScopeError",
        "explanation": "The variable `sum` is declared inside the `for` loop, which means its scope is limited to that loop. You are trying to return `sum` outside the loop, where it no longer exists."
    },
    {
        "language": "cpp",
        "code": "#include <iostream>\nint main() {\n    cout << \"Hello World\";\n    return 0;\n}",
        "description": "Missing std namespace",
        "error_type": "NameError",
        "explanation": "`cout` is defined in the `std` namespace in the `<iostream>` standard library. You must either write `std::cout` or add `using namespace std;` at the top of your file."
    },
    {
        "language": "cpp",
        "code": "class MyClass {\n    int value;\n};\nint main() {\n    MyClass obj;\n    obj.value = 5;\n    return 0;\n}",
        "description": "Private member access",
        "error_type": "AccessError",
        "explanation": "By default, members of a `class` in C++ are `private`. The variable `value` cannot be accessed directly from `main()`. You need to label it `public:` or provide a public setter method."
    },
    {
        "language": "cpp",
        "code": "#include <stdio.h>\nint main() {\n    printf(\"%d\\n\", \"Not a number\");\n    return 0;\n}",
        "description": "Format specifier mismatch",
        "error_type": "FormatError",
        "explanation": "You are using the `%d` format specifier, which expects an integer, but you are passing a string literal `\"Not a number\"`. Use `%s` for strings instead."
    },
    {
        "language": "cpp",
        "code": "int main() {\n    int arr[5] = {1, 2, 3, 4, 5};\n    arr[5] = 10;\n    return 0;\n}",
        "description": "Array index out of bounds",
        "error_type": "Warning/Runtime",
        "explanation": "The array `arr` has a size of 5, which means valid indices are 0 through 4. Accessing `arr[5]` is out of bounds and leads to undefined behavior."
    },
    
    # --- Python Snippets ---
    {
        "language": "python",
        "code": "def greet(name)\n    print(\"Hello \" + name)",
        "description": "Missing colon",
        "error_type": "SyntaxError",
        "explanation": "You forgot to place a colon (`:`) at the end of the function definition `def greet(name)`. In Python, headers like `def`, `if`, `for`, and `while` must end with a colon."
    },
    {
        "language": "python",
        "code": "def greet(name):\nprint(\"Hello \" + name)",
        "description": "Indentation error",
        "error_type": "IndentationError",
        "explanation": "The block of code inside the `greet` function must be indented. Python uses indentation to define code blocks."
    },
    {
        "language": "python",
        "code": "print(unknown_var)",
        "description": "Name not defined",
        "error_type": "NameError",
        "explanation": "You are trying to print a variable `unknown_var` that hasn't been defined or assigned a value yet."
    },
    {
        "language": "python",
        "code": "x = \"10\"\ny = x + 5",
        "description": "Type error (str + int)",
        "error_type": "TypeError",
        "explanation": "You cannot directly add a string (`\"10\"`) and an integer (`5`) together in Python. You should convert the string to an integer first using `int(x) + 5` or convert the integer to a string using `str(5) + x`."
    },
    {
        "language": "python",
        "code": "import non_existent_module",
        "description": "Import error",
        "error_type": "ImportError",
        "explanation": "The module `non_existent_module` could not be found. Make sure the module name is spelled correctly and that it is installed in your Python environment."
    },
    {
        "language": "python",
        "code": "def func():\n    return\n  print(\"Unreachable\")",
        "description": "Unexpected indent",
        "error_type": "IndentationError",
        "explanation": "There is an unexpected indentation on the `print` line. The number of leading spaces does not match the block level of the surrounding code."
    },
    {
        "language": "python",
        "code": "my_list = [1, 2, 3]\nprint(my_list[3])",
        "description": "Index out of range",
        "error_type": "IndexError",
        "explanation": "The list `my_list` has 3 elements, so valid indices are 0 to 2. You are trying to access index 3, which is out of range."
    },
    {
        "language": "python",
        "code": "my_dict = {'a': 1, 'b': 2}\nprint(my_dict['c'])",
        "description": "KeyError",
        "error_type": "KeyError",
        "explanation": "You are trying to look up the key `'c'` in `my_dict`, but that key does not exist in the dictionary."
    },
    {
        "language": "python",
        "code": "def divide(a, b):\n    return a / b\nprint(divide(10, 0))",
        "description": "Division by zero",
        "error_type": "ZeroDivisionError",
        "explanation": "You are attempting to divide 10 by 0, which is mathematically undefined and throws a `ZeroDivisionError` in Python."
    },
    {
        "language": "python",
        "code": "for i in range(10):\nprint(i)",
        "description": "Expected an indented block",
        "error_type": "IndentationError",
        "explanation": "The code inside the `for` loop needs to be indented. Python requires you to indent the block following loop declarations."
    },
    {
        "language": "python",
        "code": "import math\nprint(math.sqr(4))",
        "description": "AttributeError",
        "error_type": "AttributeError",
        "explanation": "The module `math` does not have a function named `sqr`. You likely meant to use `math.sqrt()` to calculate the square root."
    },
    {
        "language": "python",
        "code": "int_val = int(\"abc\")",
        "description": "ValueError",
        "error_type": "ValueError",
        "explanation": "You are trying to convert the string `\"abc\"` to an integer using `int()`. This fails because `\"abc\"` is not a valid base-10 number."
    }
]

def normalize_output(text, file_path):
    if not text: return ""
    escaped_path = re.escape(file_path)
    text = re.sub(escaped_path, "<source_file>", text, flags=re.IGNORECASE)
    filename = os.path.basename(file_path)
    text = text.replace(filename, "<source_file>")
    text = re.sub(r'In file included from .*:', '', text)
    text = re.sub(r'File ".*?",', 'File "<source_file>",', text)
    return text.strip()

def compile_cpp(code):
    with tempfile.NamedTemporaryFile(suffix=".cpp", delete=False, mode='w') as tmp:
        tmp.write(code)
        tmp_path = tmp.name
    try:
        result = subprocess.run(["g++", tmp_path, "-o", tmp_path + ".out"], capture_output=True, text=True)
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
        result = subprocess.run([sys.executable, tmp_path], capture_output=True, text=True)
        return normalize_output(result.stderr, tmp_path)
    except Exception as e:
        return f"System Error: {str(e)}"
    finally:
        clean_temp_files(tmp_path)

def clean_temp_files(base_path, extensions=[]):
    if os.path.exists(base_path): os.remove(base_path)
    for ext in extensions:
        p = base_path + ext
        if os.path.exists(p): os.remove(p)

def main():
    print(f"Generating data from {len(CODE_SNIPPETS)} snippets...")
    dataset = []
    
    for i, snippet in enumerate(CODE_SNIPPETS):
        lang = snippet["language"]
        code = snippet["code"]
        desc = snippet["description"]
        expl = snippet["explanation"]
        print(f"[{i+1}/{len(CODE_SNIPPETS)}] processing {lang}: {desc}")
        
        raw_error = compile_cpp(code) if lang == "cpp" else check_python(code)
        if not raw_error:
            raw_error = "(No compilation error output)"

        system_prompt = "You are an AI compiler tutor. Analyzing the user's code and compiler output, explain the exact cause of the error clearly and simply."
        user_prompt = f"Analyze the following {lang} code and explain the error:\n\n{code.strip()}\n\nCompiler Output:\n{raw_error}"
        
        entry = {
            "id": f"error_{i:03d}",
            "language": lang,
            "error_type": snippet["error_type"],
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
                {"role": "assistant", "content": expl}
            ]
        }
        dataset.append(entry)
        
    random.seed(42)
    random.shuffle(dataset)
    split_idx = int(len(dataset) * 0.8)
    train_data = dataset[:split_idx]
    val_data = dataset[split_idx:]
    
    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "data"), exist_ok=True)
    train_path = os.path.join(os.path.dirname(__file__), "..", "data", "train.jsonl")
    val_path = os.path.join(os.path.dirname(__file__), "..", "data", "val.jsonl")
    
    with open(train_path, "w") as f:
        for item in train_data:
            f.write(json.dumps(item) + "\n")
            
    with open(val_path, "w") as f:
        for item in val_data:
            f.write(json.dumps(item) + "\n")
            
    print("\n=== Dataset Statistics ===")
    print(f"Total Snippets: {len(dataset)}")
    print(f"Train Size: {len(train_data)}")
    print(f"Val Size: {len(val_data)}")
    
    cpp_count = sum(1 for d in dataset if d['language'] == 'cpp')
    py_count = sum(1 for d in dataset if d['language'] == 'python')
    print(f"C++ Snippets: {cpp_count}")
    print(f"Python Snippets: {py_count}")
    print(f"Outputs saved to data/train.jsonl and data/val.jsonl")

if __name__ == "__main__":
    main()
