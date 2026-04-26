from explainability.explain_manager import predict_label

if __name__ == "__main__":
    text = input("Enter text to classify: ")
    label, confidence = predict_label(text)
    print(f"Predicted label: {'risk' if label == 1 else 'safe'}")
    print(f"Confidence: {confidence:.4f}")