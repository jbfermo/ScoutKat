# User-Centered Evaluation
# Provide posts, collect feedback, compute SUS

def show_post_and_collect_feedback(post, explanation):
    print(f"Post: {post}")
    print(f"Explanation: {explanation}")
    # Collect SUS questionnaire answers
    sus_questions = [
        "The system was easy to use",
        "The explanations were clear",
        "I trust the model's decision"
    ]
    answers = []
    for q in sus_questions:
        ans = input(f"Rate 1-5: {q} ")
        answers.append(int(ans))
    return answers

# Example usage:
# show_post_and_collect_feedback(post, explanation)
