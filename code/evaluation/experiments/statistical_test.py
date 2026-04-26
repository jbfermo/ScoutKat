from scipy.stats import ttest_ind

def compare_models(modelA_scores, modelB_scores):
    t, p = ttest_ind(modelA_scores, modelB_scores)
    print(f"p-value: {p}")
    if p < 0.05:
        print("Result is statistically significant.")
    else:
        print("Result is NOT statistically significant.")

# Example usage:
# compare_models(modelA_scores, modelB_scores)
