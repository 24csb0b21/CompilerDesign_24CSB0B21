import json
import os
import sys

# Add project root to path so we can import backend
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app.services.baseline_explainer import BaselineExplainer

def main():
    jsonl_path = os.path.join(os.path.dirname(__file__), '..', "compiler_errors.jsonl")
    report_path = os.path.join(os.path.dirname(__file__), '..', "comparison_results.md")
    
    if not os.path.exists(jsonl_path):
        print(f"Error: {jsonl_path} not found.")
        return
        
    explainer = BaselineExplainer()
    results = []
    
    with open(jsonl_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                data = json.loads(line)
                language = data.get("language")
                raw_output = data.get("compiler_output_cleaned", "")
                
                # Generate baseline explanation
                baseline_explanation = explainer.explain(language, raw_output)
                
                results.append({
                    "id": data.get("id"),
                    "description": data.get("description"),
                    "language": language,
                    "raw_output": raw_output,
                    "baseline_explanation": baseline_explanation,
                    "broken_code": data.get("broken_code")
                })
                
    # Write report
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("# Compiler Explanations Comparison Report\n\n")
        
        for res in results:
            f.write(f"## {res['id']}: {res['description']} ({res['language']})\n\n")
            f.write("### Broken Code\n")
            f.write(f"```{res['language']}\n{res['broken_code']}\n```\n\n")
            f.write("### Raw Compiler Output\n")
            f.write(f"```text\n{res['raw_output']}\n```\n\n")
            f.write("### Baseline Explanation\n")
            f.write(f"> {res['baseline_explanation']}\n\n")
            f.write("---\n\n")
            
    print(f"Successfully generated comparison report at {report_path}")

if __name__ == "__main__":
    main()
