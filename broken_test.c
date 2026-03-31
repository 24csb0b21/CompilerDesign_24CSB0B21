# AI Compiler Tutor (CompilerWhisperer)

An AI-powered application that translates complex compiler error messages into plain English explanations with actionable fixes. Now with **Ollama/Llama2 integration** for intelligent error analysis and **automatic code compilation with error capture**.

## Getting Started

### Prerequisites
- Node.js (for the frontend)
- Python 3.10+ (for the backend)
- `pip` (Python package manager)
- **Ollama** (locally running Llama instance) - [Download here](https://ollama.ai/)
- **Compilers**: `gcc`, `g++` (for C/C++ compilation)

### 1. Setup Ollama (One-time Setup)

First, install and run Ollama locally:
```bash
# Install Ollama from https://ollama.ai/
# Then pull the Llama2 model:
ollama pull llama2
# Start Ollama server (runs on port 11434 by default)
ollama serve
```

Keep this terminal open - Ollama needs to be running while you use the app.

### 2. Setup Backend
Open a new terminal in the `backend` folder:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py
```
> The backend server will start at `http://127.0.0.1:8000`

### 3. Setup Frontend
Open a **new** terminal in the `frontend` folder:
```bash
cd frontend
npm install
npm run dev
```
> The frontend UI will be available at `http://localhost:5173`

## How to Use

1. **Write your code** in the "Source Code" text area
2. **Select the language** (C++, C, or Python)
3. **Click "Compile & Capture Error"** - The app will:
   - Compile your code using the appropriate compiler
   - Auto-capture any compiler errors
   - Populate the "Compiler Error" field automatically
4. **Click "Explain This Error"** - The AI will:
   - Use Ollama/Llama2 to generate an intelligent explanation
   - Provide a fix suggestion
   - Show relevant programming concepts
   - Display security warnings (if applicable)

## Project Structure
- **backend/**: FastAPI application (Python) handling compilation and AI integration.
  - `app/main.py`: Entry point for the API with `/compile` and `/analyze` endpoints.
  - `app/schemas.py`: Data models for requests and responses.
  - `app/services/ai_service.py`: Error analysis logic with Ollama integration.
  - `app/services/compiler_service.py`: Handles code compilation and error capture.
  - `app/services/ollama_service.py`: Interface to Ollama/Llama2 for AI-powered explanations.
- **frontend/**: React + Vite application.
  - `src/App.jsx`: The main UI component with compile and analyze buttons.
  - `src/index.css`: Styling with Tailwind CSS.

## Key Features
- **AI-Powered Error Explanations**: Uses Ollama/Llama2 for intelligent error analysis
- **Automatic Compilation**: Click to compile code in C++, C, or Python
- **Error Auto-Capture**: Compiler errors are automatically captured and populated
- **Modern UI**: Dark-themed interface with smooth animations
- **Fallback Mode**: If Ollama is unavailable, falls back to predefined explanations
- **Security Analysis**: Checks code for potential security issues

## New Endpoints

### `/compile` (POST)
Compiles source code and captures compiler errors.
```json
Request:
{
  "source_code": "int main() { cout << x; }",
  "language": "cpp"
}

Response:
{
  "success": false,
  "error_message": "error: 'x' was not declared in this scope",
  "output_file": null
}
```

### `/analyze` (POST)
Analyzes a compiler error using Ollama/Llama2.
```json
Request:
{
  "source_code": "int main() { cout << x; }",
  "error_message": "error: 'x' was not declared in this scope",
  "language": "cpp"
}

Response:
{
  "simplified_explanation": "...",
  "fix_suggestion": "...",
  "relevant_concept": "Variable Declaration",
  "security_warnings": [],
  "accuracy_score": 0.92
}
```

## Troubleshooting

### "Failed to connect to the analysis engine"
- Make sure the backend is running (`python run.py`)
- Check that port 8000 is not in use

### "Failed to connect to the compilation engine"
- Disable Ollama temporarily (rename `app/services/ollama_service.py`)
- Restart the backend
- The predefined explanations will be used

### Compilation fails
- Make sure you have `gcc` and `g++` installed (on macOS: `brew install gcc`)
- On macOS, you might need to use `gcc-13` or similar

## Features
- Modern, dark-themed UI with smooth animations.
- Automatic code compilation with error capture.
- AI-powered error explanations using Ollama/Llama2.
- Fallback to predefined explanations if Ollama is unavailable.
- Security analysis for generated explanations.

