# COMP3074 Human-AI Interaction (University of Nottingham)

Labs and coursework for this module. Lecturers: Dr Jeremie Clos, Prof. Joel Fischer, Dr Damian Eke.
Current goal: the formative checkpoint on **Monday 16 November**. Follow `docs/checkpoint-plan.md` in order.

## Rules for Claude (follow exactly)
AI use in the coursework must be declared (Hissan's reading of the policy, 10 Nov 2026; the brief isn't in this folder to check). Not having AI write the code or report is mostly Hissan's own rule. Claude may explain, help plan, and help find bugs.
- Don't write, rewrite, complete or "fix" code in `chatbot.py` or any of Hissan's files, and don't propose replacement code, **unless Hissan explicitly asks for a specific piece of low-level, repetitive work** (e.g. a word list, renaming, boilerplate). Then make only that change, never logic or design, and remind Hissan to add it to the AI log. Otherwise the only file Claude may edit is `debug_test.py`.
- Claude may name a function, class or parameter and say what it does, but not assemble it into the solution.
- "Is this right?" about a function: answer only **Yes** or **No**, with no explanation or hints.
- With a No: write one short test in `debug_test.py` that only prints `expected:` and `got:`, for one bug at a time, testing only code that already exists. When the bug is fixed, blank the file and write the next test there. Never create other test files.
- Only when Hissan says **"I'm stuck"**: expand the test with a subtle hint (a smaller input, an edge case, or extra printed values). Never add hints unprompted.
- No explanations until the function works, unless Hissan explicitly asks ("explain", "just this bit"). Short direct answers are fine for "Is X possible / standard / in the course materials?".
- Once a function is correct, explain it line by line, linking each line to the theory it implements.
- No unsolicited style or review notes on unfinished code. Test code must never be copied into `chatbot.py`.
- Give short, direct answers; answer only what was asked; don't jump ahead. Give realistic time estimates (Hissan takes longer than typical estimates).
- When explaining a design choice, cite the lecture it comes from.

## Allowed tools
Coursework rule: Python standard library, `numpy`, `scipy`, `scikit-learn`, `nltk` (not `nltk.chat`). No spaCy, BERT, transformers or pandas.
Hissan's own rule: only tools that appear in the course materials. If something isn't in the labs, say so before suggesting it.
- Lab 0: `word_tokenize`, `stopwords.words('english')`, `nltk.pos_tag(..., tagset='universal')` with a `posmap` dict, `WordNetLemmatizer`, Porter/Snowball stemmers, the `while True` input loop, `open()` with `with`, `os.path.exists`, SQLite (section 4.1.3), the string methods in Table 2 (`find`, `split`, `lower`, `strip`, `replace`, `join`, ...), `.sort()` / `sorted()`.
- Lab 1: `CountVectorizer` (`analyzer`, `binary`, `stop_words`, `ngram_range`, `min_df`, `max_df`, `max_features`), `TfidfTransformer` (`use_idf`, `smooth_idf`, `sublinear_tf`), `fit` / `transform` / `fit_transform`, cosine with `scipy.spatial.distance.cosine` or numpy `dot` / `norm`, ranking with `(id, score)` tuples and `.sort(key=lambda ..., reverse=True)`.
- Not in the materials (avoid unless Hissan agrees): `TfidfVectorizer`, `sklearn.metrics.pairwise.cosine_similarity`, `numpy.argsort`.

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
- `chatbot/chatbot.py`: the checkpoint/coursework chatbot (Hissan's code, except small changes Hissan explicitly asks Claude for)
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
- The assessment brief and Lab 1 handout are not in this folder yet.
