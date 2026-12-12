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
- **Changed (28 Nov, decided by me):** the lower threshold check was `>` and the upper `>=`, with no recorded reason. Both are now `>=` for consistency, so a score of exactly 0.5 is confirmed ("Is this what you mean?") instead of rejected. In practice this almost never matters, because cosine scores are rarely exactly 0.5.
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

### 18. Small talk: one friendly fixed reply
- **Decision (17 Nov):** "I'm doing well, thanks for asking[, Hissan]! Ask me a question whenever you're ready."
- **Why:** fixed replies are fine for small talk (only QA must come from the dataset). It uses conversational markers (an acknowledgement, "thanks for asking"; Lecture 11), uses the name when known (personalisation), and points back to the bot's main ability (discoverability).
- **Deliberately not asked back** ("How about you?"): the user would answer things like "I'm not good", which needs negation handling (Lecture 13). Possible later improvement; varying replies with `random.choice` is another (standard library, not in the labs).
- **Changed (28 Nov): small talk extended, because it was lacking.** A review against the brief's expected features (intent matching, identity, transaction, QA, small talk) found small talk was the weakest: one intent ("how are you") with one fixed reply. Each deliverable gets the mark of its weakest criterion, so it was extended as an extra, beyond the checkpoint version above.
  - **Decided by me (28 Nov), from suggestions approved one by one:**
    - **Topics:** how are you (kept), thanks, who are you, the user's mood, goodbye, compliments.
    - **One intent per topic** in `intents.csv` (`small_talk_thanks`, `small_talk_identity`, `small_talk_mood`, `small_talk_bye`, `small_talk_compliment`; `small_talk` stays "how are you"), routed by the existing similarity matching. Gives the routing evaluation more classes (Lab 4 confusion matrix).
    - **2–3 replies per topic, picked with `random.choice`** (extends the 26 Nov approval of `random`), using the name when known (personalisation), so the bot doesn't repeat itself.
    - **Mood with negation:** positive and negative mood word lists; "not", "n't" or "no" before the mood word flips it ("I'm not feeling great" → "Sorry to hear that"; "not bad" → "Glad to hear it"). No mood word → a neutral reply. "How are you" now asks back ("How about you?"), which the mood replies handle, the improvement noted above. Handling negation (Lecture 13) is back in the bot after the rain tip was removed.
    - **"bye" doesn't end the chat:** a farewell that says how to leave ("Type "exit" whenever you want to close the chat"), so nothing ends by accident, and `exit` stays the one universal command.
    - **No offer in the small talk replies:** small talk counts towards the existing "offer every 3 inputs" counter (decision 26), so the bot steers back to outfits without being pushy.
  - **Decided while building (28 Nov, to check):**
    - **The negation can be up to two words before the mood word,** not only right before: "im not feeling great", "I don't feel well" and "I'm not too bad" put a word in between. "never" isn't a negation, because "never better" means very good.
    - **Mood words are checked as typed** (`word_tokenize` on the lowercased input), not lemmatised: the lemmatiser turns "exhausted" and "bored" into "exhaust" and "bore".
    - **No renaming without a name word:** with a mood word and no "name" / "call" / "go by", `set_name` scores 0 (same idea as the delete check). Found in testing: "I am tired" and "I am happy" were closest to "i am called", so the bot would have renamed the user "Tired" (true before this change too).
    - **A mood statement about yourself is always mood:** a mood word in input starting with "I am", "I'm", "im", "I feel", "feeling", "I was", "I've been"… goes to `small_talk_mood`, unless it mentions an outfit, wearing, or an outfit detail ("I'm good, I need an outfit for work" still plans an outfit). Mood inputs are also exempt from the "2+ unknown words → QA" rule.
    - **An exact intent phrase beats QA:** decision 17 gives ties to QA, but "how is it going" (a phrase, score 1.0) tied with "what is go daddy.com?" (QA drops the stop words, leaving only "go"). Now an intent score of 1.0 always wins.
    - **`preprocess_intent` lowercases before tagging (affects all routing):** the tagger ran on the original text, so "I am tired" gave "tired" but the phrase "i am tired" gave "tire", and they didn't match. The phrases are all lowercase, so the input is now lowercased first and both go through the same steps.
    - **Extra phrases** for misses found in testing: "im good", "i am good", "i am tired", "i am not feeling great", "im so stressed" (mood); "ty", "thx" (thanks); "are you a real person", "are you real", "whats your name" (identity); "you are great", "you are so helpful", "you are amazing", "great job", "nice one" (compliment); "how is it going", "whats up" (how are you); and **"whats my name"** (ask_name), which was going to `set_name`, an older bug on a checkpoint prompt.
    - **The new code has no comments,** like the rest of the code since 28 Nov, so they can be written by hand.
  - **Weather small talk added (28 Nov, decided by me):** the brief names "how's the weather" as a small talk example, and a check found it went to QA ("Weather is driven by air pressure…") or to the "how are you" reply. New `small_talk_weather` intent (8 phrases: "how's the weather", "what's the weather like", "is it going to rain", "what's the forecast"…) with 2 random replies: the bot can't check the weather, so it says so and steers to the task ("…tell me what it's like and I'll plan an outfit for it, e.g. "an outfit for a cold day"") (discoverability). **Known limits:** "what is the weather like in london" still goes to QA (an unknown place name); a weather question in reply to the outfit offer ("is it cold outside") starts the task with that weather, because any detail at the offer does (decision 34).
  - **Known limits:** idioms read literally ("I've been better" is read as positive); bag of words can't tell "you are great" from "are you great"; "pretty good thanks" goes to thanks, not mood (the reply still fits).
  - **Tested (28 Nov)** on a scratch copy: small talk routing 71 of 71 (every topic, the existing intents, set_name still working for "my name is Joy", outfit requests that start with a mood); mood detection on 7 phrasings incl. negation; earlier routing sets still 30/30 and 35/35; scripted conversations 29/29 (one check updated because replies now vary); stress test 1,000 sessions / 22,834 inputs, 0 crashes.

### 19. Help lists every ability with an example to copy
- **Decision (17 Nov):** "help" / "what can you do" lists: answer questions ("What are stocks and bonds?"), remember your name ("call me Sam"), tell you your name ("What is my name?"), chat ("How are you?"), plus "help" and "exit". Uses the name when known.
- **Why:** discoverability: users can't see what a conversational interface can do, so the bot has to tell them. Concrete examples show *how* to phrase each request, and the examples are phrasings the bot is known to route correctly. "help" works at any time, as a universal command (Lecture 11).
- **Links:** Lecture 11 (discoverability, "help" as a universal); checkpoint tick 6.

### 20. Main loop: the bot speaks first, then route → handler
- **Decision (17 Nov):** `main` opens with the greeting handler (asks a new user's name, welcomes a returning user). Each input is routed by `route` and passed to the matching handler; every handler takes `user_input` and returns the reply, and `main` prints it. QA is wrapped in `question_handler(user_input)` so all branches look the same.
- **Why:** the bot taking the first turn sets expectations and gets the name early (identity tick; Lecture 13 personalisation). One loop with one routing step is the dialogue manager (checkpoint tick 1 and 2).
- **Error handling:** empty input gets "Sorry, I didn't catch that. Type "help" to see what I can do." instead of a search. QA's low-confidence reply now says what the bot can do instead of only "I did not understand" (Lecture 11: don't blame the user, say what you do understand, reprompt).
- **Full scripted test (17 Nov):** new user → name asked → "Hissan" saved → Hi / What is my name / How are you / What can you do / What are stocks and bonds all handled correctly; empty input and "!!!" don't crash; "call me Sam" changes the name; exit works.

### 21. One shared `ask_for_name` for every place the bot asks for a name
- **Problem found in stress testing (17 Nov):** when the user asked "What is my name" before giving one, the bot asked "What should I call you?", but a bare reply like "Hissan" went through `route` and was sent to `'question'` → "Sorry, I don't know the answer to that." The greeting didn't have this problem because it read the reply in place.
- **Fix:** the ask-and-read logic moved out of `greeting_handler` into `ask_for_name(question)`, used by both `greeting_handler` and `ask_name_handler`. Whenever the bot asks for a name, it reads the answer straight away (context tracking, Lecture 13). One copy of the logic means both places behave the same.
- **After the fix:** "What is my name" → "What should I call you?" → "Hissan" → "Nice to meet you, Hissan!" → "What is my name" → "Your name is Hissan."

### 22. Tools beyond the lab sheets: standard library only
- **Decision (17 Nov):** the bot follows the techniques in Labs 0–4. A few things it uses aren't shown in the lab sheets: the `csv` module, `os.path.exists` / `os.path.dirname(__file__)` / `os.makedirs`, `f.readline()`, `.toarray()`, numpy `.any()`, the vectorizer's `vocabulary_`, `sort(key=len)` and `strip()` with characters. These are kept because they're standard library (or basic numpy / scikit-learn), which the coursework allows.
- **Why each matters:** `csv` correctly reads answers that contain commas inside quotes, which the labs' `split(',')` would break. The `os` functions make the bot run from any folder and on a fresh copy without crashing. The rest are small conveniences that do the same as lab methods.

---

## Wardrobe transaction (final coursework)

### 23. Scope: the outfit task first, the wardrobe-gaps task only if there's time
- **Decision (17 Nov):** build Task 1 (an outfit for an occasion: gather details → suggest → confirm or swap → save) properly first. Task 2 (what to add to my wardrobe) only if there's time by about 28 November.
- **Why:** about 25 hours of coding are left, and each deliverable gets the mark of its weakest criterion, so one robust, well-tested transaction is better than two weaker ones.

### 24. The outfit task collects three details: occasion, weather, style
- **Decision (17 Nov):** occasion, weather and style are required. Colour may be an optional preference. Budget is dropped.
- **Why:** three details are enough for a real multi-turn transaction (slot filling, context tracking, reprompts) without doubling the dialogue and test work. Each extra detail means another prompt, another reprompt and more test cases.

### 25. The catalogue and saved outfits are stored in SQLite
- **Decision (17 Nov):** use `sqlite3` (Lab 0 section 4.1.3) for the clothing catalogue and saved outfits, instead of CSV files.
- **Why (from the coursework plan):** structured fields (category, colour, occasion, weather, style) can be filtered with SQL, e.g. "only shoes for a formal occasion", and saved outfits persist between sessions. SQLite is standard library and taught in the labs.

### 26. The bot offers outfit help at start-up, then again every 3 other inputs
- **Decision (17 Nov, changed 19 Nov):** the bot's main purpose is helping with outfits, so when it starts up it offers to make one ("do you need help planning an outfit?"). If the user says no, they can do anything else, and the bot offers again after every **3** other inputs (first version: 5), so it stays "still here" without nagging.
- **Why:** offering the main task up front is discoverability (Lecture 11: tell users what they can do next). Backing off after a "no" respects the user. Counting turns, not time, because a command-line bot has no sense of time between messages.
- **Start-up offer wording (24 Nov):** the offer is printed on its own line right after the greeting, using the same text as the later offers ("Would you like to plan an outfit?"), stored once. "How can I help you today?" is dropped from the returning-user greeting, so the bot never asks two questions in a row (Lecture 11, prompt design: one question at a time) and leads with its main task.
- **The user can also start it any time (19 Nov):** a new `outfit` intent in `intents.csv` ("I need an outfit", "what should I wear"…), so the offer isn't the only way in.
- **`outfit` is exempt from the unknown-word rule (19 Nov),** like `set_name`. In testing, "I need an outfit for a wedding" was sent to QA because "for", "a" and "wedding" aren't in any intent phrase. Occasion and weather words are expected to be new to the intent matcher, just like names, and those are exactly the details the user should be able to give in the first message.
  - **Result (19 Nov):** with the exemption and 4 extra "choose" phrases, a 16-input routing test is all correct: 6 outfit requests (including "I need an outfit for a wedding" and "help me choose something for a cold day"), every existing intent, and 3 QA questions. One bug found on the way: the condition first used `or` instead of `and`, which sent every input to QA.
- **The outfit intent beats QA (24 Nov):** if the best intent is `outfit` and above the intent threshold, `route` returns `'outfit'` without comparing with QA. Before this, "yes, an outfit for a cold wedding" went to QA (outfit 0.67 vs QA 0.70, matching "when did the cold war start").
  - **Why not "any outfit detail wins":** detail words also appear in real questions ("when did the cold war start", "is it cold in iceland" both contain "cold"), so that would misroute them. In testing, every outfit request had `outfit` as its best intent (0.67–1.00), and no real question did, so this rule fixes the failing case without affecting QA.
- **Needs:** state that remembers the offer was declined and counts intents since then (context tracking).
- **Replies to the offer (17 Nov):** a `no_words` list (like `yes_words`) for declining. Anything else that isn't a yes or a no is treated as an unrelated request and routed to its intent as normal.
- **Wording (19 Nov):** the same wording every time for now. Later, if there's time: a few wordings rotated in order (Lecture 11: avoid repeating the same prompt).
- **After an outfit is made (19 Nov):** the bot stops offering for the rest of the session. The user can still ask for another outfit at any time through the `outfit` intent.

### 27. Weather levels (in progress)
- **Decision (17 Nov):** weather is described by **five** temperature levels, each with a typical outer layer:
  - **scorching:** the hottest level (added 17 Nov). Same items as warm, but with a **higher weight on shorts, skirts and similar light items**, so they're preferred over jeans and trousers (not forced)
  - **warm / sunny:** short-sleeved T-shirt, any type of bottoms
  - **mild:** a hoodie or a sweater (treated as the same warmth)
  - **cold:** a puffer jacket or a coat
  - **very cold:** layers, a hoodie or sweater **under** a coat or puffer
- **Items can suit more than one level:** e.g. a puffer jacket works for cold **and** very cold, so each catalogue item will be tagged with every weather level it suits (not just one).
- **Layering:** "very cold" outfits have two upper layers (a mid layer under an outer layer), so an outfit is not always just top + bottom + shoes. The outfit structure needs room for an optional mid layer and outer layer.
- **Outfit contents (17 Nov):** top + bottom + shoes, plus an outer layer when cold, plus a mid layer under it when very cold. If the user wants a **dress**, it replaces both top and bottom. **Tights** are added under a dress only if the user wants them.
- **When dresses are suggested (17 Nov):** only for "special" occasions like parties and date night (for womenswear or mix users), not for everyday outfits. Done through the new **smart casual** dress code (decision 28): dresses are tagged smart casual, so they come up exactly for those occasions.
- **Changed (17 Nov):** first version had mild = sweater, cold = hoodie, freezing = puffer. Changed because hoodies and sweaters are about equally warm.
- **Rain (17 Nov):** rain doesn't change the outfit or anything else. If it's rainy, the bot just adds a tip to take an umbrella or raincoat as a precaution. (So the raincoat item type works as a suggestion in that tip, not as part of the outfit.)
- **Rain dropped (28 Nov):** the rain tip is **not implemented**. It adds a word list, a negation check and two extra texts for a tip that doesn't change the outfit, so it's too much complexity for too little functionality. The raincoat stays in the catalogue as an ordinary outer layer. The plan below is kept as possible future work (and as a negation-handling example for the report).
- **Planned rain tip, not built (28 Nov):** rain is a fifth entry in `find_details` (a rain word list: rain, raining, rainy, drizzle, showers, wet, pouring, downpour…), so it's picked up in any message during the task, like the other details; `next_missing` ignores it, so it's never asked for. When rain was mentioned, the confirmation says so ("…in cold, rainy weather") as implicit confirmation, and after the outfit the bot adds "It might rain, so take an umbrella or a raincoat just in case."
  - **Negation:** if "not", "no" or "n't" comes right before the rain word ("it's not raining", "it isn't raining"), rain isn't recorded, so there's no tip (handling negation, Lecture 13).
  - **Built (28 Nov):** `rain_words` in `word_lists.py`, `('rain', rain_words)` in `detail_lists`, the negation check in `find_details` (rain only), "rainy" in `confirmation_for`, and the tip in `suggest_outfit`.
  - **Decided while building (28 Nov, to check):**
    - **The rain words:** rain, rainy, rainfall, rainstorm, drizzle, drizzly, shower, wet, pour, downpour (lemmatised forms), **plus the -ing forms** raining, drizzling, pouring: after "its" without an apostrophe the tagger reads the -ing word as a noun and doesn't lemmatise it ("its raining" → "it raining"), the same issue as "wedding" / "wed". Found in testing: "its raining" first went to small talk.
    - **Fixed outfits** have no weather in the confirmation, so rain is said as "an outfit for a wedding in rainy weather (menswear)", and they get the tip too (it's a precaution, whatever the outfit).
    - **The tip is shown with the outfit's notes**, before "Happy with this?"; after a swap the updated outfit is shown without it, so it isn't repeated.
    - **Known limits:** only a negation right before the rain word counts, so "it's not going to rain" is still read as rain (as decision 27 defines it); once rain is recorded, "actually it's not raining" can't remove it (a negated rain word is just skipped); "it's raining" as a reply to the outfit offer starts the task, because any detail found at the offer does; "shower" could match an unrelated "shower".
  - **Tested (28 Nov)** on a scratch copy: `find_details` on 14 phrasings (rainy, raining, its raining/pouring/drizzling, showers, drizzly; negated: not raining, isn't, no rain, won't, its not raining); whole conversations: "an outfit for the gym, it's cold and rainy" → "in cold, rainy weather" + the tip; "…cold but not raining" → no rain, no tip; "its raining" mid-task isn't a miss (and the miss count carries on); a rainy wedding → "in rainy weather" + the tip.
  - **Removed (28 Nov, decided by me):** the rain tip was taken out again (the code reverted to commit `42931b0`); the entries above are kept as a record of what was built and tested. **Why:** too much extra work and complexity for little extra functionality: rain never changes the outfit, only adds a tip, but it added a fifth detail to every state, a negation rule, extra wording in the confirmation, and edge cases that still weren't handled (negation only right before the rain word, rain couldn't be undone, false matches like "shower"). For the report: a scope decision, cutting a low-value feature to keep the core task robust (each component gets the mark of its weakest criterion). Since rain was the bot's only negation handling, the report should say that negation is handled only at the outfit offer ("no, maybe later" / "no, maybe a wedding later" → decline). *(Updated 28 Nov: negation is handled in small talk too now, for the user's mood: "I'm not feeling great" → "Sorry to hear that"; see decision 18.)*
- **The bot only reacts to rain if the user mentions it** (e.g. "it's cold and rainy"). It never asks, so there's no extra question.
- **Everyday weather words → level (17 Nov):**

  | Word | Level | Word | Level |
  |---|---|---|---|
  | hot | warm | chilly | cold |
  | boiling | scorching | cool | cold |
  | sunny | warm | nippy | cold |
  | nice | mild | cold | cold |
  | fresh | mild | freezing | very cold |
  | | | snowing | very cold |
  | | | icy | very cold |

  Plus the level names themselves (scorching, warm, mild, cold, very cold). More synonyms can be added later.

### 28. Occasions map to dress codes (in progress)
- **Decision (17 Nov):** the user names an **occasion** (the event); each occasion maps to a **dress code**, and the catalogue items are tagged by dress code.
- **Dress codes so far:** casual, sporty casual, sporty (e.g. gym), business casual, business formal.
- **Why:** users say the event ("I have an interview"), not the dress code, so the bot translates it. Tagging items by dress code keeps the catalogue small: several occasions can share one dress code.
- **Occasions (17 Nov), 19 kept:** everyday/errands, work/office, job interview, business meeting/presentation, gym/workout, running/jogging, hiking/outdoor walk, date night, night out/club, house party, dinner at a restaurant, wedding (guest), funeral, graduation/ceremony, university/lectures, travel/airport, family gathering, festival/concert, brunch with friends. (Religious service removed.)
- **Special occasions:** weddings, funerals and graduations get **predetermined outfits** instead of going through the dress-code mapping, because none of the five dress codes fits them well.
  - **One fixed outfit each, no changes (17 Nov):** the weather doesn't change it, and the user can't swap items. Simplest option. Known limitation: a fixed outfit can't adapt to cold weather (no added coat), so the report should mention it.
- **Occasion → dress code (17 Nov).** C = casual, SC = sporty casual, S = sporty, SM = smart casual, BC = business casual, BF = business formal:

  | Occasion | Dress code | Occasion | Dress code |
  |---|---|---|---|
  | Everyday / errands | C or SC | Night out / club | SM |
  | Work / office | BC or BF, depending on what the user says | House party | SM |
  | Job interview | BF | Restaurant dinner | SM |
  | Business meeting | BF | University / lectures | C, SC or BC |
  | Gym / workout | S | Travel / airport | C |
  | Running / jogging | S | Family gathering | C or BC |
  | Hiking / outdoor walk | S | Festival / concert | C |
  | Date night | SM | Brunch with friends | SM |

- **Occasions with two possible codes** need the bot to ask a follow-up question (e.g. "Is your workplace business casual or more formal?"). That's **disambiguation**, a design principle in Lecture 13.
- **New dress code: smart casual (SM) (17 Nov):** "going-out" clothes: casual, but fancier (e.g. dark jeans, shirts, dresses, nicer shoes). Used for parties and date night. A separate tag was chosen over "casual with extra weight on fancy items", because a tag is simpler to build and explain, and "fancy" would need defining per item anyway. Items can carry several codes (e.g. jeans = casual and smart casual). Occasions moved to it: night out, house party, date night, restaurant dinner, brunch with friends.
- Changed (17 Nov): gym, running and hiking moved from sporty casual (SC) to sporty (S), and lectures can also be SC.
- **"Style" = the dress-code choice (17 Nov):** the third detail from decision 24 is no longer a separate personal-taste question. The bot only asks about style when the occasion has **more than one possible dress code** (e.g. work: business casual or formal). For occasions with one code, it isn't asked at all.
- **Unusual choices:** if the user asks for a style that doesn't suit the occasion (e.g. sporty for a job interview), the bot advises one of the usual options instead. If the user insists, the bot goes with their choice. The user stays in control, and the advice is a gentle explicit confirmation ("Are you sure? Interviews are usually business formal").
  - **How it works (17 Nov):** the bot asks once, e.g. "Are you sure you want to go for that style on this occasion? Wouldn't one of these be more appropriate: …?". Then it does what the user says: if they pick one of the suggested options, use that; if they double down on their own choice, use theirs. The bot asks only once and never argues twice.

### 29. Ask for a clothing preference, not gender
- **Decision (17 Nov):** the bot asks which kind of clothes to suggest (menswear, womenswear, or a mix) instead of asking the user's gender.
- **Why:** clothing differs (dresses, suits, cuts), so the bot needs to filter, but it only needs to know about **clothes**, not identity. Asking gender is sensitive, can exclude non-binary people, and collects more personal data than needed (Privacy by Design, Lecture 12). Never guess it from the name.
- **Implications:** the catalogue needs a menswear/womenswear/unisex tag (roughly doubling the items to tag). The preference should be skippable ("no preference" = a mix), remembered like the name, and changeable later.
- **Item types (17 Nov), 28:** hoodie, sweater, t-shirt, graphic t-shirt, shirt, polo, blouse, jeans, trousers, chinos, joggers, shorts, skirt, dress, suit jacket, blazer, coat, puffer jacket, raincoat, trainers, smart shoes, boots, heels, sports shirt, leggings, plus **ballet flats, crop top, tights** (added).
- **Tagging:** most items are **unisex**. Only items typically sold as womenswear are tagged as womenswear: **skirt, blouse, dress, heels, leggings, ballet flats, crop top, tights** (17 Nov), because women already wear the items men wear. So: menswear preference = unisex items only; womenswear = unisex + womenswear items; a mix = everything.
- **"A mix" (17 Nov):** means no filter, so items come from the whole catalogue. The bot doesn't ask which items the user likes. Instead, the profile is learned from what the user does (see decision 30). Asking for liked items was considered, but it needs free-text list parsing and negation handling (about 3–5 extra hours).

### 30. The user profile is learned from behaviour, by item type
- **Decision (17 Nov):** the bot builds the profile from what the user does (implicit feedback), not by asking:
  - swapping an item away → a **dislike** for that item's type
  - keeping and saving an outfit → **likes** for the types in it
- **Remembered at the level of item type** (e.g. hoodie, shirt, graphic shirt, jeans, trousers), not colours or specific designs. Learns faster from fewer swaps, and keeps the catalogue tags simple.
- **Used for:** when several items fit the occasion, weather and clothing preference, prefer liked types and avoid disliked ones.
- **Cold start:** a brand-new user has no likes or dislikes, so suggestions use only occasion, weather and clothing preference. Worth discussing in the report.
- **Colours, later:** if the user names colours ("something in black"), those are added to the profile too, but with a **lower weight than item types**. Type preferences matter more than colour when ranking items.
- **Links:** Lab 3 section 3.1 ("User preferences": adapting content to user profiles and feedback, e.g. thumbs up/down); personalisation (Lecture 13).

### 31. Outfit dialogue: question order
- **Decision (19 Nov, changed 25 Nov):** clothing preference (only if not already saved) → occasion → dress-code follow-up (only if the occasion has more than one option) → weather. Each question is skipped if its answer is already known. (First version asked the clothing preference last; it moved first on 25 Nov because the fixed outfits now depend on it, see decision 34.)
- **Why:** the clothing preference comes first because every outfit, including the fixed ones, depends on it; it's usually skipped anyway, because it's remembered from earlier sessions. The occasion comes next because it decides the dress code and whether a follow-up is needed at all.
- **Several details at once (19 Nov):** every message is checked for **all** the details, not only the one being asked about. E.g. "an outfit for a cold wedding" fills both occasion and weather, and the bot only asks for what's still missing. This is slot filling with context tracking (Lecture 13's pizza example).
  - Edge cases (two occasions in one message, clashing weather words): take the first match, or ask. To be settled when building.
- **Unrecognised answers: escalating reprompts (19 Nov).** Each failed attempt at the same question gives more help: 1st miss, repeat the question with a few examples; 2nd miss, list all the options the bot understands; 3rd miss, offer a way out (skip or stop). Needs a counter of misses for the current question, reset when it's answered.
  - **Why:** escalating error handling (Lecture 11). A stuck user gets more help each time instead of the same message, and is never blamed.
- **Mid-task commands (19 Nov):** during the outfit questions the user can (1) **cancel/stop** the task, (2) ask for **help**, which explains the current question and lists its options (contextual help, Lecture 11 discoverability), and (3) **change an earlier answer** ("actually it's freezing").
- **Unrelated requests mid-task (19 Nov): answer, then return.** If a message contains no outfit detail and no command, and `route` confidently matches another intent (e.g. "what's my name?"), the bot runs that handler, then repeats the pending question ("Your name is Hissan. Anyway, what's the occasion?"). The task isn't lost.
  - **Why:** feels natural and is a strong example of context tracking (the bot remembers where it was in the task). Chosen over treating it as an unrecognised answer.
  - **Risk to test:** short answers like "work" or "fine" could be misrouted to another intent instead of being read as answers, so detail words must be checked **before** routing.
- **Explicit confirmation before suggesting (19 Nov):** once all details are collected, the bot repeats them and asks "…is that right?", waiting for yes/no (`yes_words` / `no_words`) before suggesting an outfit.
  - **Why:** explicit confirmation (Lecture 11) catches misread details (e.g. a wrong weather word) before the user sees a wrong outfit.
  - **On "no" (19 Nov):** the bot asks which detail is wrong, the user corrects it (reusing the change-an-earlier-answer feature), and the bot confirms again.
- **Recognising answers: word lists now, similarity fallback later if needed (19 Nov).** Each detail value has a list of words that mean it. The message is lemmatised first (so "weddings" matches "wedding"), then checked against every list.
  - **Why word lists:** they naturally pull several details out of one message (decision above), are predictable and easy to test, and take about 1–2 hours. Similarity compares the *whole* message to one phrase, so it can't easily extract two values from one sentence, and it needs thresholds. Unusual wording that the lists miss is caught by the escalating reprompts, and wrong matches by the explicit confirmation.
  - **Whole-word matching (found while building `find_details`, before its first commit):** my first version checked each key with a plain `in` on the joined text, which matches letters anywhere, so it gave false matches such as "date" inside "update" (date night) and "hot" inside "photoshoot" (hot weather). Fixed by adding a space at both ends of the text and searching for `' ' + key + ' '`, so a key only matches as a whole word. Joining the tokens into one string (rather than comparing token by token) keeps two-word keys like "job interview" working in the same line. Keys are also tried longest first, so "job interview" beats "work" in "a job interview at work". (Not in the git history: the space-padded version is already in the first `find_details` commit, `d9dd939`.) Good report material for testing and iterating on the design.
  - **Later option:** if the lists find nothing, fall back to cosine similarity against example phrases (only useful for single-detail messages).
  - **Machine learning considered:** a Lab 2 classifier has the same limit as similarity (it labels the whole message), and pulling values out of a sentence properly is a tagging task (entity recognition, Lab 4), which the labs don't teach how to build. Real chatbot platforms also use lookup lists for values like these. ML fits better for **intent matching** (comparing a classifier with the similarity approach, as planned in the coursework plan).

### 32. Suggesting, swapping and saving the outfit
- **Choosing items (19 Nov):** for each slot (top, bottom, shoes, + outer, + mid layer), every catalogue item matching the dress code, weather and clothing preference gets a **score**, and the highest is suggested. For a new user all scores are equal; the profile weights (likes, colours, scorching) raise or lower scores once they exist.
- **Showing it:** a simple list, one line per item ("Top: navy hoodie"). Later, if there's time: a natural sentence using Lab 3 template NLG.
- **Swapping:** when the user asks to swap a slot ("different shoes"), the bot lists the **top 5 alternatives by score** for that slot, and the user picks one. Unlimited swaps.
- **No matching item for a slot:** at first, relax a detail (e.g. ignore weather for that slot) and tell the user. Later, fill the catalogue so every combination has at least one item.
- **Saving:** automatically, when the user stops swapping (no separate "shall I save?" question). Saved with the occasion, weather and items.
- **Viewing saved outfits:** a new intent ("show my outfits") that lists them.
- **After saving:** back to normal chat, and the offer counter restarts.
- **Step 5 details settled (26 Nov):**
  - **What each clothing preference includes:** menswear = unisex items only (decision 29); womenswear = womenswear + unisex; mix = everything.
  - **Type → slot mapping:** top (t-shirt, graphic t-shirt, shirt, polo, sports shirt, blouse, crop top); bottom (jeans, chinos, trousers, joggers, shorts, leggings, skirt); shoes (trainers, boots, smart shoes, heels, ballet flats); outer (blazer, suit jacket, coat, puffer jacket, raincoat); mid layer (hoodie, sweater, never the main top); **dress** is its own slot that replaces top + bottom; **tights** are an optional legwear slot, added only under a skirt or dress when it's mild or colder.
  - **Layers by weather:** scorching, warm and mild: basics only (top + bottom or a dress, + shoes); cold: + outer layer; very cold: + mid layer + outer layer.
  - **Tie-breaks are random (approved 26 Nov):** with no profile yet every matching item scores the same, so the bot picks at random among the highest scores (`random.choice`), so outfits vary. `random` is Python standard library, allowed by the coursework, but not in the lab sheets: approved as an exception. Dress vs top + bottom is also a random tie when both are possible.
  - **Empty slot: relax and tell (26 Nov):** if no item fits a slot, first drop the weather filter for that slot, then the dress code filter, and tell the user ("I couldn't find a business formal mid layer, so I've picked the navy sweater"). A coverage check of every dress code × weather × preference found only one gap: business formal + very cold has no mid layer.
  - **Womenswear fixed outfits (26 Nov),** using existing catalogue items, with a new `clothing` column in `fixed_outfits.csv` (menswear for the existing rows): wedding: floral summer dress, black heels, navy blazer; funeral: black midi dress, black tights, black wool coat, black heels; graduation: cream blouse, charcoal trousers, navy blazer, black heels.
- **Step 5 built (26 Nov).** `fixed_outfits.csv` got the `clothing` column and the 11 womenswear rows; the `fixed_outfits` table is dropped and rebuilt from the CSV on every start, so older databases get the new column without being deleted. *(Changed 4 Dec, decided by me: back to emptying it with `DELETE`, like the catalogue, since every database in use already has the column; a database made before 26 Nov would now need deleting once.)* New in `database.py`: `get_catalogue` (items with their dress codes and weathers as lists), `get_fixed_outfit`, `get_profile_scores` (reads the existing `profile` table; a type with no row scores 0, so for now every item ties) and `save_outfit`. Choosing items, the swap list and the texts are in `outfit.py`; the two new states (*happy with outfit*, *choose swap*) are in `chatbot.py`. Choices made while building:
  - **Dropping the dress code goes one step at a time (26 Nov):** dress codes are ordered from sportiest to most formal (`dress_code_order`), and the nearest codes are tried first. Without this, a job interview in very cold weather (business formal, no mid layer) picked the grey hoodie at random; now it falls back to business casual (the navy sweater) before anything casual. Still the agreed rule (weather first, then dress code), just in small steps.
  - **A dress (or tights) only counts if it fits without dropping a filter,** so a dress is never forced into an outfit it doesn't suit; top + bottom are used instead.
  - **The swap list keeps catalogue order among equal scores** (a stable sort), so the list is predictable; randomness is only used for the first suggestion.
  - **Fixed outfits are saved with weather "any"**, because their weather may not be known and the column can't be empty.
  - **Picking from the swap list:** by name, digit or ordinal ("2", "the second one", "the cream blouse"). "one" isn't a number word, because "the black one" would otherwise pick number 1.
  - **Asking for a different part while choosing** ("actually, different shoes") switches to that part's list instead of counting as a miss.
  - **Swap requests are recognised** from slot words ("top", "jacket", "shoes"…) and item types via the type → slot mapping ("swap the hoodie"), lemmatised like the input. A part that isn't in the outfit gets "There's no outer layer in this outfit" and the list of parts that are.
  - **Tested (26 Nov):** the fixed outfits in both versions; 6 generated outfits including the dropped-filter note; every dress code × weather × preference, 10 random runs each, with no missing slot; slot finding (7 phrasings) and option picking (5); whole conversations: swapping by ordinal and by name, switching part mid-choice, a part not in the outfit, "nothing else fits", a fixed outfit that can't be swapped, help, 3 misses in each state (saved / kept), cancel without saving, saving (rows checked in the database), no more offers after saving, and skip from stuck straight into the suggestion.
  - **Found while testing, fixed (26 Nov):** at the offer, "yes for a gym session" went to QA (not exactly "yes", and `route` didn't classify it as `outfit`), and "yes I would love that" was routed to `set_name`. Decision 34 says an answer like "yes, for a wedding" starts the task. `offer_state` now checks, before routing: a no or a reply **starting** with no → decline (checked first, so "no, maybe a wedding later" isn't taken as a yes); any outfit details found → start the task with them; a reply starting with yes → start the task. Tested with 11 replies, including that "yes for a gym session" keeps the gym (the occasion question is skipped).
  - **Help now lists outfits first (26 Nov):** "Plan an outfit, e.g. "I need an outfit for work"", the bot's main task, with an example checked to route to `outfit` (discoverability, Lecture 11; decision 19's pattern of a copyable example).
- **Step 6: viewing, filtering and deleting saved outfits (28 Nov).**
  - **Decided by me (28 Nov), from suggestions I approved one by one:**
    - Two new intents in `intents.csv`: `show_outfits` (11 phrases, e.g. "show my outfits", "what outfits have i saved", "show all") and `delete_outfit` (8 phrases, e.g. "delete an outfit", "remove a saved outfit", "get rid of an outfit").
    - **One sentence per outfit** (aggregation, Lab 3), newest first, e.g. "1. For work in cold weather: white dress shirt, black wool coat, charcoal trousers and black smart shoes." The weather is left out for fixed outfits (saved as "any").
    - **5 at a time;** "show all" (or "all" anywhere in the request) shows every match, and the list ends with how many there are and how to see them all.
    - **The numbers stay the same in every view** (1 = newest overall), so a filtered list shows each outfit's real number and deleting by number is never ambiguous.
    - **Filters:** by occasion (`find_details`: "show my work outfits") and by item (any catalogue item name or type: "outfits with the navy blazer", "my outfits with jeans"); they can be combined.
    - **Nothing saved:** "You haven't saved any outfits yet. Would you like to plan one?"; **nothing matching a filter:** "Sorry, you haven't saved any work outfits yet. Would you like to plan one?". The reply goes through the offer state, and after an occasion filter **a plain "yes" starts an outfit for that occasion** (context tracking).
    - **Deleting with explicit confirmation** (it can't be undone, Lecture 11): "delete an outfit" shows the (filtered) list and asks which; "delete outfit 2" skips the list; either way "Delete outfit 2 (for a wedding: …)? This can't be undone." Two new states, *choose delete* and *confirm delete*, with help, cancel and the usual misses (the 3rd keeps everything). With nothing saved: "You haven't saved any outfits yet."
    - **Help lists** "See your saved outfits" and "Delete a saved outfit", after "Plan an outfit".
  - **Decided while building (28 Nov, to check):**
    - **The saved-outfit intents are exempt from the "2+ unknown words → QA" rule,** like `set_name`: their filters ("the navy blazer", "wedding") are words the intent phrases don't contain, so "show my outfits with the navy blazer" and "remove the wedding outfit" were going to QA.
    - **Added "show me an outfit" to the `outfit` intent** (not in the approved list): it was routing to `show_outfits`, but it means "plan one".
    - **Deleting with only one match** ("delete my wedding outfit") goes straight to the confirmation, because there's nothing to choose.
    - **A delete filtered to nothing** gets the same "Sorry, you haven't saved any … outfits yet. Would you like to plan one?" as showing, following the filter rule above.
    - **During an outfit task:** "show my outfits" shows the list (without the "plan one?" offer) and repeats the question; "delete an outfit" says "You can delete a saved outfit once we've finished this one." and repeats the question. Inputs containing "outfit" are checked for these two intents **before** the details, because otherwise "show my work outfits" filled in "work" as the occasion (a bug found in testing). Short answers like "work" don't contain "outfit", so they're still read as details first (decision 31).
    - **Known limit:** in the other outfit states (confirm, style check, happy…), a saved-outfit request is read by that state as usual, e.g. "my wedding outfits" at the confirmation counts as changing the occasion to wedding.
  - **Routing check (28 Nov, my test): 19 of 20.** "remove my gym outfit" went to `show_outfits`, because "my gym outfit" is closer to the show phrases than "remove" is to the delete ones. **Decided by me:** add two delete phrases with "remove my …": "remove my outfit" and "remove my saved outfit" (now 10 delete phrases). **Re-tested:** 30 of 30 correct (11 delete inputs incl. "remove my gym outfit", "remove outfit 2", "i want to remove my date night outfit"; 10 show inputs incl. "my gym outfits"; 4 outfit; and QA, small talk, name intents).
  - **Code:** `get_saved_outfits` and `delete_outfit` in `database.py`; `join_and`, `saved_description`, `saved_line`, `find_item_filter`, `filter_outfits`, `filter_label` and `find_number` in `outfit.py`; `matching_outfits`, `nothing_saved`, `outfit_list`, `show_outfits_handler`, `ask_delete`, `delete_outfit_handler`, `keep_outfits`, `choose_delete_state` and `confirm_delete_state` in `chatbot.py`.
  - **Tested (28 Nov)** on a scratch copy with 7 seeded outfits: routing of 19 inputs (new phrases, filtered versions, existing intents, QA questions); 5 then all; occasion, type and name filters; an empty filter → plan one → occasion pre-filled; delete by number (numbers close up afterwards); delete from the list with help, a wrong number, an ordinal and then no; one match → straight to the confirmation; nothing saved; the help list; mid-task show and delete.
- **Knowing when the user is done (19 Nov):** after showing the outfit (and after each swap), the bot asks "Happy with this, or want to swap something?". A yes (`yes_words`) means done, and the outfit is saved. A swap request swaps. This reuses the yes/no pattern, and works as a light confirmation phrased as "happy?" rather than "shall I save?".

### 33. Database design (SQLite)
- **Code in its own file (19 Nov):** everything database-related (connecting, creating tables, loading the CSVs, reading and saving) goes in `chatbot/database.py`, imported by `chatbot.py`. Segregation of responsibilities, and it keeps `chatbot.py` from growing.
- **Items with several values (19 Nov):** separate link tables (e.g. `item_weather`, `item_dresscode`) so an item can suit several weather levels and dress codes, and SQL can filter directly. The "proper" relational design, chosen over comma-separated text columns.
- **Users:** one user, as now. The name moves out of `user.txt` into a small user table, together with the clothing preference, so everything about the user is in one place.
- **Catalogue source:** typed into a CSV and loaded into SQLite at start-up (easy to edit, like `intents.csv`). Later, if there's time: a one-off setup script that builds the database file, and the bot only reads it.
- **Fixed wedding/funeral/graduation outfits (changed 19 Nov):** kept **separate** from the catalogue: a small second CSV feeding a separate `fixed_outfits` table (occasion, slot, item). First version was rows in the main table marked as fixed.
  - **Why:** segregation of responsibilities. The normal catalogue is only used for matching, and the fixed outfits only for the three special occasions, so normal matching never has to skip fixed items (otherwise a funeral suit could end up in a gym outfit). It's about 12 rows, so the extra loader code is small.
- **Profile (likes/dislikes):** a table is created now (user, item type, score), even though the learning is an extra for later, so it's ready when needed.
- **Database file (19 Nov):** `chatbot/user_data/database.db` (one database for everything). It holds the user's data (like `user.txt` did), the folder is already gitignored so personal data never goes to GitHub, and the file doesn't need to be submitted: on a fresh copy the bot creates the empty user tables and rebuilds the catalogue from the CSVs.
- **Saved outfits: one row per item (19 Nov),** consistent with the fixed outfits, using **two tables**: saved outfits (one row per outfit: outfit id, occasion, weather…) and saved outfit items (one row per item: outfit id, slot, item). A user can save several outfits for the same occasion, so items are grouped by an outfit id. Same link-table pattern as the catalogue, and nothing is repeated.
- **Catalogue reload:** only the catalogue and its link tables are rebuilt from the CSV. The user, saved-outfit and profile tables are never emptied, so restarts don't wipe the user's data.
- **Slot from type (19 Nov):** the CSV doesn't have a slot column. A type → slot mapping (written once, like `posmap`) says which outfit slot each type fills (hoodie → top or mid layer, jeans → bottom, trainers → shoes…). The slot depends only on the type, never on the individual item, so storing it once avoids inconsistent rows, saves typing on every row, and keeps changes in one place.
- **Several values in one CSV cell (19 Nov):** separated by `|`, e.g. `casual|smart casual` (commas already separate the columns).
- **Catalogue columns (19 Nov):** `name, type, colour, dress_codes, weathers, clothing` (several values `|`-separated; clothing = `unisex` or `womenswear`). Fixed outfits: `occasion, slot, item`, where item is a catalogue item name.
- **Size of the first catalogue (19 Nov):** a smaller first set (~30 items) to get a working prototype fast. When nothing fits a slot, the bot relaxes a detail (decision 32). Full coverage (~50–70 items) is for later.
- **Note:** Lab 0 (4.1.3) only shows creating a table and inserting rows. `SELECT` queries with joins across the link tables go beyond the lab sheet; Lab 0 itself points to SQL tutorials for more.

### 34. The dialogue manager is a state machine in `main`
- **Decision (23 Nov):** instead of the outfit handler running its own nested input loop, `main` keeps the dialogue state (e.g. whether an outfit task is in progress, the collected details, the current question, the miss count) and sends each input to the right step, one turn at a time.
- **Why:** the standard design in professional chatbot frameworks (explicit dialogue state tracking). One place handles every turn, so global commands, routing and the offer counter work the same inside and outside the task. Easier to extend (e.g. the wardrobe-gaps task later) and to test (set a state, feed one input). Lab 2 appendix tip 4: "think of a chatbot as a state machine". Supports the dialogue management and context tracking principles (Lectures 11 and 13).
- **Cost:** about 1–1.5 hours more than a nested loop, and `main` needs restructuring. Chosen over the nested loop because it's the better design and time allows.
- **State names as an `Enum` (24 Nov):** the modes are an `Enum` (`Mode.NORMAL`, `Mode.OFFER`, …) instead of plain strings, so a typo raises an error straight away instead of failing silently (a mode with a typo would never match), and the class is one list of every state. `enum` is standard library but not in the lab sheets; approved as an exception to the lab-only rule.
- **States (23 Nov):** normal, offer, the detail questions (occasion, dress-code follow-up, weather, clothing preference), style check, stuck (3rd miss), confirm details, which detail is wrong, happy with outfit, choose swap. The QA "is this what you mean?" and the name question stay as small nested `input()`s for now.
- **Normal state:** `exit` ends the bot; empty input gets a reprompt; any non-outfit intent runs its handler and stays in normal. Only **non-outfit** inputs count towards the "offer every 3 inputs" counter. The `outfit` intent starts the task: `find_details` runs on that same message, then the bot goes to the first missing question, or straight to *confirm details* if nothing is missing. When the counter reaches 3, the offer is added to the end of that turn's reply ("Your name is Hissan. By the way, want help planning an outfit?") and the state becomes *offer*.
- **Offer state:** yes → start the task with the first question. An outfit request ("yes, for a wedding") → treated like the `outfit` intent, so `find_details` keeps "wedding". No → back to normal. Anything else → routed and answered as normal, back to normal. After a no or anything else, the counter restarts from 0. `exit` ends the bot, as everywhere.
- **Detail question states:** `exit` ends the bot; a cancel word leaves the task (back to normal); help explains the current question and lists its options; any details found are filled or overwritten (so "actually it's freezing" changes an earlier answer), then the next missing question or *confirm details*; no details but a confident other intent → answer it, then repeat the current question; nothing understood → miss count + 1 and a bigger reprompt, and the 3rd miss → *stuck*.
  - **Answering a different question isn't a miss (23 Nov):** if the user gives another detail instead of the one asked ("it's freezing" when asked for the occasion), that detail is filled and the current question is asked again normally, with the miss count unchanged. The user gave useful information, not a wrong answer.
  - **Fixed occasions (23 Nov, changed 25 Nov):** for wedding, funeral and graduation, the weather question is skipped (the fixed outfit never changes with weather), so the bot goes to *confirm details* once the occasion and clothing preference are known. (First version also skipped clothing; see the 25 Nov change below.)
- **Stuck state (23 Nov)** (after the 3rd miss: "Shall we skip this question or stop?"): stop / cancel → leave the task; a valid answer after all → fill it, reset the miss count, continue; **skip** → use a default and tell the user ("No problem, I'll assume everyday clothes"), an implicit confirmation. Defaults: occasion → everyday (casual), weather → mild, clothing preference → a mix, dress-code follow-up → the occasion's first code. Anything unclear again → stop the task, so the bot never loops forever.
- **Confirm details state (23 Nov)** (after "A business formal outfit for an interview in cold weather, is that right?"): yes → suggest the outfit (the fixed one for wedding/funeral/graduation) → *happy with outfit*; no → *which detail is wrong*; a no that already contains the correction ("no, it's freezing") → fill it and confirm again, skipping the extra question; anything else → "Is that right? Please answer yes or no", using the miss count (3rd miss → *stuck*). `exit` / cancel / help as everywhere.
- **Which detail is wrong state (23 Nov)** (after a plain "no": "Which part should I change: occasion, weather or clothing?"): a new value ("freezing") → fill or overwrite → *confirm details*; the name of a detail ("the weather") → clear it and ask its question again (needs a small word list of detail names: occasion/event, weather/temperature, style, clothing/preference); "all of it" / "everything" / "start over" → clear all details, start from the first question; nothing understood → reprompt listing the details, with the miss count (3rd → *stuck*). `exit` / cancel / help as everywhere.
- **Happy with outfit state (23 Nov)** (after "Happy with this, or want to swap something?"): yes → save, back to normal, no more offers this session; a swap request → *choose swap* with the top 5 for that slot; a plain no → "Which part would you like to swap: top, bottom or shoes?" and stay; cancel → leave without saving. Slots are recognised from a small list of slot words ("top", "shirt", "bottom", "trousers", "shoes", "jacket", "coat"…) **and** from item types via the type → slot mapping ("swap the hoodie"). Fixed outfits can't be swapped: the bot says so and asks again whether they're happy. Nothing understood → "Happy with this outfit? Say yes, or tell me what to swap, e.g. the shoes", with a miss count; on the 3rd miss the bot **saves** the outfit ("I'll save this one for you, you can always ask for another"), because it's complete and the user didn't reject it.
- **Choose swap state (23 Nov)** (after "Here are other shoes: 1. …, 2. … Which one?"): the user picks by **number or by name** → replace the item, show the updated outfit → *happy with outfit*; "none" / "keep it" / no → keep the current item → *happy with outfit*; fewer than 5 alternatives → show however many there are; no alternatives at all → "That's the only option for this outfit", staying in *happy with outfit* (choose swap is never entered); nothing understood → reprompt with the list, and on the 3rd miss keep the current item → *happy with outfit*. `exit` / cancel / help as everywhere.
- **Changed (25 Nov): clothing preference first, and fixed outfits come in menswear and womenswear versions.** New question order: clothing preference (only if not saved) → occasion → dress-code follow-up (only if the occasion has several codes) → weather. Fixed occasions (wedding, funeral, graduation) still skip the dress code and weather, but **no longer skip clothing**, because there's a menswear and a womenswear version of each fixed outfit. Users whose preference is "a mix" are asked which version they want for a fixed occasion. Replaces the order in decision 31 and the fixed-occasion rule above.
  - **Needs:** a clothing column and womenswear rows in `fixed_outfits.csv` and the `fixed_outfits` table, and an extra question for "a mix" users on fixed occasions.
- **`next_missing(details, saved_preference)` is a pure function (25 Nov):** it decides the next detail to ask from the details and the saved clothing preference passed in, instead of reading the database itself. Testable with plain values, keeps `outfit.py` about outfit logic and `database.py` about storage (separation of concerns), and its signature shows everything it depends on (dependency injection). The caller fetches the preference with `database.get_clothing_preference()`.
- **Collecting state details (25 Nov):** the order of checks is cancel → help → the `fixed_version` answer → details found → an unrelated request → not understood (escalating reprompts → *stuck*).
  - **Help** is detected with a short word list ("help", "what do you mean", "options"…), not through `route`, which might send "help me choose" to `outfit`.
  - **Unrelated requests:** only **non-QA** intents count. Anything `route` sends to QA ("dunno") counts as not understood and gets a reprompt, instead of a "Sorry, I don't know the answer" from QA.
  - **The clothing preference is saved** to the database as soon as the user gives it (new `save_clothing_preference` in `database.py`), so it's remembered next time (decision 29).
  - **"All options" texts** (for help and the 2nd miss) are generated from the word lists' distinct values, so they never go out of date.
  - **Cancelling resets the offer counter (26 Nov):** after a cancel, the offer counter goes back to 0, like after a "no" to the offer, so the bot doesn't offer an outfit again straight after the user stopped one (Lecture 11: don't push).
  - **Tested (26 Nov):** one detail at a time, help, 3 misses → *stuck*, an unrelated question mid-task, a change of occasion ("actually it's for the gym"), cancel, and the fixed-outfit version question ("mix" is ignored there, "womenswear" accepted) all behave as designed.
  - **Built (25–26 Nov).** Supporting pieces: `save_clothing_preference` (the user's `name` column became nullable, so a preference can be saved before a name); `help_words` matched against the whole reply, not as keywords, so "I need help with a wedding outfit" still has its details filled in, and "unsure" replies ("I don't know", "not sure") count as help so the user sees the options straight away instead of a reprompt; `all_options(detail, details)` returns the joined text ("a, b or c"); `question_for(detail, details)` gives a question's text without resetting the miss count, so the reprompt can repeat the question and the escalation still works; `run_intent(intent, user_input)` answers an unrelated request without running the offer counter, which could otherwise switch the mode to *offer* in the middle of the task. Cancel also resets the offer counter, like a "no" to the offer.
  - **Tested (26 Nov)** with whole conversations: help, filling a detail, an unrelated request (name change) followed by the question again, both reprompt levels, a different detail given instead of the one asked, the dress-code follow-up, the "a mix" + wedding version question (the saved preference stays "mix"), the 3rd miss → *stuck*, and cancel.
- **Confirmation sentence (26 Nov):** the collected details are repeated back and the bot asks "is that right?", e.g. "So that's a smart casual outfit for a date night in cold weather (menswear), is that right?". It uses the dress code (the given one, or the occasion's only one, e.g. business formal for a job interview), the occasion, the weather and the clothing preference, leaving out what isn't there. Fixed outfits have no dress code or weather, and show the version picked ("an outfit for a wedding (menswear)"). Occasions and "a mix" are worded with small dicts ("for the gym", "a mix of menswear and womenswear"), which is lexical choice (Lab 3).
  - **"Yes" is a placeholder** ("outfit suggestions coming soon", back to normal) until step 5 is built. *(Replaced on 26 Nov: "yes" now suggests the outfit, see "Step 5 built" in decision 32.)* **Help** says "Say yes if that's right, or tell me what to change, e.g. the occasion or the weather", then repeats the confirmation.
  - **A new occasion clears an old dress code (26 Nov):** changing "everyday" (casual) to "work" sets the dress code to `None`, which `next_missing` treats as missing, so the follow-up is asked again, unless the reply gives a new code too. (`None` rather than `del`, which isn't in the lab sheets.) Otherwise the bot would confirm "a casual outfit for work". Filling details is shared by the collecting and confirm states (`fill_details`), and so is cancelling (`stop_outfit`).
  - **Tested (26 Nov):** 7 confirmation sentences (every occasion type, a fixed version, a missing preference), help, a correction inside a no ("no, it's for a date" → re-confirmed as smart casual for a date night), a plain no → *which detail is wrong*, 3 unclear replies → *stuck*, a change of occasion → dress-code question again, cancel.
  - **Known gap (fixed 26 Nov by the style check below):** any dress code was accepted, so "casual" for work was confirmed as "a casual outfit for work".
- **Style check built (26 Nov).** Triggered in `continue_outfit`, before the next question, whenever a dress code is known, the occasion isn't fixed, and the code isn't one of the occasion's codes. Every route through the task passes through `continue_outfit` (first message, collecting, confirm), so a mismatch is caught however it was given, including for occasions with only one code ("a casual date"), which never get the follow-up question. Question: "A casual outfit for work? Are you sure? Business casual or business formal would usually suit it better." Replies as planned on 23 Nov, plus: any other detail (a new occasion, a different style) is filled in, which runs the check again.
  - **"The user is sure" is stored in the details** (`details['style_confirmed']`), not as a separate key in `state`: every new task starts with a fresh details dict, so it resets on its own. A new occasion or dress code sets it back to `False`.
  - **A new occasion without a dress code clears the old dress code (kept, 26 Nov),** so the user is never asked about a style they gave several turns earlier.
  - **Tested (26 Nov):** switching to a suggestion, insisting with "yes" (then a weather change doesn't re-check), "no" with two suggestions (asks which) and with one (uses it), help, 3 misses → *stuck*, their own style again, a new occasion during the check.
- **Stuck state built (26 Nov).** It can now be reached from three states (collecting, confirm, style check), so `go_stuck` remembers where it came from (`state['stuck_from']`), and skip and "a valid answer" depend on that:
  - **Skip from a question:** use its default and say so (implicit confirmation). Defaults as planned on 23 Nov; skipping the occasion also sets its dress code ("an everyday casual outfit"). **`fixed_version` → menswear**, because menswear means unisex items only (decision 29), the most neutral choice.
  - **Skip from confirm:** go ahead with the details as they are, like a "yes".
  - **Skip from the style check:** keep the user's own style. The bot only suggested, so it doesn't overrule them.
  - **A skipped clothing preference isn't saved:** "mix" is only a default for this outfit, not something the user said, so they're asked again next time.
  - **The stuck question says what skipping will do** ("Shall we skip this question (I'll assume mild weather), or stop?"), so the default is never a surprise. "Yes" to it counts as skip.
  - **A valid answer after all** (a detail; yes/no/a correction at confirm; a style or no at the style check) goes back to the original state with the miss count at 0, and that state handles it. Anything unclear again stops the task, so the bot never loops forever.
  - **`skip_words`** ("skip", "next", "pass", "you choose", "whatever"…) are checked before `no_words`, which also contains "skip".
  - **Tested (26 Nov):** skip from clothing (preference stays unsaved), occasion, dress code, fixed version, confirm and style check; a valid answer after stuck (weather; "no" at confirm); help; stop; unclear again → task stopped.
- **Which detail is wrong state built (26 Nov).** Order of checks: start over → cancel → help → a new value → the name of a part → not understood.
  - **"Start over" restarts the questions here** (with "everything", "all of it"…, in `restart_words`), and is checked before cancel. Everywhere else, "start over" still cancels the task.
  - **The question lists only the parts that apply:** occasion always; style if the occasion has several dress codes or one was given; weather unless it's a fixed outfit; clothing always. E.g. a wedding: "Which part should I change: occasion or clothing?" (content determination, Lab 3). The joining ("a, b or c") moved into a shared `join_or`, also used by `all_options`.
  - **A new value straight away** ("it's freezing") is filled in and confirmed again.
  - **Naming a part** ("the weather", "the clothes", "the style"; `detail_name_words`, lemmatised and matched like `find_details`) **asks that question again directly**, even the clothing question when a preference is saved. For a fixed outfit with a "mix" preference, "clothing" asks the menswear/womenswear version question. The answer goes through the collecting state, so it's filled in and confirmed again.
  - **A clothing change is saved as the new preference**, the same as in the collecting state: anything the user states is remembered.
  - **Stuck from here:** "Shall we skip this and go with the details as they are, or stop?"; skip goes ahead like a "yes". A part name, new value or "start over" after stuck goes back to this state.
  - **Left as it is (26 Nov):** answering a different detail during the style check repeats the style-check question. It's consistent with the other states and rare.
  - **Step 5 (suggesting outfits) is planned separately**, so "yes" at the confirmation stays a placeholder for now. *(Built later on 26 Nov, see "Step 5 built" in decision 32.)*
  - **Tested (26 Nov):** the detail-name matcher (8 phrasings), the parts list for 4 occasions, naming a part then answering, a new value straight away, a clothing change (saved), a wedding version change, start over, help, stop, 3 misses → stuck → skip, and stuck → a part name after all (leading on into the style check).
- **Conversational markers added (28 Nov, decided by me).** The brief's prompt-design question is "Have conversational markers and key phrases been used?", and the outfit questions had none. Two kinds added (Lecture 11):
  - **Acknowledgements:** when the user gives outfit details, the bot repeats them before the next question: "Got it, work." / "Got it, business formal and very cold weather." Also an implicit confirmation that the details were understood. Used when details arrive in the collecting state (including the fixed-outfit version) and when a task starts with details in the request or the offer reply; not after corrections at the confirmation, which repeats everything anyway.
  - **Progress markers (timelines):** "First," on the first question of a task that started with no details, and "Last question:" on the weather question (always last for generated outfits) and the menswear/womenswear version question (last for fixed outfits), only where it's always true, so the bot never says "last" and then asks another. Not on reprompts.
  - **Built** with `with_marker` and `acknowledgement` in `outfit.py`; `continue_outfit`, `normal_state`, `offer_state` and `collecting_state` in `chatbot.py`. **Tested (28 Nov):** "First," and "Last question:" (weather and version), acknowledgements for one and two details, a task started with details; full suite before committing: routing 30/30 and 35/35, conversations 29/29, stress test 0 crashes.
- **Smaller choices made while building (25–28 Nov), logged afterwards (28 Nov).** These were implementation choices, not agreed in advance; listed so every decision behind the code is on record.
  - **Differs from the plan above (to decide):** "Answering a different question isn't a miss: … the miss count unchanged" (23 Nov). In the code, giving another detail goes through `continue_outfit`, which **resets** the miss count to 0. So a user who keeps giving other details never escalates; the plan said the count should stay as it was.
    - **Decided by me (28 Nov): change the code to match the plan.** The count belongs to the question (decision 31) and the question isn't answered yet; a user who missed once, gave another detail, then missed again gets the full options list, which they need after struggling twice; and there are only four details, so keeping the count can't trap anyone. Check 4 of `collecting_state` now puts the count back when the same question is asked again; a different next question still starts from 0. **Tested:** miss → "its freezing" (not a miss) → miss now gets the 2nd reprompt (all occasions); the dress-code question after it starts from 0.
  - **Input handling:**
    - Every state lowercases the reply and strips spaces and `?!.` from both ends before checking the word lists, so "Help?" and "Never mind." match. The yes / no / help / cancel / skip / keep lists are matched against the **whole** reply, so a longer reply with details isn't mistaken for a plain yes or no.
    - At the offer, the first word is taken with `split()` and stripped of `,.!`, so "yes, …" and "no, …" are recognised.
    - In the confirm state, **any** reply with details counts as a correction, not only one starting with "no" ("actually it's freezing" works too).
    - In *choose swap*, a "no" means keep the current item; in *happy with outfit*, a "no" or "swap" asks which part, and cancel leaves without saving.
    - A "mix" answer to the fixed-outfit version question isn't a version, so it falls through to the details check: "mix" is saved as the preference again and the version question is asked again.
  - **Wording:**
    - Reprompts: 1st miss "Sorry, I didn't catch that." + the question; 2nd miss "Sorry, I still didn't catch that. You can say …" (all options); 3rd → *stuck* with "Sorry, I'm still not sure." At the confirmation, the 1st and 2nd misses get the same "Sorry, is that right? Please answer yes or no."
    - Confirmation: "So that's … , is that right?", with "a"/"an" chosen by the first letter ("an outfit", "a casual outfit") and the weather as "in cold weather".
    - Style check: the suggestions start the sentence, so they're capitalised (`capitalize`, Lab 3).
    - Stuck help: "Say skip and I'll go with what's suggested, say stop to leave the outfit, or just answer the question."
    - Outfits are shown top of the body down: top / dress, mid layer, outer layer, bottom, legwear, shoes (document structuring, Lab 3); slots are named "mid layer" and "outer layer".
    - Swap messages were reworded after testing for grammar: "There's no outer layer in this outfit" (was "doesn't have a outer layer") and "Sorry, nothing else fits this outfit for the shoes" (was "That's the only shoes that fits").
  - **Dialogue logic:**
    - `all_options` keeps the word lists' order with a loop instead of `set()` (a set would lose the order, so the weather wouldn't read hottest to coldest); the dress-code options come from `occasion_dress_codes` (only the codes that suit the occasion), not `dress_code_words`; the version options are the clothing values without "mix".
    - Naming "the style" for an occasion with one code asks "Should it be sporty?"; naming "the weather" for a fixed outfit asks the weather question even though weather isn't listed there (the answer is stored but not used).
    - Dress vs top + bottom: the best dress score is compared with the **average** of the best top and best bottom scores, so one high-scoring top doesn't outweigh a dress on its own.
    - Saved-outfit requests (show / delete) don't count towards the "offer every 3 inputs" counter, because they can change the mode themselves.
  - **Database:**
    - `save_user_name` now checks whether the user's row exists, instead of whether `get_user_name()` is `None`: a row can exist without a name (the preference saved first), and a second INSERT with id 1 would crash.
    - `get_catalogue` and `get_saved_outfits` read each table with a plain `SELECT` and group the rows in Python with `defaultdict` (Lab 1), and the outfit filters run in Python, instead of SQL joins (which go beyond Lab 0's SQL).
    - `save_outfit` finds the new outfit's id with `SELECT MAX(ID)` instead of `cursor.lastrowid`, which isn't in the lab sheets.
    - `delete_outfit` removes the outfit's items before the outfit row, so no items are left without an outfit.
  - **Testing:** everything was tested on a scratch copy of the bot with its own database, never the real `user_data/database.db`.
- **Question texts live in `outfit.py` (25 Nov):** a dict (detail name → question) next to `next_missing`, which returns the names they're looked up by. The dress-code question is built from the occasion's options (template NLG, Lab 3). A separate `responses.py` for all bot text (the professional pattern) was considered and left as a possible later refactor.
- **Style check state (23 Nov)** (after "are you sure you want that style for this occasion? Wouldn't one of these be more appropriate: …?"): a suggested style → use it; their own style again, or "yes" (= "I'm sure") → use theirs; "no" → if only one style was suggested, use it, otherwise ask them to pick one and stay here; nothing understood → a reprompt listing the choices, with the same miss count as the detail questions. `exit` / cancel / help as everywhere.

### 35. Known limitations are kept for the report (28 Nov)
- **Decision (decided by me):** the bot works well enough, so these limitations are left as they are and discussed in the report, instead of being fixed. Only essential work is still to do (the evaluation: routing metrics against a baseline, QA scores, the usability study).
- **Why:** time is better spent on testing and evaluation, which the report needs; each fix would add code and new edge cases, and robustness of what exists beats extra features (each component gets the mark of its weakest criterion).
- **The limitations (from a review on 28 Nov, not each re-tested):**
  - **Understanding:** detail words only work if they're in the word lists (no "party", "brunch", "beach"; only 8 occasions; no spelling tolerance, e.g. "weding"); no negation for the weather or other details ("not cold, it's warm" takes the first match), and since the rain tip was removed, negation is only handled at the offer and for the user's mood in small talk (added 28 Nov); yes/no are only understood as whole replies at the confirmation ("yeah sure" is a miss); routing rests on small phrase sets and one threshold, and the planned comparison with a Lab 2 classifier hasn't been done.
  - **Dialogue:** the name question and QA's "Is this what you mean?" are nested `input()`s outside the state machine, so `exit`, cancel and help don't work inside them; only the collecting state answers unrelated requests (elsewhere in the task they're misses, and saved-outfit requests are read as answers); details can't be changed once the outfit is shown; a dress can only be swapped for another dress, and fixed outfits can't be changed; after one saved outfit the bot doesn't offer again that session.
  - **Outfit quality:** the `profile` table isn't written to yet, so every item scores 0 and choices are random (no learning of likes/dislikes); no colour or style coordination between items; a small catalogue (32 items, some slots with 1–2 alternatives) with data quirks (hoodie and sweater skip "cold"; blazer and suit jacket only "cold").
  - **Saved outfits:** the same outfit can be saved twice; numbers change after a delete.
  - **Replies to the outfit offer (found 6 Dec, decided by me on 9 Dec: not fixed for now, mentioned in the report):** `offer_state` looks for outfit details before routing, so a reply that names an occasion starts the outfit task. "show my work outfits" as the first reply to the start-up offer gives "Got it, work. Should it be business casual or business formal?" instead of the list, and "delete my gym outfit" starts a gym outfit. The same happens after "You haven't saved any … outfits yet. Would you like to plan one?". Nothing is lost or deleted, and saying "no" to the offer first works. Possible fix: route first and send show and delete requests to `normal_state`.
  - **Privacy (Lecture 12):** no "forget me": the user can't delete their name, preference or saved data (Privacy by Design would expect it).
  - **Code structure (decided by me, 28 Nov: kept as it is):** `chatbot.py` is large (about 1,000 lines) because it holds the vectors and routing, the handlers, every dialogue state and `main`. The other files are already separated by responsibility (`database.py` storage, `outfit.py` outfit logic and wording, `word_lists.py` data, `preprocessing.py` the NLP pipeline). The next step would be splitting `chatbot.py` into `routing.py`, `handlers.py`, `dialogue_states.py` (with `Mode`) and a `chatbot.py` with only `main`; a single extra file wouldn't work, because the states and `main` would import each other. Not done: the code is fully tested, and with a week left the change wouldn't add marks or functionality.

### 35b. Code consistency rule (5 Dec)
- **Decision (decided by me):** all code must be consistent with the code I wrote myself (the checkpoint code) and use only what Labs 0–4 teach. These are the most important rules, above efficiency or neatness, because I have to be able to explain every line as my own work.
- **Applied (5 Dec):** a scan of the code written by Claude found `bool()`, `max()` and `rstrip()`, which aren't in the labs; they were replaced with lab-based code (a comparison with `{}`, a conditional expression, sorting as in Lab 1's ranking, and `strip()`). `range` and the dict methods `.items()` / `.values()` were kept and approved (`.keys()` was already in my own `preprocess`). Style differences beyond the functions used are checked while commenting each function; the already-commented parts were made less dense the same day (a `switch_off` helper, long lines split into named steps, plain loops in `is_yes`).
- **Noticed while checking:** since "well" was removed from the mood words (decision 38, #19), "I don't feel well" gets the neutral mood reply instead of the negative one. A limitation; the reply ("Thanks for telling me") still fits.

### 36. Performance evaluation: intent routing (1 Dec)
- **Decision (decided by me, from the Lab 4 handout):** evaluate `route()` as a classification task on a fresh labelled test set (`evaluation/routing_test.csv`, ~85 inputs): **all 15 labels** (every small talk topic its own class), with `question` covering both real QA questions and off-topic requests (out-of-scope handling, the CLINC150 point in Lab 4). Metrics: accuracy, macro-F1, `classification_report`, confusion matrix; baseline `DummyClassifier(strategy='most_frequent')` fitted on the `intents.csv` labels (Lab 4 Task 10); and a list of misrouted inputs for the discussion (Task 12).
- **Why a fresh test set:** the routing tests from 28 Nov were used to fix the routing, so scoring on them would be testing on what was tuned (data leakage, Lab 4 Tasks 4 and 7).
- **Test inputs:** drafted by Claude, edited by me. **Limitation:** the drafts were written with knowledge of the phrase list, so they may be easier than real users' inputs (representativeness, Lab 4 section 2.2.4).
- **The script** `chatbot/evaluate_routing.py` is mine to write (skeleton made for me). It's in `chatbot/` so it can `import chatbot` without `sys.path`. The evaluation files are **included in the submitted zip**, as evidence that the results are reproducible.
- **Not used:** Wilcoxon / Holm tests (they compare several systems over cross-validation folds; here there's one system and a baseline).
- **Results (2 Dec, on the unedited draft test set, 85 inputs):** accuracy **0.800** (68/85), macro F1 **0.815**; baseline (always `outfit`, the most frequent intent in `intents.csv`) accuracy 0.059, macro F1 0.007. Perfect (F1 1.00): show_outfits, delete_outfit, small_talk_mood (the keyword rules). Weakest: small_talk "how are you" (F1 0.40: "how's your day going", "you alright?", "what's going on with you" → QA) and compliments (recall 0.40). `question` has recall 0.93 but precision 0.56: **12 of the 17 errors fell into QA**, the safe fallback (the bot apologises and suggests help instead of doing the wrong thing). Riskier errors: "I'm off, bye" and "I love this chatbot" → set_name (no name trigger is found, so the name isn't changed, but the bot asks for one); "what time is it" (off-topic) → small_talk_identity, the out-of-scope problem from Lab 4's CLINC150 example.

### 37. Performance evaluation: QA search (2 Dec)
- **Decision (decided by me, from Lab 4 §2.3 and Task 15):** evaluate the QA search as a retrieval task on `evaluation/qa_test.csv`: 25 dataset questions reworded the way a user would type them (not copied, Lab 4 §2.3), each with its exact dataset question as the target, plus 5 questions the dataset can't answer (empty target). Any row with the target question counts as relevant, because many questions have several answer rows.
- **Metrics:** Precision@1 (in effect answer accuracy, since the answer comes from the matched row), Recall@5 and MRR for the in-dataset questions; the **three-tier outcome** for all 30 (answered correctly / answered wrongly / confirmed / rejected; for the out-of-dataset ones: rejected / confirmed / answered), which tests decision 8's claim that the bot never gives a wrong answer without asking first.
- **Hard negatives:** 4 of the 5 out-of-dataset questions have related questions in the dataset (e.g. "who won the 2022 world cup" vs "who won fifa world cup 2010"), so a weak search would confidently answer the wrong thing.
- **Split of work:** same as the routing evaluation: test set drafted by Claude for me to edit (same limitation), skeleton `chatbot/evaluate_qa.py` made for me; at my request (to finish the evaluation), Claude then wrote all five steps and ran it.
- **Results (2 Dec, on the unedited draft test set):** **Precision@1 0.880** (22/25 top matches right), **Recall@5 0.960**, **MRR 0.920** (when the top match is wrong, the right one is usually 2nd).
  - **Three-tier outcome, the 25 in the dataset:** 16 answered correctly, **0 answered wrongly**, 7 confirmed first, 2 rejected. Decision 8's claim holds for these: the bot never gave a wrong answer without asking first. The cost: 9 of 25 (36%) weren't answered straight away (confirmed or rejected), so users with rephrased questions often have to confirm.
  - **The 5 not in the dataset:** 3 rejected, 1 confirmed first ("boiling point of mercury" → "what the atmosphere on mercury", 0.51), **1 answered wrongly: "who won the 2022 world cup" matched "who won the 2010 world cup" with score 1.00**. `preprocess` removes anything that isn't a word (`word.isalpha()`), so the years are dropped and both become "win world cup". A clear limitation for the report: numbers and dates are ignored by the QA search, so questions that differ only by a number look identical. (Possible fix, not made: keep numbers in `preprocess`.)
  - **Wrong top matches (3):** "in what year was john adams elected president" → "when was washington elected president" (0.59), "what is a stanza in a poem" → a question about a poem (0.64), "where do giant pandas live in the wild" → "how did wild bill's father die" (0.36). All scored below 0.75, so they were confirmed or rejected, never answered: the thresholds did their job. The pattern: a shared rare word ("wild", "poem", "elected president") outweighs the topic word.

### 38. Problems found by testing the bot myself (2 Dec), to plan later
Two self-test conversations (a pilot usability test) found these. **Not fixed yet**: to be planned. **The full annotated transcript is in `docs/pilot-test-2-dec.md`** (report material: the exact dialogue for each problem, plus what worked well). After the fixes, rerun the same conversation for a before/after comparison.
1. **The whole reply saved as the name:** "Hi mate im Hissan" → "Nice to meet you, Hi mate im Hissan!" (the name question takes the whole reply unless it has "call me", "my name is"…). Idea: also look for "im", "i'm", "i am", "it's" in the name question.
2. **"no that is all" listed the saved outfits:** it's closest to the `show_outfits` phrase "show all". Idea: in normal chat, a reply starting with "no" gets a closing reply.
3. **"looks good" at "Happy with this?" was a miss:** idea: add looks good / perfect / love it / great / good / nice / sounds good / happy / all good to `yes_words`.
4. **"just going outside" / "going outside" were misses for the occasion:** idea: outside, going out, day out, walk, errands, town, uni, class, college → everyday.
5. **"warmish" was a miss:** idea: warmish, coldish, chillyish, hottish.
6. **"call me hissy" saved "hissy" in lowercase:** idea: capitalise the first letter only (so "McLean" stays as it is).
7. **"why did you not capitilise it" → QA's "don't know":** leave as a limitation (questions about the bot itself).
8. **"I want to leave" started an outfit task** (closest to "i want an outfit"). **Decided by me: leave phrases ("i want to leave", "go away", "quit", "I'm done"…) ask "Do you want to close the chat?"; yes closes, no carries on** (explicit confirmation stops accidental exits mid-task). Needs a small new state.
9. **"leave me" → "Sorry, I didn't catch your name"** (`set_name` matched "…me" like "call me"). Idea: `set_name` only counts if the input contains a name trigger phrase (same idea as the delete keyword rule); also fixes "I'm off, bye" and "I love this chatbot" from the routing evaluation.
10. **"go awaY" → "Is this what you mean? 'what is go daddy.com?'"** (QA confirm tier on junk): mostly fixed by 8; otherwise a QA limitation.
11. **"no" while answering the occasion question was a plain miss:** idea: the first reprompt adds "(or say stop to cancel)", so the way out is discoverable.
12. **"How are you?" was followed straight away by the outfit offer** (two questions in a row, against decision 26): idea: no offer after a reply that ends with a question; it moves to the next turn.
13. **(Session 3) "what can you help me with then to make me less bored" → QA's "don't know":** close to the help phrase "what can you help with", but the extra words count as unknown, and 2+ unknown words → QA (decision 17). Idea: exempt help from the unknown-word rule, or add longer help phrases; the negative mood reply could also suggest what to do.
14. **(Session 3) "looks good I guess" and "yes man" at "Happy with this?" were misses**, only a plain "YES" worked (`yes_words` match the whole reply). Idea: accept a reply that starts with a yes word, as `offer_state` already does; with #3's words, "looks good I guess" would work too.
- **Seen again in session 3:** #2 (a plain "no" after "Can I help you with anything else?" → QA's "don't know") and #6 ("Hello again, hissy").
- **Fixes (decided by me, 2 Dec, from a suggested plan approved in three groups):**
  - **A, understanding replies:** `yes_words` gained looks good, looks great, perfect, love it, great, good, nice, sounds good, happy, all good, that works, cool (#3); a helper `is_yes` also accepts a reply that **starts with** a yes phrase ("yes man", "looks good I guess"), used in the confirm, style check, happy, stuck and confirm-delete states and QA's "Is this what you mean?" (#14). In the confirm state a reply with outfit details is still a correction first, and in the happy state a swap request is checked before the broad yes. Everyday occasion words: outside, go out, day out, walk, town, uni, university, class, college (#4). Weather: warmish, hottish → warm; coldish, chillyish → cold (#5).
  - **B, names:** the name question takes the words after "im" / "i'm" / "i am" / "it's" / "its" / "this is" ("Hi mate im Hissan" → Hissan), and if a reply of 3+ words has none, asks once "Sorry, what should I call you? Just your name is fine." (#1). Names are saved with the first letter capitalised ("hissy" → Hissy) (#6). `route` only allows `set_name` when the input contains a name trigger phrase ("call me", "my name is"…), like the delete keyword rule (#9).
  - **C, flow:** in normal chat a reply that is or starts with a no word gets "No problem! I'm here if you need anything else. Type "exit" whenever you want to leave." (#2). **Leave phrases** (`leave_words`: leave, i want to leave, leave me, go away, i'm done, close the chat, i have to go…; "quit" stays a cancel word) are checked in `main` before any state and ask "Do you want to close the chat?": yes → Goodbye; no → "No problem, let's carry on." and back to the same state (the pending question is repeated if it was collecting); anything else → asks again. New state `CONFIRM_LEAVE` (#8). The first reprompt while collecting adds "(Say "stop" to cancel.)" (#11). No outfit offer after a reply that ends with "?"; it moves to the next turn (#12). `help` is exempt from the 2+ unknown-words → QA rule, plus the phrase "what can you help me with" (#13).
  - **Not fixed:** #7 and #10 (limitations); keeping numbers in `preprocess` (the 2022 World Cup case, decision 37), because it would change the QA vectors and invalidate the QA evaluation and thresholds.
  - **Tested (2 Dec):** the pilot inputs replayed on a scratch copy: every targeted problem now behaves as intended (Hissan, Hissy, "just going outside" → everyday, "warmish" → warm, "looks good I guess" → saved, "no that is all" → closing reply, "i want to leave" / "leave me" → close question, no → carry on, yes → Goodbye, no offer right after "How are you?", the bored help request → help). Still imperfect but harmless: "I'm off, bye" → neutral mood reply; "I love this chatbot" → QA confirm.
- **Session 4 (2 Dec, returning user) found more (full transcript in `docs/pilot-test-2-dec.md`):**
  15. **"i want mental help" → the outfit help list.** An ethics problem (Lecture 12, Value Sensitive Design): a user asking for mental-health help got a list of outfit features.
  16. **"can you asnwer my question" and "i want an apple" started an outfit task** (similarity on "can you … my" / "i want an …").
  17. **"who is a singer" → "Your name is Bob."** (similar to "who am i").
  18. **"what is an apple" → the identity reply "I'm a chatbot…"** (similar to "what are you").
  19. **"well i have a question" → "Great to hear!"** ("well" was a positive mood word, here a filler).
  - Also noticed: the outfit offer came back every 3 inputs even after two "no"s, which felt naggy.
  - **The pattern behind 16–18 (for the report):** intent matching keeps stop words (needed for "my name" vs "your name", decision 13), so short inputs match on **function words** ("who is", "what is", "can you", "i want") rather than meaning, a bag-of-words limitation (Lecture 4).
- **Fixes for session 4 (decided by me, 2 Dec):**
  - **#15:** a `wellbeing_words` list (mental help, mental health, depressed, suicidal, self harm, hurt myself, want to die, panic attack…) is checked in `main` before any state: the bot says it's sorry, that it's only a wardrobe assistant and can't help with this, and points to real help (Samaritans 116 123, free and any time; NHS 111; 999 in an emergency), then carries on in the same state.
  - **#16–18: keyword guards per intent** (`intent_guard_words`), the same idea as the delete and set_name rules: `outfit` needs an outfit word (outfit, wear, clothes, dress, put on…) or an outfit detail; `ask_name` needs "name", "who am i", "call me" or "called"; `small_talk_identity` needs "you", "your", "yourself"… Without one, that intent's phrases score 0.
  - **#19:** "well" removed from the positive mood words.
  - **Offer timing:** after a "no" to the outfit offer, the next offer waits 6 inputs instead of 3 (`offer_gap`).
  - **Tested (2 Dec):** session 4 replayed: the wellbeing reply appears; "can you asnwer my question" → help; "who is a singer", "what is an apple", "i want an apple" → QA; "what is my name", "who am i", "who are you", "are you a robot", "what should i put on", "I need something for the gym", "dress me for a wedding" still route correctly. Still imperfect but harmless: "well i have a question" → the neutral mood reply; "what am i called" → QA. Routing evaluation: accuracy 0.800, macro F1 0.818.
  - **Routing evaluation after the first fixes:** accuracy 0.800 (unchanged), macro F1 0.819 (was 0.815): set_name's precision is now 1.00 ("I'm off, bye" and "I love this chatbot" no longer go to set_name, though they're still misrouted). The evaluation barely moved because most fixes were in the dialogue states, which it doesn't measure (the point that good component numbers don't guarantee a smooth conversation).
- **For the report:** self-testing found real usability problems, and the fixes (once made) are evaluation-led changes.

---

## Testing

### Functional reliability tests (28 Nov)
Run on a scratch copy with its own database, by feeding scripted input to `main` (one-off scripts, not saved).
- **Scripted scenarios:** 27 whole conversations with expected replies: the checkpoint prompts (new and returning user, name, small talk, help, QA), the full outfit task with saving, a remembered preference, several details in one message, a fixed outfit, the style check, a correction at the confirmation, which-part-to-change, escalating misses → stuck → skip, help / an unrelated request / cancel mid-task, swapping, a fixed outfit that can't be swapped, the offer reply with details, showing / filtering / deleting saved outfits (the database row checked), and a restart keeping the name, preference and outfits. **All pass** (the first run had 4 failures: 2 were mistakes in the test script, 2 are the routing problem below).
- **Stress test:** random sessions of 5–40 inputs drawn from ~80 phrases (real requests, answers in the wrong state, commands, numbers, junk, empty input, a 300-character input, accented characters), sometimes starting as a new user. First run: 400 sessions / 9,104 inputs, **1 crash**; after the fix: 1,000 sessions / 22,797 inputs (5 random seeds), **0 crashes**, and every input got a reply.
  - **The crash (fixed, 28 Nov, essential fix):** for a fixed outfit, "no" at the confirmation then "the style" built the dress-code question for an occasion with no dress codes (`KeyError: 'wedding'`), which stopped the bot. Style isn't offered there, but the user can still name it; now the bot says "An outfit for a wedding is a set, so it has no style to change." and asks which part again.
- **Routing of outfit requests: 23 of 30 correct** (open, not fixed yet). 4 went to `delete_outfit` ("I want an outfit", "outfit for a funeral", "outfit for a date night", "a smart casual outfit") and 3 to QA ("a casual outfit for work", "something casual for everyday", "I need clothes for the gym"). The `delete_outfit` phrases added in step 6 share "an outfit" and "i want…" with these requests. Nothing is deleted (deleting always asks for confirmation), but the user gets the wrong reply.
  - **Fixed (28 Nov, decided by me, from two suggested fixes):** (1) **a delete keyword check in `route`:** without a delete word (`delete_words`: delete, remove, get rid, forget, erase) the delete phrases score 0, so the request goes to the best other intent; and the other way round, a delete word together with "outfit" is always `delete_outfit` (added while building, because "erase outfit 1" and "forget my wedding outfit" still failed: "erase" is in no phrase, and "forget" lost to "my … outfit"). (2) **Six more `outfit` phrases** (data augmentation, Lab 2 appendix): "i want an outfit", "an outfit for a wedding", "a casual outfit", "outfit for a date", "clothes for the gym", "something casual to wear".
  - **Older bug found by the stress re-run (fixed, 28 Nov):** for an input with no intent words ("asdf", empty), `search_intents` returned one 0 per **QA question** (1,473) instead of one per intent phrase. It was harmless until the keyword check indexed the scores by intent, which crashed; now it returns `len(intents)` zeros.
  - **Re-tested (28 Nov):** outfit requests **30 of 30**; the other routing set **35 of 35** (13 delete wordings incl. "erase outfit 1" and "forget my wedding outfit", 10 show, 3 outfit, 4 QA, 5 other intents); junk input still goes to QA; stress test 1,000 sessions / 22,458 inputs, **0 crashes**; the scripted conversations 28 of 28 (2 first showed as failures because of the test's expectations: more outfits had been saved, so the work outfit wasn't in the newest 5, and there were 3 gym outfits, so the delete correctly asked which one).

### Checkpoint conversation (17 Nov)
A full scripted run as a brand-new user (temporary folder, so no saved name), covering the five TA test prompts:

| User | Bot |
|---|---|
| *(bot speaks first)* | Hello! What's your name? |
| Hissan | Nice to meet you, Hissan! |
| Hi | Hello again, Hissan! How can I help you today? |
| What is my name | Your name is Hissan. |
| How are you | I'm doing well, thanks for asking, Hissan! Ask me a question whenever you're ready. |
| What can you do | Here's what I can do, Hissan: (list of abilities with examples) |
| What are stocks and bonds | In finance, a bond is an instrument of indebtedness of the bond issuer to the holders. |
| call me Sam | Nice to meet you, Sam! |
| what is my name | Your name is Sam. |
| exit | Goodbye! |

All six checkpoint ticks work in one run.

### Stress testing (17 Nov)
Inputs chosen to try to break the bot, run as a new user and in different orders. **No crashes.**

| Input | Bot's response | Result |
|---|---|---|
| Empty reply when asked for a name | "No problem! You can tell me later by saying "call me ..."." Nothing saved | ✅ |
| "What is my name" before giving a name | "I don't know your name yet. What should I call you?" | ✅ |
| A bare name ("Hissan") in reply to that | Before the fix: routed to QA, "Sorry, I don't know the answer to that." After: name saved | ❌ → ✅ (decision 21) |
| Empty input / only spaces in the main loop | "Sorry, I didn't catch that. Type "help" to see what I can do." | ✅ |
| Only punctuation (`?!.,`) | "Sorry, I don't know the answer to that. Try rephrasing it, or type "help"…" | ✅ |
| Only numbers (`12345`) | Same friendly fallback | ✅ |
| A very long sentence (~1,500 characters about stocks and bonds) | Answered from QA (bond answer), no slowdown or crash | ✅ |
| "my name is" with nothing after it | "Sorry, I didn't catch your name. What should I call you?" Saved name kept | ✅ |
| "my name is Hissan Uddin" (two-word name) | Routed to set_name, full name saved | ✅ |
| Changing the name ("call me Sam" after "Hissan") | New name saved and used | ✅ |
| "help" before a name is known | Help list without a name | ✅ |
| Prompts in a different order (name question first, greeting last) | All handled correctly | ✅ |

### Handler and helper tests (17 Nov)
Each function was tested on its own before being connected to `main`. Name tests ran in a temporary folder so the real `user.txt` wasn't touched.

**`get_user_name` / `save_user_name`**

| Situation | Result |
|---|---|
| No `user_data/` folder at all (fresh copy) | `get_user_name` → `None`, no crash (before the fix: `FileNotFoundError`) |
| `user.txt` exists but is empty | `None` |
| `save_user_name("Hissan")` in a fresh folder | folder and file created, `get_user_name` → `'Hissan'` |
| `save_user_name("Sam")` afterwards | replaces the old name → `'Sam'` |

**Name extraction in `set_name_handler`**

| Input | Name extracted |
|---|---|
| my name is Hissan | `Hissan` |
| My name is Hissan Uddin! | `Hissan Uddin` (capital "My" matched, "!" removed) |
| You can call me Sam. | `Sam` (longest trigger used, "." removed) |
| hi, my name is Hissan | `Hissan` (trigger not at the start) |
| I'm called Hissan | `Hissan` |
| call me | empty → "Sorry, I didn't catch your name…", saved name kept |
| hello | empty (no trigger) |

Bugs found and fixed on the way: the search was case-sensitive, it only matched at the very start (`pos == 0`), the result of `strip()` was thrown away, the loop didn't stop at the first match, the reply was missing ", " ("Nice to meet youHissan"), and an empty name returned `None`.

**`greeting_handler`**

| Situation | Reply | Saved |
|---|---|---|
| New user answers "Hissan" | Nice to meet you, Hissan! | `Hissan` |
| New user answers "my name is Hissan Uddin" | Nice to meet you, Hissan Uddin! | `Hissan Uddin` |
| New user answers "Sam!" | Nice to meet you, Sam! | `Sam` |
| New user answers nothing | No problem! You can tell me later… | nothing |
| Returning user | Hello again, Sam! How can I help you today? | — |

**`ask_name_handler`, `small_talk_handler`, `help_handler`**: each tested with and without a saved name. The name appears in the reply only when it's known ("Your name is Hissan." / "I'm doing well, thanks for asking, Hissan!" / "Here's what I can do, Hissan:"), and the unknown-name versions read naturally.

Earlier test results: QA thresholds (decision 8), intent preprocessing (decision 13), routing (decision 17: 27 of 28 inputs, plus the bugs found while building `route`).

---

## Identity and data

### 23. Store the user's name in `chatbot/user_data/`, kept out of git
- **Extracting the name (`set_name_handler`):** the `set_name` phrases from `intents.csv` are reused as triggers (one list, nothing to keep in sync), tried longest first so "you can call me Sam" isn't cut at "call me". The trigger is found in a lowercase copy, but the name is cut from the original input to keep its capitals. Punctuation is stripped ("Sam." → "Sam").
- **Empty name is never saved:** "call me" on its own gets "Sorry, I didn't catch your name. What should I call you?" and the saved name is kept, so a half-finished sentence can't wipe it out (error handling / reprompt, Lecture 11).
- **Asking for an unknown name:** "What should I call you? (e.g. "call me Sam")": a constrained prompt with an example, so the user's reply uses a trigger phrase and routes to `set_name` (Lecture 11, prompt design).
- **Greeting (`greeting_handler`):** a returning user gets "Hello again, Hissan!" (personalisation, "welcome back", Lecture 13). A new user is asked for their name, and the reply is read straight away inside the handler. Most people answer with just "Hissan", which has no trigger phrase, so `route` wouldn't send it to `set_name`. Reading it in place is context tracking (Lecture 13), the same approach as the QA yes/no. A reply with a trigger ("my name is Hissan") is passed to `set_name_handler`; an empty reply saves nothing and tells the user how to give it later.
  - Known limitation: any non-empty reply is saved as the name (e.g. "I'd rather not say"). A word limit could guard against this later.
- **Missing file = no name yet:** `get_user_name` returns `None` when `user.txt` doesn't exist (first run, or a fresh copy where `user_data/` is gitignored) or is empty, instead of crashing.
- **Why:** it's personal data, so it isn't pushed to GitHub. One file for the current user is enough for the checkpoint. Several users or more data per user would need one file per user or SQLite (Lab 0 section 4.1.3).
- **Links:** Lecture 12 (Privacy by Design).

---

## Project decisions (not design, but worth remembering)

| Date | Decision |
|---|---|
| 9 Nov | Skipped Step 2 of the checkpoint plan (paper preprocessing check) to save time; the issue it would have found came up in Step 4b instead |
| 10 Nov | Work directly on `main` (no branches), commit whenever something works |
| 10 Nov | Removed the Claude co-author line from all commits |
| 16 Nov | Checkpoint lab day; the bot wasn't finished by then (handlers came on 17 Nov) |
| 17 Nov | Lab sheets 0–4 are the reference for which tools to use; the few standard-library extras already in the code are kept (decision 22) |
| 17 Nov | Read the coursework brief: 70% of the module, due 9 Dec; the transaction is the main missing feature |
| 17 Nov | Big refactor postponed until the wardrobe version of the bot (duplicate preprocess/search functions, repeated threshold calls) |
| 17 Nov | Comments added by the AI are placeholders, to be rewritten in my own words |
| 17 Nov | Whether to rewrite the AI-written code (see the log below) is left until the end |
| 17 Nov | Switched to fast bug-finding: the AI says exactly which line is wrong and what to change; I type the fix |
| 19 Nov | Lab-based improvements kept as extras, to add only after the main functionality works: feedback (thumbs up/down) into the profile (Lab 3 §3.1), an intent classifier compared with similarity (Lab 2), retraining from logged fallback inputs (Lab 2, Lab 1 §8), data augmentation of example phrases (Lab 2 tip 2), a yes/no/maybe classifier (Lab 2 tip 4), WordNet synonyms for word lists and QA (Lab 1 §7.4.2, Lab 3 §3.4), "two interpretations" for close QA scores (Lab 1 Task 8), template NLG for varied replies and outfit descriptions (Lab 3), saving the fitted vectorizers with pickle/joblib (Lab 1 §2.2). Evaluation (Lab 4) is required, not an extra |
| 17 Nov | Build the most important functionality first (a working outfit transaction covering every marking criterion), then add extras only if time allows. Candidates to add later: profile learning (likes/dislikes, colours), all 19 occasions, scorching weighting, dress/tights rules, postponed fixes. Reason: other coursework limits time to about 2 hours a day, and the mark is set by the weakest criterion |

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
| 17 Nov | Added the missing-file check (`os.path.exists`) to my `get_user_name` |
| 17 Nov | Wrote `save_user_name` (creates `user_data/` if missing, writes the name) |
| 17 Nov | Wrote the `name_triggers` list (set_name phrases, longest first) |
| 17 Nov | Fixed the trigger loop in my `set_name_handler` (lowercase search, any position, keep the stripped result, break) |
| 17 Nov | Fixed the reply text and added the empty-name `else` in `set_name_handler` |
| 17 Nov | Wrote empty skeletons (def line, TODO comment, placeholder return) for `ask_name_handler`, `greeting_handler`, `small_talk_handler`, `help_handler` |
| 17 Nov | Wrote `ask_name_handler` |
| 17 Nov | Wrote `greeting_handler` |
| 17 Nov | Wrote `small_talk_handler` |
| 17 Nov | Wrote `help_handler` |
| 17 Nov | Rewrote `main` (greet first, empty-input reprompt, route → handler), added `question_handler`, reworded the QA error messages |
| 17 Nov | Ran the checkpoint conversation and stress tests, and wrote up the Testing section |
| 17 Nov | Moved the ask-and-read name logic into `ask_for_name`, used by `greeting_handler` and `ask_name_handler` |
| 17 Nov | Added comments and section headers throughout `chatbot.py` (to be rewritten in my own words) |
| 17 Nov | Suggested the words for the `no_words` list (typed into the code by me) |
| 19 Nov | Added 10 example phrases for the new `outfit` intent to `intents.csv`, and tested the routing |
| 19 Nov | Added 4 more `outfit` phrases with "choose"; reran the routing test |
| 24 Nov | Gave the `Mode` enum (the 9 state names from decision 34) in chat; pasted into the code by me |
| 19 Nov | Filled in the first catalogue (`data/catalogue.csv`, 32 items) and the fixed outfits (`data/fixed_outfits.csv`, 12 rows) to my column design, checked every value against my lists and the coverage, and added both files to git |
| 21 Nov | Wrote empty skeletons (def line, TODO comments, `pass`) for `load_catalogue` and `load_fixed_outfits` in `database.py` |
| 21 Nov | Fixed the `enumerate` bug in my `load_catalogue` loop and wrote the rest (link-table inserts, commit, close); ran it twice to check the row counts |
| 21 Nov | Wrote `load_fixed_outfits` in `database.py` (same pattern as `load_catalogue`); ran it twice to check the row counts |
| 21 Nov | Added `setup_database` to `database.py` and the `import database` and start-up call in `main` in `chatbot.py` |
| 21 Nov | Added the `nltk.download(..., quiet=True)` lines to `chatbot.py`, set up `.venv` from `requirements.txt`, and made a 3-row placeholder QA dataset (the real one was missing) to test start-up |
| 21 Nov | Wrote `get_user_name` and `save_user_name` in `database.py` (SELECT / INSERT / UPDATE on the `user` table) and tested them in a scratch copy |
| 21 Nov | Removed the file-based `get_user_name` / `save_user_name` from `chatbot.py`, switched the 6 callers to the `database.py` versions, and tested new user / returning user / name change / restart on a scratch copy |
| 21 Nov | Wrote the outfit word-list dicts in `chatbot.py` (`weather_words`, `occasion_words`, `occasion_dress_codes`, `dress_code_words`, `clothing_words`) from decisions 27–29, with lemmatised keys checked against the lemmatiser |
| 21 Nov | Moved `posmap`, `yes_words`, `no_words` and the outfit dicts from `chatbot.py` into a new `word_lists.py`, and updated the references |
| 21 Nov | Moved `posmap` back into `chatbot.py`, above `preprocess` |
| 21 Nov | Moved the NLTK imports and downloads, stop words, `lemmer`, `posmap`, `preprocess` and `preprocess_intent` from `chatbot.py` into a new `preprocessing.py` (so the outfit code can share them without a circular import) |
| 21 Nov | Wrote `outfit.py` with `detail_lists` and `find_details` (lemmatise, longest key first, first match per detail), and tested it on 14 inputs |
| 25 Nov | Wrote `save_clothing_preference` in `database.py`, made the user `name` column nullable and adjusted `save_user_name`; tested on a scratch copy |
| 25 Nov | Suggested and wrote the `help_words` list in `word_lists.py` |
| 25 Nov | Wrote `all_options` in `outfit.py` and tested it for every detail |
| 26 Nov | Wrote `question_for` in `outfit.py` and `run_intent` in `chatbot.py` (moved out of `continue_outfit` and `normal_state`); tested on a scratch copy |
| 26 Nov | Wrote `collecting_state` and its branch in `main` from my check order; tested with whole conversations on a scratch copy |
| 26 Nov | Wrote `confirmation_for` (with `occasion_phrases` and `clothing_phrases`) in `outfit.py`, and `confirm_state`, `stop_outfit` and `fill_details` in `chatbot.py`; tested on a scratch copy |
| 26 Nov | Switched `fill_details` from `del` to setting the dress code to `None`, and updated `next_missing` to match |
| 26 Nov | Wrote `better_styles` and `style_check_question` in `outfit.py`, and `style_check_state`, the check in `continue_outfit` and its branch in `main` in `chatbot.py`; tested 7 conversations on a scratch copy |
| 26 Nov | Wrote `skip_words` in `word_lists.py`, the skip defaults (`skip_defaults`, `default_phrases`, `skip_default`, `default_phrase`) in `outfit.py`, and `stuck_question`, `go_stuck`, `stuck_state` and its branch in `main` in `chatbot.py`, from my four choices; tested 10 conversations on a scratch copy |
| 26 Nov | Wrote `detail_name_words` and `restart_words` in `word_lists.py`, `join_or`, `find_detail_name` and `which_detail_question` in `outfit.py`, and `which_detail_state`, its stuck handling and its branch in `main` in `chatbot.py`, from my choices; tested 8 conversations on a scratch copy |
| 26 Nov | Asked me the step 5 questions one at a time, and ran a coverage check of the catalogue against my answers |
| 26 Nov | Built step 5 from my answers: the womenswear rows and clothing column in `fixed_outfits.csv`; `get_catalogue`, `get_fixed_outfit`, `get_profile_scores`, `save_outfit` and the rebuilt fixed-outfits loader in `database.py`; `type_slots`, `slot_names`, `slot_words`, `swap_words`, `keep_words`, `number_words`, `dress_code_order` in `word_lists.py`; the item choosing, swap list and texts in `outfit.py`; `suggest_outfit`, `save_outfit`, `happy_state`, `choose_swap_state` and their branches in `main` in `chatbot.py`; tested on a scratch copy |
| 26 Nov | Fixed `offer_state` (replies starting with yes/no, and replies with outfit details, handled before routing) and added the outfit line to `help_handler`; tested 11 offer replies on a scratch copy |
| 28 Nov | Suggested the step 6 design (intent phrases, list format, filters, deleting, help lines) for my approval one by one, then built it: the intent phrases in `intents.csv`, the routing exemption, `get_saved_outfits` / `delete_outfit`, the list and filter functions in `outfit.py`, the show and delete handlers and the two delete states in `chatbot.py`; tested on a scratch copy |
| 28 Nov | Logged my own smaller build choices from 25–28 Nov that were missing from this file, and flagged the miss-count difference from the plan |
| 28 Nov | Changed check 4 of `collecting_state` so the miss count carries on after a different detail (my decision); added the two "remove my …" delete phrases I asked for to `intents.csv`; re-ran the routing test (30 of 30) |
| 28 Nov | Built the rain tip from my plan (decision 27): filled in `rain_words`, added rain to `detail_lists`, the negation check in `find_details`, "rainy" in `confirmation_for` and the tip in `suggest_outfit`; added the -ing forms after a test failure; tested on a scratch copy |
| 28 Nov | Reverted the rain tip at my request (code files back to commit `42931b0`), checked the bot still runs, and logged the removal |
| 28 Nov | Reviewed the bot for shortcomings at my request and listed them (decision 35) |
| 28 Nov | Ran functional reliability tests at my request (27 scripted conversations, a random stress test of 1,000+ sessions, a routing check of 30 outfit requests), fixed the crash it found in `which_detail_state`, and wrote up the results under Testing |
| 28 Nov | Fixed the outfit-request routing with the two fixes I approved (the delete keyword check in `route` plus `delete_words`, and 6 `outfit` phrases), added the "delete word + outfit → delete" rule, fixed the wrong-length scores in `search_intents` found by the stress re-run, and re-ran all the tests |
| 28 Nov | At my request, removed every comment from `chatbot.py`, `database.py`, `outfit.py`, `word_lists.py` and `preprocessing.py` (377 comments; the code itself checked unchanged), so I can write and annotate the comments myself. The old comments are in commit `8af90a5` |
| 28 Nov | Suggested the small talk extension for my approval one by one, then built it: the new intents and phrases in `intents.csv`, mood word lists and replies in `word_lists.py`, `find_mood` and the new `small_talk_handler` in `chatbot.py`, routing rules (no renaming without a name word, mood statements, exact phrase beats QA), and lowercasing before tagging in `preprocess_intent`; tested on a scratch copy |
| 28 Nov | At my request, wrote `docs/commenting-plan.md` (the order to read and comment the functions in) and added section labels only (headings, no explanations) to the five code files: 60 labels, code checked unchanged. All the other comments are mine to write |
| 28 Nov | At my request, wrote `docs/comments-guide.md`: a style guide for the comments (with one worked example) and the key points each function's comment should cover, as hints; the comments themselves are mine to write |
| 28 Nov | Checked the bot against the brief's feature and design sections I pasted in; suggested weather small talk and conversational markers for my approval, then built them (`small_talk_weather` intent and replies, `with_marker`, `acknowledgement`, and the calls in `chatbot.py`); tested on a scratch copy |
| 28 Nov | Checked my comment on `preprocess` and, at my request, fixed it (kept my wording; added the lowercasing, the removal of non-words, and why stop words are removed) |
| 28 Nov | Checked my comment on `preprocess_intent` twice and, at my request, fixed it (kept my wording; untangled the second line; added that it's also used for outfit details, the "my name" / "your name" example, and lowercasing before tagging) |
| 28 Nov | At my request, wrote the summary comment at the top of `preprocessing.py` |
| 28 Nov | Checked my summary comment at the top of `chatbot.py` and, at my request, completed it (kept my first lines; added routing, the handlers, the dialogue states and the main loop, as a list) |
| 28 Nov | Checked my settings comment in `chatbot.py` and, at my request, reworded its first sentence only (the rest is mine to write) |
| 28 Nov | Corrected the accuracy of my threshold sentences in `chatbot.py` at my request, adding nothing new ("above" / "at or below" the lower threshold, and the reply wording) |
| 28 Nov | After I changed the lower QA threshold check to `>=` (to match the upper one), updated the comment to "at or above" / "below" the lower threshold |
| 28 Nov | Fixed the formatting of my intent threshold comment at my request (wrapped the long line, split the run-on sentence, spelling, "QA"), keeping my wording |
| 28 Nov | At my request, reworded lines 29–30 of the QA threshold comment, and wrote the comments for `this_path` and the four data lists in `chatbot.py` |
| 28 Nov | At my request, wrote the comments for `name_triggers` and `offer_question` in `chatbot.py` |
| 28 Nov | At my request, added a full stop to the end of every comment that didn't have one (6 comments in `preprocessing.py` and `chatbot.py`; section labels left as they are) |
| 28 Nov | At my request, wrote the comments for the vectorizers and matrices in `chatbot.py` |
| 28 Nov | Checked my `process_search` comment and fixed it at my request (the wrong function name, "user's", "QA question", wrapping, full stop), and added an inline comment on `transform` |
| 28 Nov | Reformatted my `search_docs` comment at my request (wrapping, full stop, "dataset", "questions"), and added two inline comments (the all-zero vector guard, cosine similarity) |
| 28 Nov | Checked my `rank_search` comment and fixed it at my request (`question_handler`, not `help_handler`; QA or intents; the (index, score) pair; full stop) |
| 28 Nov | At my request, wrote the comments for `does_result_pass_threshold` and `answer_question` (with one inline comment on the "Is this what you mean?" step) |
| 28 Nov | At my request, tidied `answer_question`: the confidence level is worked out once (`level`) instead of up to three times, the last case is a plain `else`, and the unneeded `answer = ""` is gone; behaviour unchanged (checked at 0.9, 0.75, 0.6, 0.5, 0.3); also removed the stray space in "Is this what you mean ?" |
| 1 Dec | Planned the routing evaluation with me from the Lab 4 handout; drafted the test set `evaluation/routing_test.csv` (85 inputs, 15 labels, incl. 10 reworded dataset questions and 5 off-topic requests) for me to edit, and made the skeleton `chatbot/evaluate_routing.py` (imports, labels, TODO steps); the script itself is mine to write (at my request, wrote step 1: reading the test set, step 2: the predictions, step 3: the metrics, step 4: the DummyClassifier baseline, and step 5: listing the misrouted inputs). Limitation for the report: the draft inputs were written by someone who knew the phrase list |
| 2 Dec | Planned the QA evaluation with me (decision 37); drafted `evaluation/qa_test.csv` (25 reworded dataset questions with checked targets, 5 the dataset can't answer) for me to edit, and made the skeleton `chatbot/evaluate_qa.py` |
| 2 Dec | At my request, wrote all five steps of `chatbot/evaluate_qa.py` (Precision@1, Recall@5, MRR, the three-tier outcome, wrong top matches), ran it, and found why the 2022 World Cup question was answered wrongly (numbers removed by `preprocess`) |
| 2 Dec | Planned the fixes for the pilot-test problems (decision 38) for my approval in three groups, then built them: new word-list entries and `leave_words` / `name_intro_words` in `word_lists.py`, one help phrase in `intents.csv`, and in `chatbot.py` `is_yes`, `starts_with_no`, the name-question changes, capitalised names, the set_name trigger rule and help exemption in `route`, the closing "no" and offer rule in `normal_state`, the cancel hint, and the `CONFIRM_LEAVE` state in `main`; replayed my pilot inputs and reran the routing evaluation |
| 2 Dec | Analysed my session 4 conversation and, after my approval, fixed #15–#19 and the offer timing: `wellbeing_words` and the support reply in `main`, `intent_guard_words` and the guard loop in `route`, "well" removed from the mood words, `offer_gap` in `offer_state` / `normal_state`; added session 4 to the pilot transcript; replayed it and reran the routing evaluation |
| 4 Dec | Checked my `process_intent` comment twice and, at my request, finished it (fixed "because", split the TF-IDF point into its own sentence, completed the "Returns" line) |
| 4 Dec | Checked my `search_intents` comment, and at my request added an inline comment on the all-zero vector check and fixed two words in my comment ("similarity", "intent phrases") plus the full stop |
| 4 Dec | Checked my `match_intent` comment and fixed it at my request (top_doc as the (index, score) pair, "phrase", "dataset", the below-threshold case, formatting) |
| 4 Dec | Checked my `count_unknown_words` comment and fixed it at my request (what the list holds, the reason for counting, typos, formatting) |
| 4 Dec | At my request, started the `route` comment with only its "Used by" line (the rest is mine to write); later finished one sentence of my comment (the mood / about-an-outfit part) at my request |
| 4 Dec | At my request, removed the redundant mood → set_name check in `route` (every name trigger contains a name word, so the name-trigger rule already covers it; routing and the evaluation unchanged, 0.800 / 0.818), and updated my `route` comment to describe the name-trigger rule instead, plus small grammar fixes |
| 4 Dec | At my request, added inline comments in `route` on the whole-word cleaning line (`words = …`) and on the intent guard loop, and finished my main `route` comment (the guards and the final decision); then, at my request, restructured it: a short big-picture comment above the function, and my detailed sentences moved inline above the lines they describe (wording kept; code checked unchanged) |
| 4 Dec | At my request, wrote the comments for the stage 2 handlers: `set_name_handler`, `ask_for_name`, `ask_name_handler`, `greeting_handler`, `help_handler`, `question_handler` and `run_intent` (big picture above each, inline comments on the name extraction, capitalisation, introduction words and re-ask); code checked unchanged |
| 4 Dec | At my request, replaced my name in two comment examples with "Bob", and restructured my `preprocess`, `preprocess_intent` and `process_intent` comments into a big-picture line above the function and my detail sentences inline (wording kept, nothing added; code checked unchanged) |
| 4 Dec | New way of working on the comments (my plan): in the plan's order, Claude explains each item until I understand it, then comments it. Explained and commented the small talk word lists in `word_lists.py`, then `find_mood` and `small_talk_handler`; then `this_path` and `create_tables` in `database.py`, then `load_catalogue`, `load_fixed_outfits` and `setup_database` |
| 4 Dec | At my request, changed `load_fixed_outfits` from `DROP TABLE` + recreate to `DELETE FROM` (the same as `load_catalogue`), and updated its comment; tested on a fresh scratch database (23 rows after two start-ups, no duplicates) |
| 4 Dec | Explained and commented the user functions in `database.py`: `get_user_name`, `save_user_name`, `get_clothing_preference`, `save_clothing_preference` |
| 5 Dec | Explained and commented `Mode`, then `is_yes` and `starts_with_no` |
| 5 Dec | At my request (my rule: all code consistent with my own code and the lab sheets), scanned the code Claude wrote for functions not in Labs 0–4, and replaced three with lab-based code: `bool(...)` in `route` → `!= {}`; `max()` in `find_mood` → a conditional expression, and in `best_score` → sort and take the first (Lab 1 ranking); `rstrip()` in `normal_state` → `strip()`. Kept `range` and `.items()` / `.values()` (approved by me). Checked: mood detection, `best_score`, routing and the routing evaluation unchanged |
| 5 Dec | At my request, made Claude's code in the already-commented parts less dense and closer to my own style (my code left as it is): a `switch_off` helper with a plain loop replaces the three repeated switch-off list comprehensions in `route`; the long `about_outfit` and mood-check lines are split into named steps (`has_outfit_word`, `starts_like_mood`); the `words` line is split (`clean_words`); the long `elif` list is now `unknown_words_allowed`; `is_yes` and `starts_with_no` use plain loops / ifs instead of one-line expressions; `ask_for_name`'s `sorted(...)` is its own line. Checked: yes/no helpers, routing, the routing evaluation (0.800 / 0.818) and the name question unchanged |
| 6 Dec | Explained and commented `main`; explained `continue` and why closing the chat takes two turns; at my request added "leave the chat" and "leave chat" to `leave_words` (they weren't caught, as the list only matches whole phrases); explained `normal_state` and, at my request, changed its acknowledgement line from a conditional expression to a plain if/else (my style), and the three in `offer_state` (`first_word`, `state['details']`, the acknowledgement line) the same way; then the five in the already-commented functions (`find_mood`: `start` and the return; `small_talk_handler`: `name_part` and `topic`; `help_handler`: `opening`). Conditional expressions inside list comprehensions are kept. Checked: `find_mood` gives the same moods. Then commented `normal_state`, explained and commented `offer_state` |
| 6 Dec | At my request (my rule: every choice made with `if` is written as an if/else or if/elif block, for consistency), replaced the remaining one-line conditional expressions in the whole project: `nothing_saved`, `outfit_list` and `show_outfits_handler` in `chatbot.py`; `confirmation_for` and `build_outfit` in `outfit.py`; two lines in `evaluate_qa.py`. Conditional expressions inside list comprehensions are kept (the only way to write them there). Checked: confirmation sentences, the "nothing saved" reply and the QA evaluation (0.880 / 0.960 / 0.920) unchanged |
| 6 Dec | At my request (same rule: an early `if ... return` is followed by an `else` or written as `elif`, so a reader sees the alternative), changed the simple cases in the already-commented parts: `route` (the outfit return), `greeting_handler`, `is_yes`, `starts_with_no`, `normal_state` (the task intents and the rest as one if / elif / else chain), `offer_state` (the last outfit check). The rest of the project is done stage by stage while commenting. Cases with work between the checks are left for me to review one by one: `route` (the delete and mood checks), `ask_for_name`, the "no" check in `normal_state`, the yes / no / details checks in `offer_state`, and the checks at the top of `main`'s loop. Checked: yes/no helpers and the routing evaluation (0.800 / 0.818) unchanged. After comparing a nested version of `offer_state` (5 levels deep) with the flat one, I decided to keep all of these as they are: when there's work between the checks, the early returns stay flat |
| 6 Dec | At my request, took the plain word lists out of the commenting plan (they explain themselves); only the ones holding logic get one line (`occasion_dress_codes`, `type_slots`, `slot_names`, `dress_code_order`, `number_words`). Explained and commented `occasion_dress_codes`, then `detail_lists` and `find_details` (incl. why the joined text has spaces at both ends, `in` on a string vs a list, and why tokens aren't compared one by one); explained and commented `next_missing` and made its last `return None` an `else` (my if/elif rule); explained and commented `questions`, `question_for` (its last return now in an `else`), `with_marker` and `acknowledgement`; then `all_options` and `join_or` (its last return now in an `else`); then `continue_outfit`, `fill_details` and `stop_outfit`; then `collecting_state`, with its back-to-back checks made `if / elif` (cancel / help / saved outfits, show / delete, fixed version / details) and the last reprompt an `else` (my rule). Checked on a scratch database copy: help, reprompts, a different detail mid-question, a side request and cancel behave as before |
| 6 Dec | Explained and commented the style check (`better_styles`, `style_check_question`, `style_check_state`); `else` after the last returns and the back-to-back checks as `if / elif` (my rule). Checked on a scratch database copy: no / yes / a suggested style / help / a miss, and "no" with two suggestions, behave as before |
| 6 Dec | Explained and commented the confirmation group (`occasion_phrases` / `clothing_phrases`, `dress_code_for`, `confirmation_for`, `confirm_state`); in `confirm_state`, the back-to-back checks as `if / elif` and the last reprompt an `else` (my rule). Checked on a scratch database copy: help, no, a new detail, a miss and "yes looks good" behave as before |
| 6 Dec | Explained and commented the "which part is wrong" group (`find_detail_name`, `which_detail_question`, `which_detail_state`); in `which_detail_state`, the back-to-back checks as `if / elif` and the last reprompt an `else` (my rule). Checked on a scratch database copy: a detail name, a new value, "everything", a miss, and "the style" for a wedding behave as before |
| 6 Dec | Explained and commented the stuck group (`skip_defaults` / `default_phrases`, `skip_default`, `default_phrase`, `stuck_question`, `go_stuck`, `stuck_state`); `else` after the last returns, and in `stuck_state` the back-to-back checks as `if / elif` chains with the COLLECTING skip and the final stop in `else` blocks (my rule). Checked on a scratch database copy: skipping the weather and the occasion, a real answer after being stuck, and a fourth miss behave as before |
| 6 Dec | At my request, wrote `docs/handover.md`, a guide for continuing on my other laptop (current state, my standing rules, the commenting process, what's left, testing on a scratch database copy), and pointed `CLAUDE.md` to it |
| 6 Dec | At my request, rewrote `docs/handover.md` in full detail and checked every fact in it against the project. The checks covered the stage 8–10 code (what each function does and the style changes my rules need), the git history, the data and database, both evaluations (re-run, unchanged: routing 0.800 / 0.818, QA 0.880 / 0.960 / 0.920) and the video demo path (two scripted conversations on a scratch database copy). Found two things for me to decide, not fixed: (1) a reply to the outfit offer that names an occasion ("show my work outfits", "delete my gym outfit") starts the outfit task, because `offer_state` checks for details before routing; (2) `main`'s leave comment gives "bye" as an example, but "bye" is small talk. Updated the time left in `CLAUDE.md` (about 9–11 h) |
| 9 Dec | At my request, changed the example in `main`'s leave comment from ("bye") to ("close the chat"), since "bye" is small talk, not a leave phrase (comment only, no code change) |
| 9 Dec | Explained and commented stage 8, suggesting the outfit (`get_catalogue`, `get_fixed_outfit`, `get_profile_scores`, `type_slots`, `slot_names`, `dress_code_order`, `preference_items`, `slot_order`, `fits`, `candidates`, `best_score`, `pick_best`, `weather_layers`, `build_outfit`, `show_outfit`, `suggest_outfit`). `fits` is now an `if / elif / else` chain (my rule). At my request, made two dense lines simpler: the `nearby` list comprehension in `candidates` is a plain loop with `i >= 0 and i < len(order)` (the chained comparison isn't in the labs), and the legwear check in `build_outfit` is split into named steps (`has_skirt`, `under_dress_or_skirt`, `cold_enough`). Checked on a scratch database copy: `fits`, `candidates` and `build_outfit` give the same results as before for every occasion, dress code, weather and preference (630 seeded runs); `suggest_outfit` works for a built and a fixed outfit |
| 9 Dec | At my request (the stage 8 comments were longer than the ones from other days), shortened them to match: one-line headers for `get_catalogue`, `get_fixed_outfit`, `get_profile_scores`, `best_score`, `pick_best`, `weather_layers` and `show_outfit`; one inline comment in `get_catalogue` instead of two; two fewer comment lines in `candidates` (comments only) |
| 9 Dec | Explained and commented stage 9, swapping and saving (`number_words`, `find_slot`, `which_slot_question`, `alternatives`, `swap_list`, `pick_option`, `database.save_outfit`, `save_outfit`, `happy_state`, `choose_swap_state`). In `happy_state` and `choose_swap_state`, back-to-back checks as `if / elif` and the last branches in `else` (my rule). At my request: `save_outfit` uses `details.get('weather', 'any')` (`dict.get`, Lab 3) instead of `or 'any'`. Checked on a scratch database copy: the old and new `happy_state` / `choose_swap_state` give the same replies and state for 66 inputs, the numbered list is unchanged, and a fixed outfit is still saved with weather 'any' |
| 9 Dec | Suggested replacing `enumerate(..., start=1)` with a hand-made counter in `swap_list`, `filter_outfits` and `evaluate_qa.py`, saying `start=` might not be in the labs; at my request made the change, then, when I asked whether this is how the labs do it, found that my own Lab 1 search engine already uses `enumerate(filtered_docs, start=1)` and no lab numbers things with a counter. At my request reverted all three to `enumerate(..., start=1)` (the code is the same as before; QA evaluation unchanged, 0.880 / 0.960 / 0.920). **Decision (mine):** `enumerate(..., start=1)` is fine, as it's in my own lab code. At my request, also checked the other changes made because something wasn't in the labs: `bool()`, `max()` and `rstrip()` (5 Dec), the chained comparison in `candidates` and `or 'any'` in `save_outfit` (9 Dec) appear in neither my lab files nor my 17 Nov checkpoint code, so those changes stand. Then, at my request, went through every code change made since commenting started (28 Nov, commits `1bcbe2e` to now): each one is my rule (if/else, elif / else), my request (e.g. the `answer_question` tidy, `DROP` → `DELETE`, the 5 Dec "less dense" changes, today's two simpler versions), a lab-rule replacement checked above, or my own edit (the `>=` threshold, the `tagged_tokens` rename, the joined wellbeing `print` lines, which no edit of Claude's made). The `enumerate` change was the only unnecessary one |
| 9 Dec | Explained and commented stage 10, saved outfits (`get_saved_outfits`, `delete_outfit`, `join_and`, `saved_description`, `saved_line`, `find_item_filter`, `filter_outfits`, `filter_label`, `find_number`, `matching_outfits`, `nothing_saved`, `outfit_list`, `show_outfits_handler`, `ask_delete`, `delete_outfit_handler`, `keep_outfits`, `choose_delete_state`, `confirm_delete_state`). Back-to-back checks as `if / elif` and the last branches in `else` (my rule) in `join_and`, `show_outfits_handler`, `delete_outfit_handler` and the two delete states. At my request: the two `continue` checks in `filter_outfits` as `if / elif`, and the list of numbers in `choose_delete_state`'s reprompt built in its own line (`number_texts`) instead of inside the f-string. Checked on a scratch database copy with 24 saved outfits (reset before each call): the old and new versions give the same replies, state and saved outfits in 49 cases (showing with filters, "all" and mid-task; deleting by number and by filter; choosing; confirming), and `filter_outfits` and `join_and` are unchanged |
| 9 Dec | Explained and wrote the comments at the top of `database.py`, `outfit.py` and `word_lists.py`, saying what each file is responsible for (`chatbot.py` and `preprocessing.py` already had one). Comments only; the files still import |
| 11 Dec | At my request, ran the final check of the commenting plan: two scripted conversations on a fresh scratch database (a new user, then a returning user) covering every stage: name, help, QA (answered, and "Is this what you mean?" with a no), small talk with negation, an outfit with a miss, help, a side request, a correction, very cold layers, the style check, saving, showing, filtering, "show all", deleting with confirmation, swapping by number and keeping an item, a fixed outfit, the wellbeing reply, three misses → stuck → skip → stop, and closing the chat with a no and then a yes. Everything worked, with no errors |
| 11 Dec | At my request, saved my first usability tester's two sessions from the terminal as transcripts in `docs/usability-test-1.md`, with the typing corrections removed; session 1 replaced with my own full copy (the terminal had cut off its start); added the tester's spoken feedback at the end |
| 12 Dec | At my request, wrote `docs/report-guide.md` for working offline: the structure of each report section, an example for a made-up recipe chatbot (not report text), and the facts about my bot to write from. Re-ran both evaluation scripts (same results as before) and traced why tester 1's inputs were misrouted |
| 2 Dec | Set up the Mac tester package at my request: `start.command` (double-click launcher: checks Python, creates `.venv-chatbot`, installs the requirements and `certifi` for NLTK's downloads, starts the bot), `TESTER-INSTRUCTIONS-MAC.txt`, `.gitattributes` (LF for `.command`), `.gitignore` entries, and built `dist/wardrobe-chatbot-mac.zip` with the launcher kept executable |
| 2 Dec | Analysed two of my test conversations and listed the problems with suggested fixes (decision 38); not fixed yet. Saved my full conversation as an annotated transcript in `docs/pilot-test-2-dec.md` |
