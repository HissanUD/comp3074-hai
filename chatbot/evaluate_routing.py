import csv
import os
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
import chatbot

this_path = os.path.dirname(__file__)

labels = ['greeting', 'set_name', 'ask_name', 'help', 'outfit', 'show_outfits', 'delete_outfit',
          'small_talk', 'small_talk_thanks', 'small_talk_identity', 'small_talk_mood', 'small_talk_bye',
          'small_talk_compliment', 'small_talk_weather', 'question']

# TODO 1: read evaluation/routing_test.csv with csv.DictReader into two lists, inputs and expected
#         (the file is at f"{this_path}/../evaluation/routing_test.csv")

# TODO 2: predicted = route() for every input

# TODO 3: print accuracy_score, f1_score (average='macro'), classification_report (zero_division=0)
#         and confusion_matrix (labels=labels)

# TODO 4: baseline: DummyClassifier(strategy='most_frequent') fitted on chatbot.intents,
#         then predict one per test input and print its accuracy and macro F1

# TODO 5: print every misrouted input with its expected and predicted intent
