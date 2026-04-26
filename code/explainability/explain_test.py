from explainability.explain_manager import explain
from explainability.explain_manager import print_explanation

text = "i have never tried commiting suicide , tho i do think about dieing , i been thinking about it pretty often"

#result = explain(text, method="shap")
#print_explanation(result)

result = explain(text, method="lime")
print(result)
