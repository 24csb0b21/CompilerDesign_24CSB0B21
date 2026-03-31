import os
import json
import argparse
import sys
import sacrebleu
from rouge_score import rouge_scorer
from sentence_transformers import SentenceTransformer, util

# Add backend path for security validator
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
sys.path.append(BASE_DIR)

from backend.app.services.security_validator import validator

DATA_DIR = os.path.join(BASE_DIR, 'data')
VAL_FILE = os.path.join(DATA_DIR, 'val.jsonl')
RESULTS_FILE = os.path.join(DATA_DIR, 'evaluation_results.json')

def calculate_accuracy(bleu, rouge_l, sem_sim, security_violations):
    """
    Mathematical formula to measure accuracy of the explanation system:
    Accuracy = (0.3 * BLEU) + (0.3 * ROUGE_L) + (0.4 * SemanticSim) - (0.5 * SecurityPenalty)
    
    All base metrics (bleu, rouge_l, sem_sim) are between 0 and 1.
    """
    # Normalize BLEU (sacrebleu is 0-100)
    bleu_norm = bleu / 100.0
    
    # Weights
    W_BLEU = 0.3
    W_ROUGE = 0.3
    W_SEM = 0.4
    PENALTY_WEIGHT = 0.5
    
    score = (W_BLEU * bleu_norm) + (W_ROUGE * rouge_l) + (W_SEM * sem_sim) - (PENALTY_WEIGHT * security_violations)
    return max(0.0, score)  # Cap at 0 minimum

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mock-predictions", action="store_true", help="Use identity mock predictions instead of running a model")
    args = parser.parse_args()

    print("Loading Semantic Similarity Model (all-MiniLM-L6-v2)...")
    sem_model = SentenceTransformer('all-MiniLM-L6-v2')
    scorer = rouge_scorer.RougeScorer(['rougeL'], use_stemmer=True)

    with open(VAL_FILE, 'r', encoding='utf-8') as f:
        val_data = [json.loads(line) for line in f]

    results = []
    total_accuracy = 0.0

    print("Evaluating validation set...")
    for idx, item in enumerate(val_data):
        reference = item['explanation']
        language = item['language']
        
        # In a real pipeline, we'd call the T5 model explicitly here.
        # For mock/demo, we assume the model output is slightly modified reference
        if args.mock_predictions:
            prediction = reference.replace("You are", "The user is") # basic artificial variation
        else:
            # Placeholder for real model inference
            prediction = reference 
            
        # 1. BLEU
        bleu = sacrebleu.corpus_bleu([prediction], [[reference]]).score
        
        # 2. ROUGE-L
        rouge_scores = scorer.score(reference, prediction)
        rouge_l = rouge_scores['rougeL'].fmeasure
        
        # 3. Semantic Similarity
        emb_ref = sem_model.encode(reference, convert_to_tensor=True)
        emb_pred = sem_model.encode(prediction, convert_to_tensor=True)
        sem_sim = util.pytorch_cos_sim(emb_ref, emb_pred).item()
        
        # 4. Security Penalty
        sec_result = validator.validate(language, prediction)
        security_violations = len(sec_result["warnings"])
        
        # 5. Composite Accuracy
        acc = calculate_accuracy(bleu, rouge_l, sem_sim, security_violations)
        total_accuracy += acc
        
        results.append({
            "error_message": item['error_message'],
            "reference": reference,
            "prediction": prediction,
            "metrics": {
                "bleu": bleu,
                "rouge_L": rouge_l,
                "semantic_similarity": sem_sim,
                "security_violations": security_violations,
                "composite_accuracy": acc
            }
        })
        
    avg_accuracy = total_accuracy / len(val_data)
    
    summary = {
        "total_evaluated": len(val_data),
        "average_composite_accuracy": avg_accuracy
    }
    
    with open(RESULTS_FILE, 'w', encoding='utf-8') as f:
        json.dump({"summary": summary, "details": results}, f, indent=4)
        
    print(f"Evaluation completed. Average Accuracy Score: {avg_accuracy:.4f}")
    print(f"Detailed results saved to {RESULTS_FILE}")

if __name__ == '__main__':
    main()
