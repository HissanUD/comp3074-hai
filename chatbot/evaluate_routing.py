import csv
import os
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
import chatbot

this_path = os.path.dirname(__file__)

labels = ['greeting', 'set_name', 'ask_name', 'help', 'outfit', 'show_outfits', 'delete_outfit',
          'small_talk', 'small_talk_thanks', 'small_talk_identity', 'small_talk_mood', 'small_talk_bye',
          'small_talk_compliment', 'small_talk_weather', 'question']

inputs = []
expected = []
with open(f"{this_path}/../evaluation/routing_test.csv", newline='', encoding='UTF-8') as csv_file:
    reader = csv.DictReader(csv_file)
    for row in reader:
        inputs.append(row['input'])
        expected.append(row['expected'])

predicted = [chatbot.route(text) for text in inputs]

print("Routing (similarity-based intent matching)")
print(f"Accuracy: {accuracy_score(expected, predicted):.3f}")
print(f"Macro F1: {f1_score(expected, predicted, average='macro', zero_division=0):.3f}")
print(classification_report(expected, predicted, labels=labels, zero_division=0))
print("Confusion matrix (rows = expected, columns = predicted, in the order of labels):")
print(confusion_matrix(expected, predicted, labels=labels))

baseline = DummyClassifier(strategy='most_frequent')
baseline.fit([[0]] * len(chatbot.intents), chatbot.intents)
baseline_predicted = baseline.predict([[0]] * len(inputs))
print("\nBaseline (DummyClassifier, always predicts the most frequent intent in intents.csv:",
      baseline_predicted[0] + ")")
print(f"Accuracy: {accuracy_score(expected, baseline_predicted):.3f}")
print(f"Macro F1: {f1_score(expected, baseline_predicted, average='macro', zero_division=0):.3f}")

print("\nMisrouted inputs:")
for text, wanted, got in zip(inputs, expected, predicted):
    if wanted != got:
        print(f"  '{text}': expected {wanted}, got {got}")
