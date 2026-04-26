from explainability.explain_manager import explain
from explainability.explain_manager import print_explanation

text = "i have never tried committing though , tho i do think about what it would be like , i been thinking about it pretty often"

result = explain(text, method="shap")
print_explanation(result)

