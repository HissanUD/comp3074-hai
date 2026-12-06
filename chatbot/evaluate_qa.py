import csv
import os
import chatbot

this_path = os.path.dirname(__file__)

inputs = []
targets = []
with open(f"{this_path}/../evaluation/qa_test.csv", newline='', encoding='UTF-8') as csv_file:
    reader = csv.DictReader(csv_file)
    for row in reader:
        inputs.append(row['input'])
        targets.append(row['target'])

precisions = []
recalls = []
reciprocal_ranks = []
wrong_top = []
outcomes = {'answered correctly': 0, 'answered wrongly': 0, 'confirmed first': 0, 'rejected': 0}
outside_outcomes = {'rejected': 0, 'confirmed first': 0, 'answered': 0}

for text, target in zip(inputs, targets):
    ranked = list(enumerate(chatbot.search_docs(text)))
    ranked.sort(key=lambda score: score[1], reverse=True)
    order = [index for index, score in ranked]
    level = chatbot.does_result_pass_threshold(ranked[0])

    if target == '':
        if level == 'answer':
            outside_outcomes['answered'] += 1
        elif level == 'confirm':
            outside_outcomes['confirmed first'] += 1
        else:
            outside_outcomes['rejected'] += 1
        continue

    relevant = [index for index, question in enumerate(chatbot.questions) if question == target]
    top_correct = order[0] in relevant
    if top_correct:
        precisions.append(1)
    else:
        precisions.append(0)
    recalls.append(len([index for index in order[:5] if index in relevant]) / len(relevant))
    for position, index in enumerate(order, start=1):
        if index in relevant:
            reciprocal_ranks.append(1 / position)
            break

    if level == 'answer' and top_correct:
        outcomes['answered correctly'] += 1
    elif level == 'answer':
        outcomes['answered wrongly'] += 1
    elif level == 'confirm':
        outcomes['confirmed first'] += 1
    else:
        outcomes['rejected'] += 1
    if not top_correct:
        wrong_top.append((text, chatbot.questions[order[0]], ranked[0][1]))

print(f"QA search: {len(precisions)} questions in the dataset, {len(inputs) - len(precisions)} not in it")
print(f"Precision@1: {sum(precisions) / len(precisions):.3f}")
print(f"Recall@5:    {sum(recalls) / len(recalls):.3f}")
print(f"MRR:         {sum(reciprocal_ranks) / len(reciprocal_ranks):.3f}")
print("\nThree-tier outcome, questions in the dataset:", outcomes)
print("Three-tier outcome, questions not in the dataset:", outside_outcomes)
print("\nIn-dataset questions whose top match was wrong:")
for text, matched, score in wrong_top:
    print(f"  '{text}' matched '{matched}' (score {score:.2f})")
