import time

def measure_latency(classify, explain, text):
    start = time.time()
    prediction = classify(text)
    explanation = explain(text)
    end = time.time()
    latency = end - start
    print(f"Prediction: {prediction}")
    print(f"Explanation generated")
    print(f"Latency: {latency:.2f} seconds")

# Example usage:
# measure_latency(classify, explain, text)

import pandas as pd
test_csv = "data/processed/test.csv"
test_df = pd.read_csv(test_csv)
posts = test_df["text"].tolist()

# Example: measure latency for first post
# measure_latency(classify, explain, posts[0])