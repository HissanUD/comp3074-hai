import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import chatbot

# Step 4d: check that route sends each input to the right place
# (what the user types, where it should go)
tests = [
    # the five checkpoint test prompts
    ("Hi", "greeting"),
    ("Hello", "greeting"),
    ("What is my name", "ask_name"),
    ("How are you", "small_talk"),
    ("What can you do", "help"),
    ("What are stocks and bonds", "question"),
    # reworded intent inputs (not in intents.csv)
    ("hey there", "greeting"),
    ("good morning bot", "greeting"),
    ("my name is Hissan", "set_name"),
    ("my name is Hissan Uddin", "set_name"),
    ("call me Sam", "set_name"),
    ("I'm called Hissan", "set_name"),
    ("what's my name again", "ask_name"),
    ("do you know who I am", "ask_name"),
    ("how are you today", "small_talk"),
    ("how is it going", "small_talk"),
    ("what can I do with you", "help"),
    ("help me", "help"),
    ("help", "help"),
    # QA questions (should all go to question)
    ("what is spelt flour", "question"),
    ("how is jerky made", "question"),
    ("when did george washington die", "question"),
    ("what is the si unit of pressure", "question"),
    ("who is the president", "question"),
    ("what is my favourite colour", "question"),
    ("how do you make bread", "question"),
    ("what can you tell me about bonds", "question"),
    ("what did chaucer do", "question"),
]

print(f"{'you typed':35} {'expected':11} {'got':11}")
wrong = 0
for text, expected in tests:
    got = chatbot.route(text)
    mark = "" if got == expected else "  <-- WRONG"
    if got != expected:
        wrong += 1
    print(f"{text!r:35} {expected:11} {got:11}{mark}")

print()
print(f"wrong: {wrong} of {len(tests)}")
