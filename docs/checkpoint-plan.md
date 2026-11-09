# Getting to the checkpoint

**Goal:** get the check (all 6 ticks) in the **Monday 16 November lab**.
**Sources:** "Checkpoint info" in Lecture 7 (Part 1) and Lecture 13 (repeated at the start), plus the design principles in Lectures 11 and 13. The coursework brief only says to "satisfy the requirements of the intermediate formative checkpoint" as a starting point.
**Marks:** 0%. Lecture 11 calls it "(Optional)". It's formative feedback on the "core architecture" part of your coursework. But everything you build here becomes your coursework chatbot, so none of it is wasted. Lecture 13 ends with "one more lab to get your checkpoint feedback", so the 16th is your last chance.

---

## What you need to show

You demo the chatbot **running on the command line** to a TA or the convener, and **show them the code**. They check that question answering is **not hard-coded**.

| Tick | What it means |
|---|---|
| 1. Working demo (cmd line) | It runs in the terminal without crashing |
| 2. Similarity-based intent matching | The user's input is compared with example phrases by similarity, and the best match **routes the control flow** to the function that handles that intent (the slides' wording) |
| 3. Identity management | It asks for your name, stores it, and uses it |
| 4. Question answering | It answers from the **QA dataset**, not from `if` statements |
| 5. Small talk | It handles things like "how are you" |
| 6. Discoverability | It can tell the user what it can do |

The slides also say each intent must "produce a **coherent response** to the user".

**The five test prompts they'll type**, with what your bot should do:

| Prompt | Expected behaviour |
|---|---|
| Hi / Hello | greet the user and ask their name |
| What is my name | tell the user their name |
| How are you | answer |
| What can you do | answer (list your bot's abilities) |
| What are stocks and bonds | answer **from the QA dataset** |

---

## How we work (same rules as always)

- **You write all the code.** I explain, plan and help debug. That's the coursework's AI rule and your own rule.
- **Learn it by hand first, then code it** the way the coursework will.
- **Only use tools from the course materials:** `word_tokenize`, the English stop words, `pos_tag` + `WordNetLemmatizer` (Lab 0), `CountVectorizer` + `TfidfTransformer` (Lab 1, 4.1 and 4.2), cosine with scipy or numpy (Lab 1, 6.1), the `while True` input loop and file handling (Lab 0), and the string methods in Lab 0 Table 2.
- **Debugging:** ask "is this right?" and you get a Yes or No. With a No, you get one test in `debug_test.py` that prints `expected:` and `got:`. Hints only come when you say "I'm stuck".
- **Comment your code as you go.** "Presence of comments to explain the logic" is a marking criterion.
- **Keep a short log of what you used AI for.** The report needs an AI statement.

---

## Time

Going by Lab 1, this will probably take you **15 to 25 hours**. You have 7 days, so that's **2 to 4 hours a day**. If you fall behind, cut from Step 7 (polish), never from Steps 3 to 6.

| Day | Steps |
|---|---|
| Mon 9 | Step 0 and Step 1 |
| Tue 10 | Step 2 and start Step 3 |
| Wed 11 | Finish Step 3 |
| Thu 12 | Step 4 |
| Fri 13 | Step 5 |
| Sat 14 | Step 6 |
| Sun 15 | Step 7 and buffer |
| Mon 16 | Demo |

---

## Step 0. Setup (30 minutes)

> **Why:** the QA tick needs the real dataset, and you can't build Step 3 properly without it.

- [ ] Download the **QA dataset from Moodle**. Lecture 7 calls it "the QA dataset from Lab 2" and Lecture 13 says "from lab 3", but neither lab sheet contains it, so look in the Moodle sections for Labs 2 and 3. It isn't in the project files yet. Upload it here too, so I can see its format.
- [ ] Open it and note: what format is it (CSV? something else?), what are the columns, and how many question–answer pairs are there? Is "What are stocks and bonds" (or something close) in it?
- [ ] Make a new folder for the chatbot, with `chatbot.py`, a `data/` folder for the dataset, and `debug_test.py`.

---

## Step 1. Finish Lab 1 prep B6 and B7 (2 to 3 hours)

> **Why:** B6 stops the most common chatbot bug (fitting on the query). B7's threshold is how your bot will say "I don't know" instead of giving a wrong answer, and you need it in Steps 3 and 4.

- [ ] **B6:** fit on your 5 documents, then `transform` a query. Then `fit_transform` the query on a fresh vectorizer. Compare the shapes. Write one sentence on why only the first one works.
- [ ] **B7:** add a threshold to your search loop. Below it, print a fallback message instead of results. Try `pizza recipe`, then try a few thresholds (0.05, 0.1, 0.3) on queries where you know the right answer.

---

## Step 2. By hand: put the test prompts through your preprocessing (30 to 45 minutes)

> **Why:** your intent matching will only be as good as what your preprocessing leaves behind. Finding the problem on paper is much faster than finding it in the debugger.

Do this on paper, or run only your `preprocess` function, without any matching:

- [ ] For each of the five test prompts, write down what your Lab 1 `preprocess` turns it into.
- [ ] Do the same for these: "my name is Hissan", "call me Hissan", "what's my name", "what do you do", "how's it going", "help", "I'm not good".
- [ ] Look at your results and answer:
  1. Which prompts come out **empty**? What would cosine similarity do with an empty vector?
  2. Which two prompts that mean **different** things come out looking almost the **same**?
  3. What does that tell you about using the **same** preprocessing for intent matching as for question answering? (Lab 1 section 8 has a paragraph on stop words in QA that helps.)
  4. What happens to "not" in "I'm not good"? Lecture 13 ("Handling negation") shows a bot replying "Great to hear!" to "Not very good". Could yours do the same?
- [ ] Write down the preprocessing you'll use for intent matching, and one sentence on why. This sentence goes straight into your report.

---

## Step 3. Question answering (Lab 1 Task 8) (4 to 6 hours)

> **Why:** this is the QA tick, and it reuses your Lab 1 search engine almost unchanged. The only real difference is that you search the **questions** and reply with the matching **answer**.

Do Lab 1 **Task 8**, first part:

- [ ] Write 10 question–answer pairs of your own (Task 8 says "about the module, or any subject you know well").
- [ ] Index the **questions** (your Lab 1 code, with the questions as the documents).
- [ ] For a user's question, find the closest stored question and reply with **its answer**. Also show the matched question, as Task 8 asks, so the user can see why they got that answer.
- [ ] Add your B7 threshold: if the best score is too low, say you don't know.
- [ ] Swap your 10 pairs for the **QA dataset** from Step 0. Load it from the file in `data/`, never paste it into the code. That's how they check it isn't hard-coded.
- [ ] Test: "What are stocks and bonds" gives the right answer from the dataset.

*Optional, after the checkpoint:* the rest of Task 8 (two possible answers, threshold testing table). That's great evaluation material for your report.

---

## Step 4. Intent matching (3 to 5 hours)

> **Why:** this is the "brain" that decides which part of the bot answers. The checkpoint asks for **similarity-based** intent matching, so it's the same engine again: compare the user's input with example phrases and pick the best match.

- [ ] Decide your intents. At minimum: **greeting**, **identity** (telling the bot your name), **ask name** ("what is my name"), **small talk**, **discoverability**, **question** (anything else goes to QA).
- [ ] For each intent, write **5 to 10 example phrases** in a data structure (or a file). Lecture 13 calls these **utterances**: different ways a user might say the same intent. More varied examples = better matching.
- [ ] Build a **separate** vectorizer for intent matching, fitted on all the example phrases, using the preprocessing you chose in Step 2.
- [ ] For a user input: compare it with every example phrase, find the best match, and return **which intent** it belongs to (not the phrase itself).
- [ ] Decide what happens when nothing matches well. Hint from the slides: what should a question that isn't small talk or identity be sent to?
- [ ] Optional, but good: Lecture 11's **three-tiered confidence**. A high score means act; a middle score means check ("Did you mean …?"); a low score means say you didn't understand. Your similarity score *is* the confidence.
- [ ] Test all five prompts, plus the extra ones from Step 2. Print the matched intent and the score while you're testing.

Think about (this is for your report): why separate vectorizers for intents and for QA? Why might a threshold for intents be different from the one for QA?

---

## Step 5. The handlers (3 to 4 hours)

> **Why:** intent matching only picks a function. These are the functions it picks, and each one is a tick.

Write one function per intent:

- [ ] **Greeting:** greet the user, and ask their name if you don't know it yet. If you already know it (saved in the file), welcome them back by name. Lecture 13 gives "Welcome back" and time-of-day greetings ("Good morning") as personalisation examples.
- [ ] **Identity:** pull the name out of "my name is X" / "call me X". You can do this with Lab 0 Table 2 string methods. Store it in a variable (and a file if you want it to survive restarts, like your Lab 0 Ex 11). Watch out for the problems we found in your Ex 11: empty names, and the name ending up in several variables.
- [ ] **Ask name:** answer with their name, or say you don't know it yet and ask.
- [ ] **Small talk:** a few sensible replies to "how are you" and similar. Fixed replies are fine here. Only QA has to come from the dataset. Use **conversational markers** (Lecture 11): acknowledgements ("Got it", "Thanks"), positive feedback ("Nice to hear that") and greetings.
- [ ] **Discoverability:** list what your bot can do, in plain words, with an example of each. Lecture 11 treats **"help"** as a "universal": a command the user can always type. Make "help" trigger this too.
- [ ] **QA:** your Step 3 code.
- [ ] Use the user's name in a few replies (that's "uses it" in the identity tick).

---

## Step 6. Put it together (2 to 3 hours)

> **Why:** the "working demo" tick. Everything has to run in one loop without crashing.

- [ ] One main loop (Lab 0 section 6): read input, match the intent, call the handler, print the reply, exit on `exit`.
- [ ] **Error messages** (Lecture 11): don't blame the user, and say what you *do* understand. Not "Invalid input", but "Sorry, I didn't get that. You can ask me a question, tell me your name, or type help."
- [ ] The bot speaks first: a greeting that asks for the user's name.
- [ ] Run all five test prompts **in order**, then in a **different** order (e.g. "What is my name" before you've given it).
- [ ] Try to break it: empty input, only spaces, only punctuation, a very long sentence, random words. It should never crash.

---

## Step 7. Before the lab (1 to 2 hours)

> **Why:** the TA will read your code and may ask you how it works. Being able to explain it is also what the exam and report test.

- [ ] Comments on every function and every non-obvious line.
- [ ] Remove dead code and debug prints (keep `debug_test.py` separate).
- [ ] Practise the demo once, out loud, with the five prompts.
- [ ] Be ready to answer: How does your intent matching work? Where is the QA data loaded? What happens below the threshold? Why did you choose that preprocessing? Which design principles (Lecture 11) does it already show?
- [ ] Write down the feedback you get on the day. It tells you what to fix before the real submission.
