import random
import pandas as pd
from evaluation.evaluate import evaluate_model

# add noise to test posts and evaluate model performance
def add_noise(text):
    emojis = ["😂", "🔥", "💀", "😅"]
    slang = ["pls", "u", "idk", "lmao"]
    words = text.split()
    if random.random() < 0.3:
        idx = random.randint(0, len(words)-1)
        words[idx] = words[idx] + random.choice(["x", "z"])
    if random.random() < 0.3:
        words.append(random.choice(emojis))
    if random.random() < 0.3:
        words[random.randint(0,len(words)-1)] = random.choice(slang)
    return " ".join(words)

# load test data and create noisy version
test_csv = "data/processed/test.csv"
test_df = pd.read_csv(test_csv)
posts = test_df["text"].tolist()
noisy_posts = [add_noise(p) for p in posts]

# save noisy posts to a temporary CSV for evaluation
noisy_df = test_df.copy()
noisy_df["text"] = noisy_posts
noisy_csv = "data/processed/test_noisy.csv"
noisy_df.to_csv(noisy_csv, index=False)

# evaluate model on clean and noisy data
model_type = "distilbert"
model_dir = f"models/{model_type}/final_model"
acc_clean, report_clean, _ = evaluate_model(model_type, model_dir, test_csv)
acc_noisy, report_noisy, _ = evaluate_model(model_type, model_dir, noisy_csv)

# print results function
def print_metrics(acc, report, label=""):
    print(f"{label} Accuracy: {acc}")
    print(f"{label} Precision: {report['weighted avg']['precision']:.2f}")
    print(f"{label} Recall: {report['weighted avg']['recall']:.2f}")

print_metrics(acc_clean, report_clean, label="Clean")
print_metrics(acc_noisy, report_noisy, label="Noisy")