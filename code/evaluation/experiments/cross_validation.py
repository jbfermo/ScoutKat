from sklearn.model_selection import KFold

def cross_validate(dataset, train_model, evaluate, k=5):
    kf = KFold(n_splits=k)
    fold_results = []
    for fold, (train_index, test_index) in enumerate(kf.split(dataset)):
        train_data = [dataset[i] for i in train_index]
        test_data = [dataset[i] for i in test_index]
        model = train_model(train_data)
        metrics = evaluate(model, test_data)
        fold_results.append(metrics)
        print(f"Fold {fold+1}: {metrics}")
    return fold_results

# Example usage:
# cross_validate(dataset, train_model, evaluate)
