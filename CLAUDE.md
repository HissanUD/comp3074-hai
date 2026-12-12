# COMP3074 Human-AI Interaction (University of Nottingham)

Labs and coursework for this module. Lecturers: Dr Jeremie Clos, Prof. Joel Fischer, Dr Damian Eke.
Current goal: the final coursework (wardrobe curation bot), due **16 December 2026** (extended from 9 Dec). The checkpoint (16 Nov) is past. Design decisions so far are in `docs/design-decisions.md` (decisions 23 onwards are the wardrobe transaction). Approach: build the most important functionality first, add extras only if time allows.

## Where we are (updated 6 Dec 2026)
Building the outfit transaction as a state machine in `chatbot.py` (decision 34). Commit `befe002`.
- **Done:** catalogue + fixed outfits CSVs, `database.py` (tables, loaders, name + `get_clothing_preference`), `word_lists.py`, `preprocessing.py`, `outfit.py` (`find_details`, `next_missing`, `questions`), `Mode` enum, `state` dict, `normal_state` (with offer counter), `offer_state`, start-up offer, `continue_outfit`, mode dispatch in `main`, routing fix (outfit beats QA).
- **Also done (commit `19709a8`):** `save_clothing_preference` (user `name` column is now nullable; old databases created before this still have NOT NULL, so delete `user_data/database.db` once per laptop), `help_words`, `all_options(detail, details)`.
- **Also done (commit `6e1de09`, 26 Nov):** `question_for` (outfit.py), `run_intent` (chatbot.py), `collecting_state` + `Mode.COLLECTING` dispatch, tested.
- **Also done (commit `7277f4c`, 26 Nov):** the other outfit states (confirm details, style check, stuck, which detail is wrong, happy with outfit, choose swap) and step 5 (suggesting by score with random ties, fixed outfits in both versions with womenswear rows, swapping, saving). Details and test results are in decisions 32 and 34.
- **Fixed (26 Nov):** offer replies like "yes for a gym session" now start the task; help lists "Plan an outfit" first.
- **Also done (28 Nov, committed):** step 6: show saved outfits (5 at a time / all, filter by occasion or item), delete with confirmation; details in decision 32 "Step 6". Miss count now carries on after a different detail (matches decision 31). Claude's own smaller build choices from 25–28 Nov are logged in decision 34.
- **Also done (28 Nov, committed):** reliability tests (routing, scripted conversations, a stress test; crash and routing fixes), rain tip removed again, all code comments removed (to be rewritten by hand), small talk extended (thanks, who are you, mood with negation, bye, compliments; random replies) because it was the weakest feature, known limitations listed (decision 35), structure kept as it is.
- **Also done (commit `b4bb598`, 28 Nov):** checked against the brief's feature and design sections; added weather small talk and conversational markers ("First,", "Got it, …", "Last question:"); section labels (headings only) in the code; `docs/commenting-plan.md` (order to comment the functions in) and `docs/comments-guide.md` (style guide + key points per function).
- **Functionality is complete.** Performance evaluation done 1–2 Dec (decisions 36–37); pilot-test fixes done (decision 38).
- **Update 6 Dec: read `docs/handover.md` first.** It has the full current state, Hissan's standing rules (some were only in local memory on the other laptop), the commenting process, what's left (comments stages 8–10, zip + clean-copy test, usability study, report, video) and how to test on a scratch database copy. Comments: stages 1–10 of `docs/commenting-plan.md` are done (stages 8–10 on 9 Dec); top-of-file comments and the final run-through (11 Dec) done too, so the commenting plan is finished. Next: tester zip + CUQ study, report, video, submission zip.
- **Pace:** about 9–11 h of work left on 6 Dec evening (still true on 9 Dec; breakdown and a 9–16 Dec schedule in `docs/handover.md` section 10). Test everything on a scratch copy (never touch the real `user_data/database.db`).

## Rules for Claude (follow exactly)
- `debug_test.py` is the only test file; blank it when its bug is fixed. Never create other test files.
- Short direct answers are fine for "Is X possible / standard / in the course materials?".
- Once a function is correct, explain it line by line, linking each line to the theory it implements.
- No unsolicited style or review notes on unfinished code. Test code must never be copied into `chatbot.py`.
- Give short, direct answers; answer only what was asked; don't jump ahead. Give realistic time estimates.
- When explaining a design choice, cite the lecture it comes from.
- Code style (6 Dec): no one-line `x if c else y` outside list comprehensions; back-to-back early returns use `elif` / `else`, but early returns with work between the checks stay flat. Full rules in `docs/handover.md` section 1.
- Log every decision and every Claude edit (AI use log) in `docs/design-decisions.md`; no Claude/AI mentions in code or docs outside that log; never add a co-author trailer to commits; run targeted tests only, never the full suite unless asked.

## Allowed tools
Coursework rule: Python standard library, `numpy`, `scipy`, `scikit-learn`, `nltk` (not `nltk.chat`). No spaCy, BERT, transformers or pandas.
Hissan's own rule (17 Nov 2026): **do things the way the lab sheets (Labs 0–4) teach, and don't use functions that aren't in them.** If something isn't in the labs, say so and give the lab-based alternative before suggesting it; only use it if Hissan agrees.
- Lab 0: `word_tokenize`, `stopwords.words('english')`, `nltk.pos_tag(..., tagset='universal')` with a `posmap` dict, `WordNetLemmatizer`, Porter/Snowball stemmers, `open(..., 'r', encoding='utf-8')` with `with`, `f.read()`, `for line in f`, SQLite (`sqlite3`, 4.1.3), the string methods in Table 2 (`find`, `rfind`, `index`, `join`, `split`, `splitlines`, `lower`, `upper`, `title`, `strip`, `replace`), `endswith`, slicing (`s[:-4]`, steps), `.sort()` / `sorted()`, list comprehensions with `if`, the `while True` / `input()` / `break` loop and `if __name__ == "__main__"`, `urllib.request`, `nltk.Text`.
- Lab 1: `CountVectorizer` (`analyzer` incl. a callable, `binary`, `stop_words`, `ngram_range`, `min_df`, `max_df`, `max_features`, `vocabulary`), `get_feature_names()` (now `get_feature_names_out()`), `TfidfTransformer` (`use_idf`, `smooth_idf`, `sublinear_tf`), `fit` / `transform` / `fit_transform` (transform needs a list), cosine with `scipy.spatial.distance.cosine` or numpy `dot` / `linalg.norm`, `enumerate`, ranking with `(id, score)` tuples and `.sort(key=lambda ..., reverse=True)`, `os.listdir` and `os.sep`, `pickle` / `joblib` to save and load, `collections.defaultdict`, fallback by warning message (7.4.1), precision, recall, NDCG.
- Lab 2: `train_test_split` (`stratify`, `test_size`, `random_state`), `LogisticRegression`, `MultinomialNB`, `SVC`, `KNeighborsClassifier`, `MLPClassifier`, `RandomForestClassifier`, `StratifiedKFold`, `cross_val_score`, `make_pipeline`, `TfidfVectorizer` (used in the examples), `resample` (bootstrapping), `accuracy_score`, `f1_score`, `confusion_matrix`, `classifier.predict([text])`, `pickle` / `joblib`. Appendix tips: data augmentation, class imbalance, a classifier per decision (e.g. yes/no/maybe, intent routing), chatbot as a state machine.
- Lab 3: template NLG (`.format`, f-strings), `dict.get`, `any(...)`, `set()`, `continue`, conditional expressions (`x if c else y`), `str.capitalize`, rule/heuristic content determination, user preferences, document structuring, aggregation, lexical choice (rule-based dict, WordNet synonyms), referring expressions, realisation, `DummyClassifier`, `DecisionTreeClassifier`.
- Lab 4: `classification_report`, `DummyClassifier(strategy='most_frequent')` as a baseline, accuracy / precision / recall / F1 / confusion matrix for routing, Precision@K / Recall@K / MRR / NDCG for QA, threshold vs cost trade-offs, text normalisation for answer checking, Wilcoxon + Holm (`scipy.stats.wilcoxon`, `statsmodels`), CUQ usability questionnaire with reverse coding, box plots / heatmaps / stacked bars (`seaborn`, `matplotlib`, `pandas`). Note: `statsmodels`, `seaborn`, `matplotlib` and `pandas` are not in the coursework's allowed list for the chatbot itself; at most use them in separate evaluation scripts, and check the brief first.
- Not in the lab sheets but **approved by Hissan (17 Nov)** as sensible standard-library / basic library use, already in `chatbot.py`: `csv` module, `os.path.exists`, `os.path.dirname` / `__file__`, `os.makedirs`, `f.readline()`, `.toarray()`, numpy `.any()`, the `vocabulary_` attribute, `sort(key=len)`, `strip()` with arguments, type hints, and `enum` (approved 24 Nov, for the dialogue state names), `random` (approved 26 Nov, `random.choice` for outfit tie-breaks), `range` and the dict methods `.items()` / `.values()` / `.keys()` (approved 5 Dec; `.keys()` was already in Hissan's `preprocess`).
- **Not to be used** (replaced on 5 Dec with lab-based code): `bool()`, `max()`, `rstrip()`. All code must stay consistent with Hissan's own code style as well as the lab-only rule (5 Dec: the most important rules).
- Still not in the lab sheets (ask first): `datetime`, `sklearn.metrics.pairwise.cosine_similarity`, `numpy.argsort`, and anything else new.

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
- `docs/coursework-plan.md`: early ideas for the final coursework (wardrobe curation bot, due 16 December 2026). Not the final design; work on it only after the checkpoint and Labs 2–4
- `docs/report-guide.md`: offline guide for writing the report (structure, made-up examples, checked facts per section); Hissan writes the report text himself
- `docs/usability-test-1.md`: tester 1's two sessions and spoken feedback (11 Dec)
- `docs/lab1-prep-activities.md`: Lab 1 prep sheet (local only, gitignored)
- `labs/lab1/lab1_search_engine.py`: Lab 1 Part B search engine (B1–B5, B7 done; B6 pending)
- `labs/lab0/lab0.py`, `labs/lab0/0_section6.py`: Lab 0 chatbot (name memory in `name.txt`)
- `labs/lab1/data_lab1/`: Lab 1 review dataset, positive/negative `.txt` files (gitignored)
- GitHub: private repo https://github.com/HissanUD/comp3074-hai
- The assessment brief and lab handouts were shared in chat on 17 Nov but aren't saved in the folder. The brief's key points are in `docs/coursework-plan.md`; the labs' tools are in "Allowed tools" above.
