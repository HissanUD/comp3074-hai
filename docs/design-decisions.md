# Design decisions log

Notes on what was decided for the chatbot and why, to use when writing the report. These are notes, not report text: write the report in your own words.

Each entry: the decision, the reason, and the lecture it links to.

---

## Question answering (QA)

### 1. Load the QA dataset from the CSV file, not from code
- **Decision:** read `data/COMP3074-CW1-Dataset.csv` with `csv.DictReader` at startup.
- **Why:** the checkpoint requires QA not to be hard-coded. `DictReader` lets the code use column names (`row['Question']`) instead of positions, so it's clearer and survives column changes. The `csv` module handles answers that contain commas or line breaks, which `split(',')` would not.
- **Links:** checkpoint requirements (Lecture 7 / Lecture 13).

### 2. Keep questions and answers in two parallel lists, not a dict
- **Decision:** `questions[i]` and `answers[i]` are a matching pair.
- **Why:** many questions appear several times with different answers (e.g. "what composer used sound mass" has 7 rows). A dict keyed by question would silently overwrite them. The vectorizer needs a flat list of questions anyway, and the list index works as the id (like the `(id, score)` tuples in Lab 1).

### 3. Open the file with `encoding='UTF-8'` and `newline=''`
- **Why:** on Windows with Python 3.12, the default encoding is cp1252, which crashed on the dataset (`UnicodeDecodeError`). Setting the encoding makes it behave the same on every machine, including the TA's. `newline=''` lets the `csv` module handle line breaks inside quoted fields.

### 4. Build the data path from the script's own folder (`__file__`)
- **Why:** with a plain relative path, the bot crashed when run from a different folder (`FileNotFoundError`). Building the path from `os.path.dirname(__file__)` makes it work wherever the terminal is.

### 5. Search the questions with TF-IDF and cosine similarity, reply with the matching answer
- **Decision:** fit `CountVectorizer` + `TfidfTransformer` (`sublinear_tf=True`) on the questions only. The user's input is transformed into the same space and compared with every question by cosine similarity. The answer at the best question's index is returned.
- **Why:** this is "search as similarity". Answers are never vectorised, because only the questions are compared with the user's input.
- **Links:** Lecture 4 (bag of words, TF-IDF weighting, cosine, search as similarity); Lab 1 Task 8.

### 6. Fit once on the stored text, only `transform` the user's input
- **Why:** Lab 1 B6 showed that fitting on the query builds a different vocabulary: a different number of columns, each standing for different terms. The vectors aren't in the same vector space, so they can't be compared.
- **Links:** Lab 1 B6; Lecture 4.

### 7. Guard against empty (all-zero) vectors on both sides
- **Decision:** if the query is empty after preprocessing, every score is 0. If a stored question is empty, its score is 0.
- **Why:** cosine divides by both vectors' lengths, so an empty vector gives 0 ÷ 0 = `nan`, and `nan` breaks sorting (it could be picked as the "best" match). The Lab 1 check only covered the query, which was enough for 5 handwritten documents. With 1,473 messy real questions, 7 come out empty after preprocessing (e.g. "where is j.cole from": `j.cole` fails `isalpha()`; "what is in a will": "will" is a stop word).
- **For the report:** robustness problems often only appear with real-world data.
- **Planned later (option 3):** change `preprocess` so dotted names and numbers survive, making those 7 questions reachable again. Currently "where is j cole from" can't find its real answer.

### 8. Three-tiered confidence: answer ≥ 0.75, confirm 0.5–0.75, reject < 0.5
- **Why:** a single threshold of 0.2 gave too many wrong answers (e.g. J Cole matched "Who was Daniel J Daly?"). A threshold test on 20 questions (12 that should be answered, 8 that aren't in the dataset) showed no clean gap between right and wrong matches. "pizza recipe" scored 0.71 against "what is baklava recipe", higher than a correct match at 0.62, because a rare word like "recipe" gets a high IDF weight.
- **Result:** with 0.75 / 0.5, all 10 matches above 0.75 were correct, and every wrong match was either confirmed first or rejected. **The bot never gives a wrong answer without asking first.**
- **Threshold table (from the test):**

  | Threshold | Right answers | Wrong answers | Missed | Correctly rejected |
  |---|---|---|---|---|
  | 0.2 | 11 | 6 | 0 | 3 |
  | 0.5 | 11 | 3 | 1 | 5 |
  | 0.6 | 11 | 2 | 1 | 6 |
  | 0.7 | 10 | 1 | 2 | 7 |

- **Links:** Lecture 11 (three-tiered confidence, confirmation); Lecture 5 (precision vs recall trade-off); Lab 1 B7 and Task 8 (threshold testing).
- **Note:** rerun the evaluation on the final bot.

### 9. In the middle tier, show the matched *question* and ask for a yes/no
- **Why:** explicit confirmation: the bot checks it understood before acting. The yes/no is read with a second `input()` straight away, so "yes" never goes through the search (where it would match something random). That's a simple form of context tracking: the bot knows the next input is an answer to its own question.
- **Yes words:** a list (`yes`, `y`, `yeah`, `ok`, ...) checked with `in`. Anything else counts as "no" and leads to a reprompt.
- **Known limitation:** only whole replies match, so "yeah that one" counts as no. Negation isn't handled.
- **Links:** Lecture 11 (explicit confirmation, reprompts / error handling); Lecture 13 (context tracking, handling negation).

### 10. `answer_question` returns the reply instead of printing it
- **Why:** it becomes a handler that intent matching can call. The main loop does all the printing.

---

## Intent matching

### 11. Five intents for the checkpoint, plus QA as the fallback
- **Decision:** `greeting`, `set_name`, `ask_name`, `small_talk`, `help`. Anything that doesn't match well goes to QA.
- **Why:** these cover all six ticks and the five test prompts. Extra intents (goodbye, thanks, change name) are planned for the final coursework, because each adds phrases to write and test.
- **Links:** checkpoint requirements; Lecture 13 (utterances).

### 12. Store intent phrases in `data/intents.csv`, as `Intent,Phrase` rows
- **Why a file:** easier to expand later without touching the code.
- **Why rows, not one column per intent:** columns leave empty cells when intents have different numbers of phrases, and adding an intent means editing every row. Rows have no empty cells, and a new phrase is one new line. The only cost is readability.
- **Why two lists (`intents`, `phrases`), not a dict:** the vectorizer needs one flat list of phrases, and the index of the best-matching phrase gives its intent. That's the same pattern as QA's questions/answers.

### 13. Separate preprocessing for intents: keep stop words
- **Decision:** `preprocess_intent` tokenises, lowercases and lemmatises, but doesn't remove stop words or non-alphabetic tokens. QA keeps the original `preprocess`.
- **Why:** with the QA preprocessing, "How are you", "What can you do" and "what do you do" came out **empty**, because they're made only of stop words. "What is my name" became just `['name']`, and "I'm not good" lost "not". For short commands, the function words carry the meaning. For QA, the content words ("stock", "bond") matter more.
- **Test results:**

  | Phrase | QA preprocess | Intent preprocess |
  |---|---|---|
  | How are you | `[]` | `['how', 'be', 'you']` |
  | What can you do | `[]` | `['what', 'can', 'you', 'do']` |
  | What is my name | `['name']` | `['what', 'be', 'my', 'name']` |
  | I'm not good | `['good']` | `['i', "'m", 'not', 'good']` |

- **Known risk:** "what is my name" and "my name is Hissan" still share 3 words (`be`, `my`, `name`) and differ only by `what` vs `hissan`. If they get confused, the next step is n-grams (`ngram_range`), which bring back some word order and would also make `not good` a feature.
- **Links:** Lecture 3 (NLP pipeline, stop words, n-grams); Lab 1 section 8 (stop words in QA); Lecture 13 (handling negation).

### 14. Intent matching uses plain counts for the checkpoint; TF-IDF to be tested after
- **Decision (10 Nov):** use `CountVectorizer` only (no `TfidfTransformer`) for the checkpoint. Compare with TF-IDF after the checkpoint.
- **Hissan's view:** TF-IDF may not be needed, because the phrases are short.
- **Considerations:** in short phrases almost every word appears once, so TF adds little. IDF still down-weights words shared by many phrases ("what", "you", "be", "my") and up-weights distinctive ones ("name", "help", "hi"), which matters because stop words are kept. Without TF-IDF, `binary=True` fits short phrases.
- **Plan (after the checkpoint):** run the test prompts with and without `TfidfTransformer` and keep whichever routes better. Record the results here.
- **Links:** Lecture 4 (binary / TF-IDF weighting).

### 15. Separate search functions for intents (not shared with QA) for now
- **Decision (10 Nov):** write intent versions of `process_search` / `search_docs` / `rank_search` instead of making the QA ones handle both.
- **Options considered:** (a) separate copies; (b) parameters for the vectorizer and matrix; (c) one set of functions with an `if/else` branch on a `mode` parameter.
- **Why separate for now:** quickest and simplest to get the checkpoint working. QA has a TF-IDF step and intents don't, so sharing would need branching anyway. Can be refactored later to remove the duplication.

### 16. No confirmation step for intent matching (two tiers: intent or QA)
- **Decision (10 Nov):** `match_intent` returns only the intent name. At or above the intent threshold it routes to that intent; below it, it returns `'question'` and the input goes to QA.
- **Why:** asking "Did you mean 'greeting'?" sounds unnatural and unprofessional. A wrongly routed greeting or small-talk line costs little, and anything that falls through to QA still gets QA's own confirmation. Confirmation is worth it when a mistake is costly (Lecture 11).
- **Intent threshold:** its own variable, separate from the QA thresholds, because intent scores behave differently (short phrases, stop words kept, no TF-IDF). Starting value **0.5** (10 Nov), to be tuned by testing: it must sit above the highest score any QA question gets for an intent, and below real intent inputs.
- **Later:** maybe confirm before *changing* a saved name, in natural wording ("Should I call you Sam from now on?").
- **Separation of jobs:** `match_intent` only decides where the input goes. The handlers produce the replies.
- **Links:** Lecture 11 (confirmation, when to use it); dialogue management.

### 17. Routing between intents and QA: compare scores, plus an unknown-word check
- **Problem found in testing (Step 4d, 10 Nov):** with the intent threshold alone, all 17 intent inputs routed correctly, but **0 of 8 QA questions** did, including the checkpoint prompt "What are stocks and bonds" (→ `ask_name`, 0.71). No threshold could fix it: QA questions scored up to 0.87, real intent inputs as low as 0.71.
- **Cause:** the intent vectorizer only knows the words in the intent phrases. Words it hasn't seen ("stocks", "bonds", "flour") are silently dropped by `transform`, so "what are stocks and bonds" is reduced to `what be`, which looks like "what is my name". The words that make it a factual question are exactly the ones the intent matcher can't see.
- **Fix 1, compare scores (Hissan's idea):** run both the intent search and the QA search, and go to QA when its score is higher. Result: 20 of 25 correct, and all checkpoint prompts pass.
  - Still wrong: questions not in the dataset ("what is my favourite colour" → `ask_name`), where QA has no good match either, and "how is it going" (QA scores 1.00 because QA preprocessing reduces it to just `go`).
  - Caveat: the two scores use different preprocessing and weighting (QA: TF-IDF and no stop words; intents: counts and stop words kept), so "higher wins" compares different scales.
- **Fix 2, unknown-word check:** count the input's words that aren't in the intent vocabulary (`intent_vectorizer.vocabulary_`). If there are **2 or more**, treat it as a question, **unless the best intent is `set_name`** (names are expected to be unknown words).
  - Why a count and not a percentage: "I'm called Hissan" had a higher share of unknown words (0.50) than "what can you tell me about bonds" (0.29), so no percentage separated them. By count, every QA test question had 2+ unknown words, and intent inputs had 0–1.
  - Added "i'm called" to `intents.csv` so `'m` is a known word ("I'm called Hissan" then has only 1 unknown word).
- **Result with both fixes in `route` (10 Nov):** **27 of 28** test inputs routed correctly (was 16/25 with the threshold alone, 20/25 with the score comparison alone), including all checkpoint prompts, "my name is Hissan Uddin" (set_name) and "what is my favourite colour" (question).
  - The one still wrong: "how is it going" → question, because QA preprocessing reduces it to just `go`, which matches a dataset question at 1.00. Known limitation; a fix could be to ignore QA scores when the QA-preprocessed input has only one word left.
- **Bugs found while building `route`, worth knowing:** comparing whole `(index, score)` tuples compares the *index* first, not the score; and `is not` checks object identity, not text, so `intent is not 'set_name'` was always True (use `!=`).
- **Links:** Lecture 4 (bag of words: the vocabulary is fixed when fitting; Lab 1 B6); dialogue management / routing to handlers (checkpoint tick 2).

---

## Identity and data

### 18. Store the user's name in `chatbot/user_data/`, kept out of git
- **Why:** it's personal data, so it isn't pushed to GitHub. One file for the current user is enough for the checkpoint. Several users or more data per user would need one file per user or SQLite (Lab 0 section 4.1.3).
- **Links:** Lecture 12 (Privacy by Design).

---

## AI use log (for the report's AI statement)

| Date | What the AI did |
|---|---|
| 9–10 Nov | Explained concepts, helped plan, and wrote bug tests in `debug_test.py` (expected/got only) |
| 10 Nov | Wrote `chatbot/threshold_test.py` (QA threshold evaluation script, not submitted) |
| 10 Nov | Added the `yes_words` list and the `in yes_words` check in the QA confirmation step |
| 10 Nov | Applied my `answer = ...` / `return answer` pattern to the remaining branches of `answer_question` |
| 10 Nov | Restored the accidentally deleted `posmap` dict and `lemmer` line |
| 10 Nov | Wrote the example phrases in `data/intents.csv` |
| 10 Nov | Wrote this design-decisions log from my decisions and reasons |
| 10 Nov | Wrote the Step 4d intent routing test in `debug_test.py`, and measured the score-comparison and unknown-word options |
| 10 Nov | Added the phrase "i'm called" to `intents.csv` |
| 10 Nov | Wrote the `count_unknown_words` function in `chatbot.py` (at my request) |
| 10 Nov | Wrote the bug tests for `route` and the 28-input routing test in `debug_test.py` |
