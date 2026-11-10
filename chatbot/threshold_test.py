# Threshold test for the QA search in chatbot.py.
# Written by Claude (AI) as a one-off testing tool. Not part of the submitted chatbot.
# Run from anywhere:  python chatbot/threshold_test.py

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import chatbot

# Questions the bot SHOULD answer: (what the user types, the dataset question it should match)
should_answer = [
    ("what's the difference between stocks and bonds", "what are stocks and bonds"),
    ("how do they make jerky", "how is jerky made"),
    ("how long was nixon president for", "how long was richard nixon a president"),
    ("when did washington die", "when did george washington died?"),
    ("what's the SI unit for pressure", "what is the si unit of pressure"),
    ("what causes bowel obstruction", "what causes a small bowel obstruction"),
    ("how big is cowboys stadium", "what is the capacity of the cowboy stadium"),
    ("when will halley's comet come back", "when is halley's comet next"),
    ("what is spelt flour made from", "what is spelt flour"),
    ("how many albums did dmx sell", "how many albums has dmx sold to this date"),
    ("what is black hairy tongue", "what is black hairy tongue disease"),
    ("what was casey anthony charged with", "what are the charges against Casey Anthony"),
]

# Questions the bot should NOT answer (not in the dataset)
should_not_answer = [
    "pizza recipe",
    "where is j cole from",
    "what is my favourite colour",
    "how do I bake a chocolate cake",
    "how do I fix my bike chain",
    "what time is it",
    "what is the best programming language",
    "who is the lecturer for this module",
]


def top_match(text):
    """Return (score, matched question) for the best match, using the chatbot's own functions."""
    index, score = chatbot.rank_search(chatbot.search_docs(text))
    return float(score), chatbot.questions[index]


# 1. Score every test question once
results = []  # (kind, user text, score, matched question, right match?)
for text, expected in should_answer:
    score, matched = top_match(text)
    right = matched.strip().lower() == expected.strip().lower()
    results.append(("answer", text, score, matched, right))
for text in should_not_answer:
    score, matched = top_match(text)
    results.append(("reject", text, score, matched, False))

print("SCORES")
print(f"{'kind':<7} {'score':>5}  {'verdict':<9} you typed  ->  matched")
for kind, text, score, matched, right in sorted(results, key=lambda r: r[2], reverse=True):
    if kind == "answer":
        verdict = "RIGHT" if right else "WRONG"
    else:
        verdict = "NOT IN DS"
    print(f"{kind:<7} {score:5.2f}  {verdict:<9} {text}  ->  {matched}")

# 2. What each threshold would do (the bot answers when score > threshold)
print()
print("THRESHOLDS")
print(f"{'threshold':>9}  {'right answers':>13}  {'wrong answers':>13}  {'missed':>6}  {'correct rejects':>15}")
for threshold in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]:
    right_answers = wrong_answers = missed = correct_rejects = 0
    for kind, text, score, matched, right in results:
        answered = score > threshold
        if kind == "answer":
            if not answered:
                missed += 1
            elif right:
                right_answers += 1
            else:
                wrong_answers += 1
        else:
            if answered:
                wrong_answers += 1
            else:
                correct_rejects += 1
    print(f"{threshold:>9}  {right_answers:>13}  {wrong_answers:>13}  {missed:>6}  {correct_rejects:>15}")
