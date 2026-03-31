# Compiler Explanations Comparison Report

## error_000: Missing semicolon (cpp)

### Broken Code
```cpp
#include <iostream>
int main() {
    int x = 10
    std::cout << x << std::endl;
    return 0;
}
```

### Raw Compiler Output
```text
<source_file>: In function 'int main()':
<source_file>:5:5: error: expected ',' or ';' before 'std'
    5 |     std::cout << x << std::endl;
      |     ^~~
```

### Baseline Explanation
> It looks like you forgot to put a semicolon ';' at the end of the previous line, right before 'std'.

---

## error_001: Undeclared variable (cpp)

### Broken Code
```cpp
#include <iostream>
int main() {
    std::cout << x << std::endl;
    return 0;
}
```

### Raw Compiler Output
```text
<source_file>: In function 'int main()':
<source_file>:4:18: error: 'x' was not declared in this scope
    4 |     std::cout << x << std::endl;
      |                  ^
```

### Baseline Explanation
> You used 'x' but it hasn't been declared. Did you forget to define it, spell it incorrectly, or miss an #include?

---

## error_002: Invalid conversion (Type Mismatch) (cpp)

### Broken Code
```cpp
int main() {
    int* ptr = "hello";
    return 0;
}
```

### Raw Compiler Output
```text
<source_file>: In function 'int main()':
<source_file>:3:16: error: cannot convert 'const char*' to 'int*' in initialization
    3 |     int* ptr = "hello";
      |                ^~~~~~~
      |                |
      |                const char*
```

### Baseline Explanation
> You are trying to initialize a variable of type 'int*' with a value of type 'const char*', which is not allowed.

---

## error_003: Template type mismatch (cpp)

### Broken Code
```cpp
#include <vector>
int main() {
    std::vector<int> v;
    v.push_back("string");
    return 0;
}
```

### Raw Compiler Output
```text
<source_file>: In function 'int main()':
<source_file>:5:16: error: no matching function for call to 'push_back(const char [7])'
    5 |     v.push_back("string");
      |     ~~~~~~~~~~~^~~~~~~~~~
<source_file>:5:16: note: there are 2 candidates
68,
                 from <source_file>:2:
C:/WinLibs/mingw64/include/c++/15.2.0/bits/stl_vector.h:1416:7: note: candidate 1: 'void std::vector<_Tp, _Alloc>::push_back(const value_type&) [with _Tp = int; _Alloc = std::allocator<int>; value_type = int]' (near match)
 1416 |       push_back(const value_type& __x)
      |       ^~~~~~~~~
C:/WinLibs/mingw64/include/c++/15.2.0/bits/stl_vector.h:1416:7: note: conversion of argument 1 would be ill-formed:
<source_file>:5:17: error: invalid conversion from 'const char*' to 'std::vector<int>::value_type' {aka 'int'} [-fpermissive]
    5 |     v.push_back("string");
      |                 ^~~~~~~~
      |                 |
      |                 const char*
C:/WinLibs/mingw64/include/c++/15.2.0/bits/stl_vector.h:1433:7: note: candidate 2: 'void std::vector<_Tp, _Alloc>::push_back(value_type&&) [with _Tp = int; _Alloc = std::allocator<int>; value_type = int]' (near match)
 1433 |       push_back(value_type&& __x)
      |       ^~~~~~~~~
C:/WinLibs/mingw64/include/c++/15.2.0/bits/stl_vector.h:1433:7: note: conversion of argument 1 would be ill-formed:
<source_file>:5:17: error: invalid conversion from 'const char*' to 'std::vector<int>::value_type' {aka 'int'} [-fpermissive]
    5 |     v.push_back("string");
      |                 ^~~~~~~~
      |                 |
      |                 const char*
```

### Baseline Explanation
> You are trying to add an element of the wrong type to a container (like a vector). Make sure the type matches the container's declaration.

---

## error_004: Undefined reference (Linker Error) (cpp)

### Broken Code
```cpp
void foo();
int main() {
    foo();
    return 0;
}
```

### Raw Compiler Output
```text
C:/WinLibs/mingw64/bin/../lib/gcc/x86_64-w64-mingw32/15.2.0/../../../../x86_64-w64-mingw32/bin/ld.exe: C:\Users\DCHARA~1\AppData\Local\Temp\ccsVWB5W.o:tmp103rw024.cp:(.text+0xe): undefined reference to `foo()'
collect2.exe: error: ld returned 1 exit status
```

### Baseline Explanation
> The linker could not find the definition for 'foo()'. You may have declared the function but forgot to implement it, or forgot to link the required file.

---

## error_005: Missing colon (python)

### Broken Code
```python
def greet(name)
    print("Hello " + name)
```

### Raw Compiler Output
```text
File "<source_file>", line 2
    def greet(name)
                   ^
SyntaxError: expected ':'
```

### Baseline Explanation
> It looks like you are missing a colon ':' at the end of a statement, such as an if block, loop, or function definition.

---

## error_006: Indentation error (python)

### Broken Code
```python
def greet(name):
print("Hello " + name)
```

### Raw Compiler Output
```text
File "<source_file>", line 3
    print("Hello " + name)
    ^^^^^
IndentationError: expected an indented block after function definition on line 2
```

### Baseline Explanation
> You have an indentation error. The code block following a colon ':' must be indented correctly.

---

## error_007: Name not defined (python)

### Broken Code
```python
print(unknown_var)
```

### Raw Compiler Output
```text
Traceback (most recent call last):
  File "<source_file>", line 2, in <module>
    print(unknown_var)
          ^^^^^^^^^^^
NameError: name 'unknown_var' is not defined
```

### Baseline Explanation
> You tried to use a variable or function named 'unknown_var', but it hasn't been defined yet. Make sure you spelled it correctly and defined it before using it.

---

## error_008: Type error (str + int) (python)

### Broken Code
```python
x = "10"
y = x + 5
```

### Raw Compiler Output
```text
Traceback (most recent call last):
  File "<source_file>", line 3, in <module>
    y = x + 5
        ~~^~~
TypeError: can only concatenate str (not "int") to str
```

### Baseline Explanation
> You are trying to add a int to a string. You need to convert the int to a string first using str().

---

## error_009: Import error (python)

### Broken Code
```python
import non_existent_module
```

### Raw Compiler Output
```text
Traceback (most recent call last):
  File "<source_file>", line 2, in <module>
    import non_existent_module
ModuleNotFoundError: No module named 'non_existent_module'
```

### Baseline Explanation
> The module 'non_existent_module' could not be found. Check if the library is installed or if there is a typo in the import statement.

---

## error_010: Unexpected indent (python)

### Broken Code
```python
def func():
    return
  print("Unreachable")
```

### Raw Compiler Output
```text
File "<source_file>", line 4
    print("Unreachable")
                        ^
IndentationError: unindent does not match any outer indentation level
```

### Baseline Explanation
> Your indentation does not align with the rest of your code. Check your spaces or tabs.

---

