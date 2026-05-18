from explainability.explain_manager import explain
from explainability.explain_manager import print_explanation

text = "my name is adama and im planning to visit family in texas because the family dog died."

result = explain(text, method="shap")
print_explanation(result)

