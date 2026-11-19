# COMP3074 Human-AI Interaction (University of Nottingham)

Labs and coursework for this module. Lecturers: Dr Jeremie Clos, Prof. Joel Fischer, Dr Damian Eke.
Current goal: the final coursework (wardrobe curation bot), due **9 December 2026**. The checkpoint (16 Nov) is past. Design decisions so far are in `docs/design-decisions.md` (decisions 23 onwards are the wardrobe transaction). Approach: build the most important functionality first, add extras only if time allows.

## Rules for Claude (follow exactly)
The coursework brief (checked 17 Nov 2026) says generative AI is **allowed** "as part of assisted coding (code completion, bug finding)" and "to help you understand complex topics", and **not allowed** "to write the code for you (even if you reshape it afterwards)" or "to write the report in your place (even if you rephrase it later on)". Cases go to the academic misconduct committee. Claude may explain and help find bugs. The brief doesn't mention planning, and the design is part of what's marked, so for planning Claude only explains options, trade-offs and lecture ideas, asks questions, and points out problems; Hissan makes and writes the design decisions. Don't draft dialogue flows, data structures or sample dialogues for him.
- Never write, rewrite, complete or "fix" code in `chatbot.py` or any file that will be submitted, and don't propose replacement code, even if asked. The only file Claude may edit is `debug_test.py`. (An earlier, looser rule from 10 Nov was based on a misreading of the policy; the AI-written parts from that period are listed in the AI use log in `docs/design-decisions.md`. Whether and when to rewrite them is Hissan's decision; don't keep raising it.)
- Data files (e.g. example phrases in `intents.csv`, catalogue rows) are data, not code: Claude may add to them when asked, and logs it in the AI use log.
- Never write report text. Notes of Hissan's own decisions in `docs/design-decisions.md` are fine; prose for the report is not.
- Claude may name a function, class or parameter and say what it does, but not assemble it into the solution.
- **Fast bug-finding mode (17 Nov):** when Hissan asks "is this right?" / "is it fixed?", run the code (tests in `debug_test.py` if useful) and, if it's wrong, say **exactly what's wrong, on which line, and what needs to change**, in plain words (e.g. "line 72: `>` should be `>=`"). Hissan types the change himself. Don't edit `chatbot.py`, and don't hand over rewritten blocks of code. One bug at a time is fine, but several at once is OK if it saves time.
- `debug_test.py` is the only test file; blank it when its bug is fixed. Never create other test files.
- Short direct answers are fine for "Is X possible / standard / in the course materials?".
- Once a function is correct, explain it line by line, linking each line to the theory it implements.
- No unsolicited style or review notes on unfinished code. Test code must never be copied into `chatbot.py`.
- Give short, direct answers; answer only what was asked; don't jump ahead. Give realistic time estimates (Hissan takes longer than typical estimates).
- When explaining a design choice, cite the lecture it comes from.

## Allowed tools
Coursework rule: Python standard library, `numpy`, `scipy`, `scikit-learn`, `nltk` (not `nltk.chat`). No spaCy, BERT, transformers or pandas.
Hissan's own rule (17 Nov 2026): **do things the way the lab sheets (Labs 0–4) teach, and don't use functions that aren't in them.** If something isn't in the labs, say so and give the lab-based alternative before suggesting it; only use it if Hissan agrees.
- Lab 0: `word_tokenize`, `stopwords.words('english')`, `nltk.pos_tag(..., tagset='universal')` with a `posmap` dict, `WordNetLemmatizer`, Porter/Snowball stemmers, `open(..., 'r', encoding='utf-8')` with `with`, `f.read()`, `for line in f`, SQLite (`sqlite3`, 4.1.3), the string methods in Table 2 (`find`, `rfind`, `index`, `join`, `split`, `splitlines`, `lower`, `upper`, `title`, `strip`, `replace`), `endswith`, slicing (`s[:-4]`, steps), `.sort()` / `sorted()`, list comprehensions with `if`, the `while True` / `input()` / `break` loop and `if __name__ == "__main__"`, `urllib.request`, `nltk.Text`.
- Lab 1: `CountVectorizer` (`analyzer` incl. a callable, `binary`, `stop_words`, `ngram_range`, `min_df`, `max_df`, `max_features`, `vocabulary`), `get_feature_names()` (now `get_feature_names_out()`), `TfidfTransformer` (`use_idf`, `smooth_idf`, `sublinear_tf`), `fit` / `transform` / `fit_transform` (transform needs a list), cosine with `scipy.spatial.distance.cosine` or numpy `dot` / `linalg.norm`, `enumerate`, ranking with `(id, score)` tuples and `.sort(key=lambda ..., reverse=True)`, `os.listdir` and `os.sep`, `pickle` / `joblib` to save and load, `collections.defaultdict`, fallback by warning message (7.4.1), precision, recall, NDCG.
- Lab 2: `train_test_split` (`stratify`, `test_size`, `random_state`), `LogisticRegression`, `MultinomialNB`, `SVC`, `KNeighborsClassifier`, `MLPClassifier`, `RandomForestClassifier`, `StratifiedKFold`, `cross_val_score`, `make_pipeline`, `TfidfVectorizer` (used in the examples), `resample` (bootstrapping), `accuracy_score`, `f1_score`, `confusion_matrix`, `classifier.predict([text])`, `pickle` / `joblib`. Appendix tips: data augmentation, class imbalance, a classifier per decision (e.g. yes/no/maybe, intent routing), chatbot as a state machine.
- Lab 3: template NLG (`.format`, f-strings), `dict.get`, `any(...)`, `set()`, `continue`, conditional expressions (`x if c else y`), `str.capitalize`, rule/heuristic content determination, user preferences, document structuring, aggregation, lexical choice (rule-based dict, WordNet synonyms), referring expressions, realisation, `DummyClassifier`, `DecisionTreeClassifier`.
- Lab 4: `classification_report`, `DummyClassifier(strategy='most_frequent')` as a baseline, accuracy / precision / recall / F1 / confusion matrix for routing, Precision@K / Recall@K / MRR / NDCG for QA, threshold vs cost trade-offs, text normalisation for answer checking, Wilcoxon + Holm (`scipy.stats.wilcoxon`, `statsmodels`), CUQ usability questionnaire with reverse coding, box plots / heatmaps / stacked bars (`seaborn`, `matplotlib`, `pandas`). Note: `statsmodels`, `seaborn`, `matplotlib` and `pandas` are not in the coursework's allowed list for the chatbot itself; at most use them in separate evaluation scripts, and check the brief first.
- Not in the lab sheets but **approved by Hissan (17 Nov)** as sensible standard-library / basic library use, already in `chatbot.py`: `csv` module, `os.path.exists`, `os.path.dirname` / `__file__`, `os.makedirs`, `f.readline()`, `.toarray()`, numpy `.any()`, the `vocabulary_` attribute, `sort(key=len)`, `strip()` with arguments, type hints.
- Still not in the lab sheets (ask first): `random`, `datetime`, `sklearn.metrics.pairwise.cosine_similarity`, `numpy.argsort`, and anything else new.

## Marking reminders
- Each component gets the mark of its weakest criterion, so robustness beats cleverness.
- Code needs comments explaining the logic (a marking criterion).
- Keep a short log of AI use for the report's AI statement.

## Coursework checkpoint (formative, Lecture 13)
Demo a command-line chatbot to a TA in a lab (suggested 9 or 16 November). Show the code: QA must not be hard-coded.
Six ticks are needed:
1. Working demo (command line)
2. Similarity-based intent matching that routes to the right handler
3. Identity management (ask the user's name, store it, use it)
4. Question answering (using the QA dataset from Lab 3)
5. Small talk
6. Discoverability ("what can you do")

Test prompts they will use: "Hi" / "Hello" (greet and ask name), "What is my name", "How are you", "What can you do", "What are stocks and bonds" (answered from the QA dataset).

## QA dataset (`COMP3074-CW1-Dataset.csv`)
- Columns: `QuestionID, Question, Answer, Document`; 1,473 rows (Q1–Q1473), from Wikipedia-style answers.
- Many questions repeat with several answer rows (e.g. "what composer used sound mass" has 7 rows).
- Questions are messy: all-caps, typos, odd phrasing. Some text has encoding damage (e.g. `Ã©`, `PokÃ©mon`).
- The checkpoint test prompt "What are stocks and bonds" is Q916–Q917 (Document: Bond (finance)).
- Saved at `chatbot/data/COMP3074-CW1-Dataset.csv` (gitignored).

- Lab 1 Task 7 uses BERT and spaCy, which aren't allowed in the coursework, so leave it until last.

## Design principles the report is marked on (Lectures 11 and 13)
Prompt design and conversational markers, context tracking, personalisation, error handling (reprompts, escalating errors, don't blame the user), confirmation (explicit, implicit, three-tiered confidence), discoverability and "help", disambiguation, handling negation, dialogue management.

## Lecture topics (PDFs on Moodle)
- L3 NLP pipeline: tokenise, POS tag, lemmatise/stem, stop words, n-grams
- L4 Representation: bag of words, binary/log/TF-IDF weighting, cosine, Jaccard, embeddings, search as similarity
- L5 Evaluation: precision, recall, F1, cross-validation, MRR for QA, BLEU/ROUGE, Chatbot Usability Questionnaire, SUS, Godspeed
- L6 Text classification: linear, kNN, trees, perceptron, overfitting, regularisation
- L8 NLG: template-based vs dynamic generation, n-gram language models
- L11 Basic CUI design principles
- L12 Ethics-by-Design: VSD, Privacy by Design, Participatory Design, RRI
- L13 Advanced CUI design and checkpoint info

## Files
- `chatbot/chatbot.py`: the checkpoint/coursework chatbot (Hissan's code; AI-written parts from 10–17 Nov are listed in the AI use log)
- `chatbot/threshold_test.py`: QA threshold test written by Claude at Hissan's request (one-off; not for submission)
- `chatbot/debug_test.py`: the one file Claude may write, for one bug test at a time
- `chatbot/data/`: the QA dataset CSV goes here (gitignored)
- `docs/checkpoint-plan.md`: step-by-step checkpoint plan
- `docs/design-decisions.md`: log of every design decision, Hissan's reasoning, lecture links, test results, and the AI use log. Update it whenever a decision is made
- `docs/coursework-plan.md`: early ideas for the final coursework (wardrobe curation bot, due 9 December 2026). Not the final design; work on it only after the checkpoint and Labs 2–4
- `docs/lab1-prep-activities.md`: Lab 1 prep sheet (local only, gitignored)
- `labs/lab1/lab1_search_engine.py`: Lab 1 Part B search engine (B1–B5, B7 done; B6 pending)
- `labs/lab0/lab0.py`, `labs/lab0/0_section6.py`: Lab 0 chatbot (name memory in `name.txt`)
- `labs/lab1/data_lab1/`: Lab 1 review dataset, positive/negative `.txt` files (gitignored)
- GitHub: private repo https://github.com/HissanUD/comp3074-hai
- The assessment brief and lab handouts were shared in chat on 17 Nov but aren't saved in the folder. The brief's key points are in `docs/coursework-plan.md`; the labs' tools are in "Allowed tools" above.
