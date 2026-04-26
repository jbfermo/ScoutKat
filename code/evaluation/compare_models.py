from evaluate import evaluate_model

models = ["distilbert", "bert"]
results = {}

for model_type in models:
    model_dir = f"models/{model_type}/final_model"
    test_csv = "data/processed/test.csv"

    acc, report, _ = evaluate_model(model_type, model_dir, test_csv)
    results[model_type] = {"accuracy": acc, "report": report}

print("\n=== Model Comparison ===")
for m, res in results.items():
    print(f"\n{m.upper()}: Accuracy = {res['accuracy']:.4f}")
