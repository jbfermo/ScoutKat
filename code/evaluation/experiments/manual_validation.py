import random

def sample_predictions(predictions, n=50):
    samples = random.sample(predictions, n)
    for post, pred in samples:
        print(f"Post: {post}\nPrediction: {pred}\nCorrect? (y/n)")

# Example usage:
# sample_predictions(list_of_post_pred_pairs)
