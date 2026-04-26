from evaluation.evaluate import evaluate_model
from evaluation.evaluate import evaluate_distilbert_xai
#from evaluation.experiments.data_analysis import evaluate_distilbert_xai
import pprint

if __name__ == "__main__":
    print("Choose model to evaluate:")
    print("1: BERT")
    print("2: DistilBERT")
    print("3: DistilBERT with XAI")
    choice = input("Enter 1, 2, or 3: ").strip()

    model_dir_bert = "models/bert/final_model"
    model_dir_distilbert = "models/distilbert/final_model"
    test_csv = "data/processed/test.csv"

    if choice == "1":
        acc, report, preds = evaluate_model("bert", model_dir_bert, test_csv)
        print("\n=== BERT Evaluation ===")
        print(f"Validation Accuracy: {acc}")
        print(report)
    elif choice == "2":
        acc, report, preds = evaluate_model("distilbert", model_dir_distilbert, test_csv)
        print("\n=== DistilBERT Evaluation ===")
        print(f"Validation Accuracy: {acc}")
        print(report)
    elif choice == "3":
        acc, report, preds, xai_expls = evaluate_distilbert_xai(model_dir_distilbert, test_csv)
        print("\n=== DistilBERT XAI Evaluation ===")
        print(f"Validation Accuracy: {acc}")
        print(report)
        print("\nSample XAI Explanation:")
        pprint.pprint(xai_expls[0])
    else:
        print("Invalid input. Defaulting to BERT.")
        acc, report, preds = evaluate_model("bert", model_dir_bert, test_csv)
        print("\n=== BERT Evaluation ===")
        print(f"Validation Accuracy: {acc}")
        print(report)
