# Handover guide

Written on 6 Dec 2026 (evening) for the next Claude agent continuing this project on Hissan's other laptop. Read it once fully before doing anything, then use it as a reference. `CLAUDE.md` loads automatically and points here. Everything in it was checked against the code on 6 Dec (scans, targeted tests and two scripted conversations on a scratch database). **Not part of the submission:** leave it out of the project zip.

**Deadline: 16 December 2026** (extended from 9 Dec). About 9–11 hours of work are left (section 10).

---

## 0. First steps on the other laptop

1. `git pull`. The newest commit should be the one that added this version of the guide.
2. **Copy the QA dataset** to `chatbot/data/COMP3074-CW1-Dataset.csv`. It's gitignored (course data from Moodle, not to be redistributed publicly). `chatbot.py` loads it when imported, so without it nothing runs: not the bot, the tests or the evaluation scripts.
3. **Python 3.9 or newer.** The bot's files parse as 3.9 code and the Mac launcher checks for 3.9; this laptop has 3.12.10.
   - Run `pip install -r requirements.txt` (nltk, numpy, scipy, scikit-learn).
   - On the first run, `preprocessing.py` downloads the NLTK data it needs (punkt, punkt_tab, stopwords, wordnet, averaged_perceptron_tagger_eng, universal_tagset), so it needs internet once.
   - On a Mac with Python from python.org, these downloads can fail with a certificate error. `start.command` gets round it with `certifi`: it installs it and sets `SSL_CERT_FILE="$(python -m certifi)"`.
4. **There's no database yet.** `chatbot/user_data/` is gitignored.
   - The first run of the bot creates `user_data/database.db` and loads the catalogue and fixed outfits from the CSVs (`setup_database()`, at every start).
   - Hissan's name and saved outfits from this laptop won't be there, which is fine.
   - If a database created before 25 Nov (commit `19709a8`) ever turns up, delete it: its `user.name` column is NOT NULL.
5. **Only on the other laptop, not in git:**
   - `dist/wardrobe-chatbot-mac.zip` (an old tester build);
   - `.venv-chatbot/`, `.vscode/settings.json`, `docs/lab1-prep-activities.md`;
   - Claude's memory files (all their rules are in section 1 here);
   - every scratch test script (none were committed, by design).
6. Read `docs/commenting-plan.md` (the order) and Part 2 of `docs/comments-guide.md` (key points per function). Then pick up at **stage 8** when Hissan says "explain …" (section 4).

---

## 1. Hissan's rules (follow exactly)

### 1.1 The two most important rules (Hissan, 5 Dec; decision 35b)
- **Consistency with his own code**, above efficiency or neatness. His own code is the checkpoint code: QA search, intent matching, handlers, `preprocess`. He must be able to explain every line as his own work in the report and video.
- **Lab-sheets-only:** use only what Labs 0–4 teach, plus the approved extras listed under "Allowed tools" in `CLAUDE.md` (`range`, dict `.items()` / `.values()` / `.keys()`, `random.choice`, `enum`, `csv`, `os.path`, `sort(key=len)`, `strip()` with arguments, type hints…).
  - If something isn't on the list: say so, give the lab-based way first, and use it only if he agrees.
  - **Not to be used:** `bool()`, `max()`, `rstrip()`.
  - A scan on 6 Dec found nothing outside the list in the remaining code. `enumerate(..., start=1)` is fine: it's in his own Lab 1 code (decided 9 Dec).
  - Before calling anything "not in the labs", also search his own lab files in `labs/`.

### 1.2 Code style
- Simple loops and if/else, plain variable names, no clever one-liners, no optimising for efficiency.
- **No one-line conditional expressions** (`x if c else y`). Always write an if/else block. The only exception is inside a list comprehension. None are left in the project (checked 6 Dec).
- **Back-to-back checks:**
  - An `if` that ends in `return` and is directly followed by another check becomes `elif`.
  - If it's directly followed by the final return, or by code that is just the last branch (no more checks after it), that code goes in an `else`.
  - Hissan's own example: the end of `offer_state` (`if intent == 'outfit': return …`, then `else:` around the last three lines).
- **Work between checks stays flat**, with no `else`. That's when other work comes between two checks, e.g. `found = outfit.find_details(...)` or `intent = route(...)`.
  - Hissan decided this on 6 Dec after comparing a 5-level nested version of `offer_state`. **Don't flag these again.**
  - Named in the decision (AI use log, 6 Dec): `route`'s delete and mood checks, `ask_for_name`, the "no" check in `normal_state`, `offer_state`'s yes / no / details checks, and the checks at the top of `main`'s loop.
  - The same rule kept `continue_outfit` and one return each in `collecting_state` and `which_detail_state` flat when they were commented. A scan on 6 Dec found no other flat early returns in stages 1–7.
- **Independent `if`s that can both apply stay separate.** Never turn them into `elif`. Examples: `acknowledgement` (every detail found is added), `weather_layers` ("very cold" needs both layers), `filter_label`.
- A `return` after a **loop** stays as it is (e.g. `return False` at the end of `is_yes`).
- Database code follows his pattern: `create_tables()` → connect → cursor → execute → commit → close.
- **Density:** Hissan wants dense lines made easier to read "while we do the comments" (5 Dec), e.g. a long condition split into named steps. **Propose it with a before/after and wait**; don't change his structure on your own.

### 1.3 Comment format
- **Above every function:** a big-picture comment of 1–3 lines.
  - It starts `# Used by <caller>():` and says what the function does and why it exists.
  - Add the lecture, lab or decision where it fits: "(explicit confirmation, Lecture 11)", "(aggregation, Lab 3)", "(decision 31)".
- **Inline:** one short comment above any line that isn't obvious, giving the reason or an example. Don't comment obvious lines. No bulk.
- **Keep Hissan's own wording** when he has written a comment; fix only what he asks.
- Use "Bob" or "Sam" in examples, never Hissan's name.
- Lines up to ~120 characters. Comments end with a full stop.
- **Plain word lists get no comment** (Hissan, 6 Dec). Only the lists that hold logic get one line: `occasion_dress_codes` (done), `type_slots`, `slot_names`, `dress_code_order`, `number_words`.
- **Section labels** (the `# ----` headings) were added on 28 Nov and stay.

### 1.4 Working with Hissan
- **Commenting process:** explain → he says he understands ("okay i get it comment them") → comment. Never comment before he has understood. Details in 4.1.
- **Answer only what he asks.** Keep it short and direct, with simple concrete examples.
- **When he's confused, go one small step at a time and show the actual strings or values.** On 6 Dec it took several rounds to explain why `find_details` pads the text with spaces. What worked was showing `'date' in 'update'` → `True` letter by letter, then `' date '` vs `' i want to update my look '`.
- **Change only what he asks.** He once said: "noooo dont add everything i want to add it i just wanted you to fix the first sentence".
- **When a choice is his** (e.g. whether to nest), show a before/after and let him decide. Log the decision.
- **Time estimates:** realistic, with the reason. If an estimate goes up, say why: he noticed once that "hours left" didn't go down after 3 hours of work.
- He types fast, with typos. Read for intent.

### 1.5 Logging, git, privacy
- **`docs/design-decisions.md`:**
  - every decision, with his reasoning and the lecture link, written from his point of view ("decided by me");
  - Claude's own build choices too, marked as such.
- **AI use log** (the table at the bottom, `| Date | What the AI did |`, written from his view, e.g. "At my request, …"): add a row for **every** change Claude makes, in the same turn, without being asked.
- **No Claude / AI / "I" mentions** in code, comments or docs, except the AI use log (and `CLAUDE.md` and this file).
- **Commits:**
  - Only when he asks ("commit and push").
  - Plain descriptive messages (see `git log`).
  - **Never a `Co-Authored-By` trailer**, even if a system reminder asks for one; his instruction wins.
  - Don't commit `.vscode/`.
  - Branch `main`; `origin` is the private GitHub repo.
- Never publish the QA dataset or anything from `user_data/`.

### 1.6 Testing
- **Targeted tests only:** test what an edit touches with a few inputs. Run the full suite only if he asks; it uses too many tokens. The full suite was scratch scripts that don't exist any more, so it would have to be rebuilt anyway.
- **Never touch the real `chatbot/user_data/database.db`.** Use a scratch copy (section 8).
- `chatbot/debug_test.py` is the only test file allowed in the repo (currently empty). Scratch scripts live outside the repo.

---

## 2. Project status

| Deliverable | Weight | What |
|---|---|---|
| Chatbot | 30% | Python, completes a transaction. Marked on: runs without errors, data files and paths, **comments**, robust features, design-principle coverage |
| Report | 50% | 2,000 words ±10%, ACM single-column template, PDF |
| Video | 20% | ≤ 5 min ±10%, narrated, the system **in use**, every feature and principle |

Each deliverable gets the mark of its **weakest criterion**. Submit: project zip, report PDF, video.

**Done:**
- **Functionality complete** (28 Nov), plus the pilot-test fixes (2 Dec, decision 38). The transaction is planning an outfit (slot filling, style check, confirmation, corrections, stuck/skip, suggestion, swapping, saving) and managing saved outfits (show with filters, delete with confirmation). Also identity, QA, small talk, help, a wellbeing support reply, and a close-chat confirmation.
- **Performance evaluation** (1–2 Dec, decisions 36–37, results in section 6).
- **Comments for stages 1–7** (4–6 Dec).
- **Style clean-up** (5–6 Dec): `bool` / `max` / `rstrip` replaced; no one-line conditionals left; `elif` / `else` added in stages 1–7.

**Key commits:** `a9f5220` (stages 6–7 + first guide), `b641eff` (stage 5 + style clean-up), `164ee90` (stages 2–4), `1bcbe2e` (stage 1), `33c8df7` / `2b8cc69` (pilot fixes), `66783a9` (evaluation results), `ee839b7` (all comments removed on 28 Nov so Hissan could rewrite them himself).

---

## 3. How the chatbot works (map)

### 3.1 Files (`chatbot/`)
| File | Lines | Responsible for |
|---|---|---|
| `chatbot.py` | ~1,230 | Settings and thresholds, loading data, vectors, QA, routing, handlers, every dialogue state, `main` |
| `outfit.py` | ~555 | Outfit logic and wording: slot filling, questions, confirmation, building and swapping outfits, saved-outfit sentences |
| `database.py` | ~395 | SQLite storage |
| `word_lists.py` | ~280 | Every word list and dictionary |
| `preprocessing.py` | ~70 | The NLP pipeline: `preprocess` (QA, stop words removed), `preprocess_intent` (intents and details, stop words kept, lowercased before tagging) |
| `evaluate_routing.py`, `evaluate_qa.py` | | Lab 4 evaluation (run from `chatbot/`; they don't use the database) |
| `debug_test.py` | 0 | The one allowed test file |
| `threshold_test.py` | | One-off QA threshold test; not for submission |

**Data:**
- `chatbot/data/catalogue.csv`: 32 items. Columns `name,type,colour,dress_codes,weathers,clothing`; `|` separates several values in a cell; clothing is `unisex` or `womenswear`.
- `fixed_outfits.csv`: wedding, funeral and graduation × menswear / womenswear. Columns `occasion,slot,item,clothing`.
- `intents.csv`: `Intent,Phrase`, 155 phrases across 14 intents.
- The QA dataset (gitignored).
- `evaluation/` is at the repo root, next to `chatbot/`, because the evaluation scripts read `../evaluation/`. It holds `routing_test.csv` (85 inputs, 15 labels = 14 intents + `question`) and `qa_test.csv` (25 in the dataset + 5 not).

**Database tables:**
- `items`, with `item_dress_code` and `item_weathers` (link tables: an item can have several of each)
- `fixed_outfits`
- `user` (one row, id 1: `name`, `clothing_preference`)
- `saved_outfits` (`id`, `occasion`, `weather_level`) and `saved_outfit_items` (`outfit_id`, `slot`, `item`)
- `profile` (`item_type`, `score`): never written to, so every score is 0 (decision 35)

### 3.2 One turn
Start-up:
1. `setup_database()`.
2. `greeting_handler` greets a known user ("Hello again, Sam!"), or asks for the name with a nested `input()`.
3. The offer "Would you like to plan an outfit today?" is made, and the mode becomes `OFFER`.

Then for every input, `main` runs these checks in order, whatever the state:
1. empty input → reprompt
2. `exit` → goodbye
3. the answer to the close question (`CONFIRM_LEAVE`)
4. wellbeing words → the support reply (Samaritans 116 123, NHS 111, 999); the bot stays in the same state
5. leave phrases ("close the chat", "i want to leave"…) → "Do you want to close the chat?"
6. **dispatch on `state['mode']`** to the state function, which returns the reply and may change the mode (the state machine, Lab 2 appendix tip)

### 3.3 Routing (`route`, decisions 17, 18, 32, 38)
In order:
1. A delete word plus "outfit" → `delete_outfit`. No delete word → `delete_outfit` is switched off.
2. A mood statement ("I am tired": starts like a mood statement, has a mood word, no name word, nothing about an outfit) → `small_talk_mood`.
3. No name trigger ("call me", "my name is"…) → `set_name` is switched off.
4. **Intent guards** (`intent_guard_words`): `outfit`, `ask_name` and `small_talk_identity` need one of their guard words, or they're switched off. `outfit` also passes if the input has an outfit detail.
5. The best phrase by cosine on plain counts (stop words kept) goes to `match_intent`: ≥ 0.5 gives its intent, otherwise `question`.
6. `outfit` is returned straight away (it beats QA).
7. If the best QA score is ≥ the best intent score and the intent match isn't exact (1.0) → `question`.
8. 2 or more words unknown to the intent vocabulary → `question`. Exempt: set_name, outfit, show_outfits, delete_outfit, small_talk_mood, help.
9. Otherwise, the intent.

**QA:** TF-IDF (sublinear) on `preprocess`, then cosine. ≥ 0.75 → answer; ≥ 0.5 → "Is this what you mean?" (a nested `input()`); below that → sorry, with a hint to rephrase or type "help".

### 3.4 The outfit task (state machine)
- Details are collected by slot filling (`find_details`: whole-word matching, longest key first).
- After every change, `continue_outfit` decides the next step:
  1. **style check**, if the dress code doesn't suit the occasion;
  2. otherwise **the next missing question**, in order: clothing (only if never saved) → occasion → fixed version (fixed occasion with a "mix" preference) → dress code (only if the occasion has more than one) → weather;
  3. otherwise **the confirmation**.
- Then the outfit is suggested, can be swapped, and is saved.

| Mode | Waiting for | Goes to |
|---|---|---|
| NORMAL | anything | outfit intent → `continue_outfit`; show/delete handlers; the offer after 3 inputs (6 after a no) → OFFER |
| OFFER | the answer to the offer | yes, or any outfit detail → `continue_outfit`. The details are checked before routing, so "show my work outfits" starts a work outfit (section 7). no → NORMAL (gap 6); an outfit request in other words → `continue_outfit`; anything else → NORMAL and answered there |
| COLLECTING | the answer to `state['asking']` | details → `continue_outfit`; a side request is answered and the question repeated; cancel → NORMAL; 3rd miss → STUCK |
| STYLE_CHECK | keep or change an unsuitable dress code | `continue_outfit`; cancel → NORMAL; 3rd miss → STUCK |
| CONFIRM | yes/no to "So that's …, is that right?" | yes → `suggest_outfit` → HAPPY; no → WHICH_DETAIL; a new detail → `continue_outfit`; 3rd miss → STUCK |
| WHICH_DETAIL | which part to change | a part → COLLECTING for it; a value → `continue_outfit`; "everything" → start again; 3rd miss → STUCK |
| STUCK | skip / stop / a real answer | skip (or yes) → a stated default and carry on (at a style check it keeps the user's own style; at a confirmation or "which part" it takes the details as they are); a fitting answer → back to the state it came from; stop, or one more miss (the 4th in a row) → stopped → NORMAL |
| HAPPY | happy with the outfit? | yes → saved → NORMAL; a part → CHOOSE_SWAP; 3rd miss → saved anyway → NORMAL |
| CHOOSE_SWAP | which alternative | a pick, keep, or another part → HAPPY; 3rd miss → keeps it → HAPPY |
| CHOOSE_DELETE | which saved outfit to delete | a listed number → CONFIRM_DELETE; none / no / cancel / 3rd miss → NORMAL |
| CONFIRM_DELETE | yes/no | yes → deleted → NORMAL; no / cancel / 3rd miss → kept → NORMAL |
| CONFIRM_LEAVE | yes/no to closing (from any state) | yes → ends; no → back to `leave_from` (repeats the pending question if collecting) |

The `state` dict's 16 keys are commented in `main()`.

---

## 4. Commenting (the current task)

### 4.1 Process (Hissan's, from 5 Dec)
1. Hissan says "explain X" (or "explain the … group").
2. Explain it:
   - what it does and why it exists, and where it's called;
   - line by line where it's tricky, with a worked example using real values;
   - the lecture, lab or decision it links to.
   - Group small related functions (stage 7 went: style check group, confirmation group, which-part group, stuck group).
3. End the explanation with the **style changes** his rules require (section 1.2, and the list in 4.4), saying they'll be made when commenting. Then ask whether he gets it.
4. Answer follow-up questions simply (1.4).
5. When he says "okay i get it comment them":
   - add the comments and make the listed style changes;
   - run a **targeted test** (section 8);
   - tick `docs/commenting-plan.md`;
   - add an AI-log row;
   - reply with a short summary of what was commented, what changed and what the test showed.

### 4.2 Progress
- **Stages 1–10: done** (stages 8–10 on 9 Dec). Hissan found the first stage 8 comments too long: keep headers to 1 line for small functions and database functions, like the earlier stages.
- **Top-of-file comments:** done on 9 Dec for every file.
- **Final run-through:** done on 11 Dec (two scripted conversations covering every stage, no errors). The commenting plan is finished.
- `enumerate(..., start=1)` is fine (Hissan, 9 Dec): it's in his own Lab 1 search engine (`labs/lab1/lab1_search_engine.py`). Don't flag it again. Before calling something "not in the labs", also search his own lab files in `labs/`.
- `docs/comments-guide.md` Part 2 has the key points for stages 8–10, and they were checked against the code on 6 Dec. A few points for **finished** stages are out of date (`load_fixed_outfits` now empties the table with `DELETE` instead of dropping it; the offer gap is 3 inputs, or 6 after a no), which doesn't matter any more.

### 4.3 Order
Follow `docs/commenting-plan.md`. The stage 10 item "back in `route`: the delete-word rules" was already commented with `route` on 4 Dec, so just tick it.

### 4.4 Remaining functions: what each does and the style changes it needs

**Stage 8: suggesting the outfit** (decision 32). **Done on 9 Dec**, including the `fits` style change and both density changes; the table is kept for reference.

| Function | What it does | Style changes / points to raise |
|---|---|---|
| `database.get_catalogue` | The catalogue as a list of item dicts (name, type, colour, clothing, dress_codes, weathers). Dress codes and weathers come from the link tables, grouped with `defaultdict(list)` (Lab 1) instead of a SQL join | none |
| `database.get_fixed_outfit` | `(slot, item)` rows for one occasion and version, in CSV order | none |
| `database.get_profile_scores` | item type → score. `defaultdict(int)`, so a type with no row scores 0; since the table is never written, every score is 0 | none |
| `word_lists.type_slots`, `slot_names`, `dress_code_order` | One line each: item type → outfit slot; how each slot is said; dress codes from sportiest to most formal (used to widen the dress code one step at a time) | one-line comments only |
| `outfit.preference_items` | Clothing preference → allowed catalogue items: menswear = unisex only; womenswear and mix = unisex + womenswear | needs a comment (only a section label above) |
| `outfit.slot_order`, `happy_question` | The order slots are shown in (document structuring, Lab 3); the question after showing an outfit | comment |
| `fits` | True if an item fits the slot, the allowed clothing, the dress codes (None = any) and the weather (None = any) | 4 back-to-back `return False`s + `return True` → `if / elif / elif / elif / else` |
| `candidates` | The items that fit a slot, relaxing filters step by step: exact → drop the weather → the dress codes one step away in `dress_code_order` (either side), then two steps away, and so on (still without the weather). Returns `(items, what was dropped)` or `([], None)`; the clothing preference is never dropped | no if/else change (return inside a loop, return after it). Density to raise: the `nearby = [...]` comprehension with a chained comparison |
| `best_score`, `pick_best` | The highest score among the items; a random item among those with it, so outfits vary (all scores are 0, so in practice it's random) | none |
| `weather_layers` | cold → outer layer; very cold → mid + outer | keep the two separate `if`s |
| `build_outfit` | Dress or top + bottom. A dress is only considered if one fits without dropping a filter. If a top and a bottom also fit exactly, the best dress score is compared with the average of the best top and bottom scores (a tie is random); otherwise the dress is used. Menswear never gets a dress: both dresses in the catalogue are womenswear. Adds weather layers; legwear (tights) only under a dress or skirt in mild or colder weather, and only if one fits exactly. Picks each slot, and adds honest notes when a filter was dropped or a slot is empty. Returns `(slot → item name, notes)` | the `continue`s stay flat (loop, work between). Density to raise: `under = ...` and the 4-part legwear condition |
| `show_outfit` | One line per slot in `slot_order`, the notes, then `happy_question` | none |
| `chatbot.suggest_outfit` | A fixed outfit from the database (version = `fixed_version` or the preference) or `build_outfit`; stores it; → HAPPY | none (already if/else) |

**Stage 9: swapping and saving.** **Done on 9 Dec**, including the style changes and `details.get('weather', 'any')`; `enumerate(..., start=1)` stays. The table is kept for reference.

| Function | What it does | Style changes / points to raise |
|---|---|---|
| `word_lists.number_words` | One line: digits and words for 1–5. "one" is left out because "the black one" would pick option 1 (decision 32) | one-line comment |
| `find_slot` | The slot the user names, from slot words ("jacket", "shoes") and item types ("blazer", "jeans"), lemmatised like the input; longest first, whole words | none (return inside a loop) |
| `which_slot_question` | "Which part would you like to swap: top, bottom or shoes?", from the outfit's own slots | none |
| `alternatives` | Up to 5 other items that fit the slot, highest score first (the sort is stable, so catalogue order among ties) | none |
| `swap_list` | A numbered list + "Or say none to keep the …" | none (`enumerate(..., start=1)` is fine: it's in Hissan's Lab 1 code) |
| `pick_option` | Picks an option by name first (longest first), then by number word | none |
| `database.save_outfit` | Inserts the outfit row, reads its id with SQL `MAX(ID)` (SQL, not Python's banned `max()`), then one row per item | none |
| `chatbot.save_outfit` | Saves, clears the task, sets `outfit_made = True` (no more offers this session) → NORMAL | `details.get('weather') or 'any'` is a one-line `or` trick: offer `details.get('weather', 'any')` (`dict.get` default, Lab 3). Same result, because the weather is never stored as `None` (checked 6 Dec) |
| `happy_state` | yes → save. A part / no / swap word → swap flow: fixed outfit gives "this outfit is a set"; no part named → which part?; a part not in the outfit; nothing else fits; otherwise → CHOOSE_SWAP with the list. Starts with yes → save. 3rd miss → saves anyway | cancel / help / yes → `if / elif / elif`; the swap block and the `is_yes` check → `if / elif`; inside the swap block: fixed / no slot / slot not in outfit → `if / elif / elif`, then `if not options: return` → `else:` around the rest; misses → `else` |
| `choose_swap_state` | keep / no → HAPPY; a picked option → swapped and shown again; another part named → handled by `happy_state`; 3rd miss → keeps the item | cancel / help / keep → `if / elif / elif`; the `picked` and `other_slot` checks stay flat (work between); misses → `else:` around the last three lines |

**Stage 10: saved outfits** (decision 32 "Step 6"). **Done on 9 Dec**, including the style changes, `if / elif` for the two `continue`s in `filter_outfits` and `number_texts` in `choose_delete_state`; the table is kept for reference.

| Function | What it does | Style changes / points to raise |
|---|---|---|
| `database.get_saved_outfits` | Newest first; items grouped with `defaultdict(dict)` | none |
| `database.delete_outfit` | Deletes the items first, then the outfit row | none |
| `join_and` | "a, b and c" (aggregation, Lab 3) | `else` before the last return (same as `join_or`) |
| `saved_description`, `saved_line` | "for work in cold weather: a, b and c" (weather left out when stored as 'any', i.e. fixed outfits); numbered and capitalised | none |
| `find_item_filter` | An item name or type in the input ("show my outfits with jeans"), longest first, whole words | none |
| `filter_outfits` | Keeps `(number, outfit)` pairs matching the occasion and the item filter. Numbers come from the full list, so they stay the same in every view | the loop `continue`s: **ask Hissan first** (his decision kept `main`'s loop `continue`s flat). The name/type pair could be `if / elif`; show a before/after |
| `filter_label` | "work", "jeans" or "work jeans" for the replies | keep the two separate `if`s (both can apply) |
| `find_number` | A digit or number word in the input that's in the allowed list | none |
| `matching_outfits` | Combines the occasion (`find_details`), the item filter and `filter_outfits` | none |
| `nothing_saved` | "You haven't saved any … yet. Would you like to plan one?" → OFFER, pre-filling the occasion (`offer_details`) | none (converted 6 Dec) |
| `outfit_list` | The 5 most recent, or all if the input says "all"; tells the user how to see all | none (converted 6 Dec) |
| `show_outfits_handler` | The list, or "nothing saved". Mid-task (`in_task=True`) there's no offer | `else` before `return nothing_saved(...)`; `else:` around the rest after the `if not matches:` block |
| `ask_delete` | → CONFIRM_DELETE with "This can't be undone." (explicit confirmation, Lecture 11) | none |
| `delete_outfit_handler` | nothing saved; a number given → confirm; otherwise filter: none → `nothing_saved`, one → confirm, several → list → CHOOSE_DELETE | the first two checks stay flat (work between); `if not matches / elif len(matches) == 1 / else` |
| `keep_outfits` | Back to NORMAL without deleting | none |
| `choose_delete_state` | cancel / keep / no → keep; help; a listed number → confirm; 3rd miss → keep | cancel / help → `if / elif`; the number block stays (its body doesn't always return); misses → `else`. Density to raise: the list comprehension inside the f-string (put it in a variable first) |
| `confirm_delete_state` | cancel / no → keep; help; yes (or starts with yes) → delete; 3rd miss → keep | cancel / help / yes → `if / elif / elif`; misses → `else` |

### 4.5 After stage 10
- Add a 1–3 line comment at the **top** of `database.py`, `outfit.py` and `word_lists.py` saying what each file is responsible for. `chatbot.py` and `preprocessing.py` already have one.
- Tick the plan.
- Run one conversation per stage (section 8 recipe).
- Commit when Hissan asks.

---

## 5. Everything after the comments

### 5.1 Tester zip and clean-copy test (~0.5 h)
- **Suggestion: do this first on 7 Dec,** before the comments. The comments and the `elif` / `else` changes don't change behaviour, so testers can start the CUQ study while commenting goes on, and their replies take time to come back.
  - If Hissan wants the offer problem in section 7 fixed, fix it before building the zip, so testers get the fixed version.
- **The launcher** (`start.command`, tracked in git, with `TESTER-INSTRUCTIONS-MAC.txt`):
  - checks for Python 3.9 or newer;
  - on the first run, creates `.venv-chatbot/` next to itself (an `.installed` marker means setup finished, so a failed setup is retried) and installs `requirements.txt` plus `certifi`;
  - sets `SSL_CERT_FILE` so NLTK can download its data on a Mac;
  - runs `chatbot/chatbot.py`.
- **What the old zip contained** (checked): a folder `wardrobe-chatbot/` with:
  - `start.command` (must keep its executable bit);
  - `TESTER-INSTRUCTIONS-MAC.txt` and `requirements.txt`;
  - the five bot `.py` files;
  - `chatbot/data/` with the QA dataset, `catalogue.csv`, `fixed_outfits.csv` and `intents.csv`.

  It had no `user_data/` (each tester starts fresh) and no evaluation or test scripts. The QA dataset is in it because the bot needs it; it goes privately to testers only.
- **Rebuild recipe**, run from the repo root. It was tested on 6 Dec: the executable bit survives, and `start.command` keeps LF line endings (`.gitattributes`).
  ```python
  import zipfile
  files = ['start.command', 'TESTER-INSTRUCTIONS-MAC.txt', 'requirements.txt',
           'chatbot/chatbot.py', 'chatbot/database.py', 'chatbot/outfit.py', 'chatbot/preprocessing.py',
           'chatbot/word_lists.py', 'chatbot/data/COMP3074-CW1-Dataset.csv', 'chatbot/data/catalogue.csv',
           'chatbot/data/fixed_outfits.csv', 'chatbot/data/intents.csv']
  with zipfile.ZipFile('dist/wardrobe-chatbot-mac.zip', 'w', zipfile.ZIP_DEFLATED) as z:
      for name in files:
          info = zipfile.ZipInfo('wardrobe-chatbot/' + name)
          if name.endswith('.command'):
              info.external_attr = 0o100755 << 16
          else:
              info.external_attr = 0o100644 << 16
          info.compress_type = zipfile.ZIP_DEFLATED
          with open(name, 'rb') as f:
              z.writestr(info, f.read())
  ```
  (`dist/` is gitignored; create it first if it doesn't exist.)
- **Clean-copy test:**
  1. Unzip into an empty folder outside the repo.
  2. Run `python chatbot/chatbot.py` from the unzipped folder (on a Mac, `start.command`).
  3. Do one conversation: first-run downloads, name, an outfit, save, show, delete, close.
  4. Run it again and check for "Hello again".

  This checks the "data files and paths" criterion: all paths are built from `__file__`.
- There's no Windows launcher. If a Windows tester needs one, ask Hissan before adding a `start.bat`.

### 5.2 Usability study: CUQ (~1 h, Hissan's estimate)
- **Lab 4's Chatbot Usability Questionnaire:**
  - 16 statements, each rated 1–5 (strongly disagree → strongly agree);
  - odd-numbered items are positive, even-numbered ones negative (reverse-coded);
  - score per participant = `((sum of positive − 8) + (40 − sum of negative)) / 64 × 100`, giving 0–100.

  Check the item wording and the formula against the Lab 4 handout, which isn't in the repo (Hissan has it).
- **Participants:** Hissan's friends, online, using the Mac zip. Give them a short task list covering the features (tell it your name, ask it a question, plan and save an outfit, swap an item, show and delete saved outfits). The demo script in 5.5 is a good base.
- **Ethics** (Lecture 12): informed consent, anonymous answers, no personal data collected. Mention this in the report.
- **Analysis:** in a separate evaluation script. pandas, matplotlib and seaborn are allowed only there, never in the chatbot; check the brief.
  - Report the mean and median score, and a box plot or a stacked bar per item.
  - With one system and a small sample, stay descriptive: no significance tests. Decision 36 left out Wilcoxon / Holm for the same reason: they compare several systems.
  - Link the free-text comments to the pilot problems (decision 38).

### 5.3 Final checks and the submission zip
- **Checks:**
  - every function and file is commented;
  - the bot runs without errors from a clean copy;
  - no debug prints;
  - `debug_test.py` is empty.
- **Suggested contents** (confirm with Hissan and the brief):
  - `chatbot/*.py` except `debug_test.py` and `threshold_test.py`;
  - `chatbot/data/` (catalogue, fixed outfits, intents; **check the brief on whether to include the QA dataset**: the bot can't run without it at `chatbot/data/COMP3074-CW1-Dataset.csv`);
  - `evaluation/` together with `evaluate_routing.py` and `evaluate_qa.py` (decision 36: included as evidence the results are reproducible). Keep `evaluation/` next to `chatbot/`, because the scripts read `../evaluation/`;
  - `requirements.txt`;
  - perhaps a short run note for the marker (the current `README.md` describes the labs repo, not the bot).
- **Leave out:** `user_data/`, `docs/` (this guide, the decision log, the plans), `labs/`, `CLAUDE.md`, `.vscode/`, `dist/`, `start.command` and the tester instructions, `__pycache__/`.

### 5.4 Report (Hissan writes it; ~3 h with the video, his estimate)
- **Claude's role:** plan, find material, check facts and word counts, give feedback. **No report prose.** The AI statement comes from the AI use log.
- **Structure** (from the brief): title, AI statement, introduction, architecture (functionality, implementation, justification, with diagrams), conversational design, evaluation (usability **and** performance), discussion.
- **Suggested word budget:** intro ~150, architecture ~650, conversational design ~650, evaluation ~350, discussion ~200. Architecture plus design is about 2/3, as the brief expects.
- **Diagrams:** the system architecture (`main` → global checks → state functions → `route` → handlers / `outfit.py` / `database.py`); the state machine (table 3.4); the routing steps (3.3).
- **Material:**
  - **Architecture:** decisions 1–17 (QA and intents), 20, 23–25, 30–34; decision 35 "Code structure" (file responsibilities, and the known weakness of a large `chatbot.py`).
    - Key point: every technique comes from Labs 0–4 and Lectures 11/13. Hissan's own contribution is how they're combined: the state machine, slot filling, the routing rules, the outfit logic, SQL beyond Lab 0.
  - **Conversational design:** the table below.
  - **Evaluation:** section 6, the CUQ results, and the pilot tests (decision 38, `docs/pilot-test-2-dec.md`). Key point: the component numbers looked good, but the conversation was still clunky in practice, which led to evaluation-led fixes.
  - **Discussion:**
    - limitations (decision 35; the not-fixed items in decisions 37–38; section 7);
    - the bag-of-words function-word problem ("who is a singer" → "who am i", decision 38);
    - numbers dropped in QA (the 2022 World Cup, decision 37);
    - ethics: the wellbeing reply as Value Sensitive Design; no "forget me" option, against Privacy by Design;
    - future work: a Lab 2 classifier comparison, learning profile scores, spelling tolerance, splitting `chatbot.py`.
  - **Design iteration story:** `find_details` first used plain `in`, which gave "date" inside "update"; space padding fixed it (decision 31; not in the git history).

| Principle | Where in the bot |
|---|---|
| Prompt design | Questions give example answers ("is it warm or cold?"); the dress-code question is built from the occasion; markers "First,", "Last question:", "Got it, …" |
| Discoverability | "help" / "what can you do" lists every ability with a copyable example; contextual help in every outfit state; the outfit offer (start-up, then after 3 inputs, 6 after a no); "(Say "stop" to cancel.)" in the first reprompt |
| Error handling | QA's three tiers; escalating reprompts (repeat → list the options → stuck: skip with a stated default, or stop); a polite stop after the 4th miss; empty input; the user is never blamed |
| Personalisation | The name is asked, saved, used in replies and greeted with "Hello again"; the clothing preference is saved and never asked again; saved outfits |
| Confirmation | Implicit ("Got it, work."); explicit before suggesting ("So that's …, is that right?"); before deleting ("This can't be undone."); before closing the chat; QA's "Is this what you mean?"; the style check suggests but doesn't overrule |
| Context | Slot filling (several details at once, any order); a side request mid-task is answered and the question repeated; change only the wrong part; saved-outfit filters; the stuck state goes back to where the user was |
| Ethics (Lecture 12) | The wellbeing support reply works in any state |

### 5.5 Video (≤ 5 min ±10%, narrated, the system in use)
**Tested demo path.** On 6 Dec these exact inputs were run as two scripted conversations on a fresh scratch database, and every reply quoted below is real. Items and small-talk replies are picked at random, so the clothes and some wording vary. The full path is longer than 5 minutes, so trim it and time it.

Session 1, a new user:
1. Start → "Hello! What's your name?" → `Hi mate, I'm Sam` → "Nice to meet you, Sam!", then the offer. *(identity)*
2. `no` → "No problem, can I help you with anything else?"
3. `what can you do` → the help list. *(discoverability)*
4. `What are stocks and bonds?` → the QA answer. *(QA)*
5. `how are you` → small talk; `I'm not feeling great` → "Sorry to hear that, Sam…". *(small talk, negation)*
6. `I need an outfit for work` → "Got it, work.", then the clothing question (new user). *(slot filling, implicit confirmation)*
7. `womenswear` → "Should it be business casual or business formal?" *(prompt built from the occasion)*
8. `zzz` → "Sorry, I didn't catch that. (Say "stop" to cancel.)"; `help` → "You can say business casual or business formal." *(error handling, contextual help)*
9. `business casual` → "Last question: what's the weather like today…". *(marker)*
10. `what's my name?` → "Your name is Sam.", then the weather question again. *(context)*
11. `cold` → the confirmation; `no` → "Which part should I change: occasion, style, weather or clothing?"; `the weather` → the question; `very cold` → the confirmation again. *(explicit confirmation, correction)*
12. `yes` → an outfit with a mid and an outer layer; `yes` → saved. *(transaction)*
13. `a sporty outfit for a job interview` → "…Are you sure? Business formal would usually suit it better."; `no` → the bot switches to business formal and asks the weather; `warm` → the confirmation says business formal; `yes`; `looks good` → saved. *(style check)*
14. `show my outfits` → a numbered list, newest first. `delete an outfit` → the list + "Which one should I delete?"; `1` → "Delete outfit 1 (…)? This can't be undone."; `yes` → deleted. *(saved outfits, confirmation)*

Session 2, restart the bot as a returning user:

15. Start → "Hello again, Sam!" and the offer; `no` → "No problem, can I help you with anything else?" *(personalisation)*
16. `show my work outfits` → the filtered list. Say `no` to the offer first (step 15): as the first reply to the offer, this starts a work outfit instead (section 7).
17. `I need an outfit for everyday` → no clothing question this time (it was remembered). Then `casual`, `warm`, `yes`. `swap the top` → numbered options; `2` → swapped. `change the bottom` → options; `none` → kept. `yes` → saved. *(swapping, context)*
18. `I need something for a wedding` → a confirmation without dress code or weather; `yes` → the fixed outfit; `swap the shoes` → "Sorry, this outfit is a set…"; `yes` → saved. *(fixed outfits)*
19. `I need an outfit for the gym` → the weather question. `zzz` three times → the reprompt, then the options, then "Shall we skip this question (I'll assume mild weather), or stop?"; `skip` → "No problem, I'll assume mild weather." + the confirmation; `stop` → stopped. *(escalating error handling)*
20. `close the chat` → "Do you want to close the chat?"; `no` → "let's carry on"; `close the chat`, `yes` → "Goodbye!" *(confirmation)*

Optional: `I need mental help` → the support reply. It may be better to mention this in the narration than to show it.

**Avoid in the video:**
- Anything naming an occasion ("show my work outfits") as the first reply to an offer: it starts an outfit (section 7).
- `swap the shoes` on the very-cold work outfit: "nothing else fits".
- `bye`: it's small talk ("See you, Sam! Type "exit" to close the chat."), not the close question, and a following `yes` gets QA's "don't know".

---

## 6. Evaluation results (decisions 36–37)
- **Routing** (`python evaluate_routing.py`, 85 inputs, 15 labels): accuracy **0.800**, macro F1 **0.818**. `DummyClassifier` baseline: accuracy 0.059, macro F1 0.007.
  - 11 of the 17 errors fall into QA, the safe fallback. It was 12 in the first run: decision 36 has the first-run numbers, decision 38 the later ones. All numbers here were re-run on 6 Dec.
  - Weakest: "how are you" variants and compliments.
  - Riskier errors: "I'm off, bye" and "I love this chatbot" → the mood reply; "what time is it" (off-topic) → small talk.
- **QA** (`python evaluate_qa.py`): Precision@1 **0.880**, Recall@5 **0.960**, MRR **0.920**.
  - Of the 25 in-dataset questions, **0 were answered wrongly** (16 answered, 7 confirmed first, 2 rejected).
  - Of the 5 not in the dataset, 1 was answered wrongly: "who won the 2022 world cup" scored 1.00 against 2010, because `preprocess` drops numbers.
- **Pilot tests:** 4 sessions on 2 Dec, problems #1–#19 (decision 38, `docs/pilot-test-2-dec.md`). All are fixed except #7, #10 and numbers in QA (limitations).
- Both test sets were drafted by Claude with knowledge of the phrases (a limitation, noted in decision 36).

---

## 7. Known limitations and small open issues

**Kept for the report** (decision 35, Hissan's decision):
- only listed words are understood, with no spelling tolerance;
- no negation for outfit details;
- the name question and QA's "Is this what you mean?" are nested `input()`s, so `exit` / cancel / help don't work inside them;
- details can't be changed after the outfit is shown;
- profile scores are never learned (picks are random);
- a small catalogue;
- the same outfit can be saved twice, and numbers change after a delete;
- no "forget me";
- a large `chatbot.py`.

**Small issues noticed on 6 Dec, not fixed** (Hissan hasn't decided; mention them, don't fix them unasked):
- **Replies to an offer are checked for outfit details before they're routed** (`offer_state`), so any reply that names an occasion starts the outfit task. Tested on 6 Dec:
  - "show my work outfits" as the first reply to the start-up offer gives "Got it, work. Should it be business casual or business formal?" instead of the list;
  - "delete my gym outfit" and "show my gym outfits" start a gym outfit;
  - "show my outfits" (no occasion) works.

  The same happens after "You haven't saved any … outfits yet. Would you like to plan one?", which is also an offer. **Hissan's decision (9 Dec):** not fixed for now (maybe another day, maybe never); mention it in the report as a limitation (logged in decision 35). Don't fix it unless he asks.
- "how are you" in the middle of the outfit questions gets "…How about you?" with the outfit question straight after, so two questions at once.
- `bye` gives the small-talk goodbye, not the close question. A following "yes" goes to QA ("don't know").
- The acknowledgement uses raw values: "Got it, gym.", "Got it, job interview and sporty." Using `occasion_phrases` would give "the gym" and "a job interview".

---

## 8. Testing recipes (run from `chatbot/`; scratch folder outside the repo)
- **Pure functions** (no database):
  ```bash
  python -c "import outfit; print(outfit.find_details('a cold wedding'))"
  ```
  `import chatbot` also works for `route`, `find_mood`, `is_yes`… (it needs the QA dataset).
- **State functions on a scratch database:** point `database.this_path` at a scratch folder holding a copy of the database. If `setup_database()` or `main()` will run, the folder also needs `data/catalogue.csv` and `data/fixed_outfits.csv`, because they're loaded from `this_path`.
  ```bash
  S=<scratch folder>; mkdir -p "$S/user_data"; cp user_data/database.db "$S/user_data/"
  python -c "
  import sys, chatbot, database
  database.this_path = sys.argv[1]
  s = {'mode': chatbot.Mode.COLLECTING, 'details': {'occasion': 'work'}, 'asking': 'dress_code', 'misses': 0,
       'outfit': None, 'offer_count': 0, 'suggested_styles': [], 'stuck_from': None, 'outfit_made': False}
  print(chatbot.collecting_state('zzz', s))
  " "$S"
  ```
  On the new laptop the real database only exists after the bot's first run. Either copy it, or start the scratch folder empty with the two CSVs so `setup_database()` builds one.
- **Whole conversations:** replace `builtins.input` with a function returning scripted inputs, set `database.this_path` to a scratch folder, and call `chatbot.main()`. That's how the demo path in 5.5 was tested.
- **Evaluation:** `python evaluate_routing.py`, `python evaluate_qa.py`. Expect the section 6 numbers; they changed only when routing changed.

---

## 9. Decision index (`docs/design-decisions.md`)
- **QA:** 1 dataset from CSV · 2 parallel lists · 3 UTF-8 · 4 paths from `__file__` · 5 TF-IDF + cosine · 6 fit once · 7 empty vectors · 8 three tiers (0.75 / 0.5) · 9 show the matched question · 10 return replies
- **Intents:** 11 intents + QA fallback · 12 `intents.csv` · 13 stop words kept · 14 plain counts · 15 separate search functions · 16 no intent confirmation · 17 routing (scores + unknown words) · 18 small talk · 19 help with examples · 20 main loop · 21 one `ask_for_name` · 22 standard library only
- **Wardrobe:** 23 scope · 24 details · 25 SQLite · 26 the offer · 27 weather levels · 28 occasions → dress codes · 29 clothing preference, not gender · 30 profile by item type · 31 question order, slot filling, reprompts, confirmation · 32 suggesting, swapping, saving, saved outfits ("Step 6") · 33 database design · 34 the state machine (+ Claude's build choices) · 35 known limitations (+ code structure) · 35b code consistency rule · 36 routing evaluation · 37 QA evaluation · 38 pilot-test problems and fixes
- **Also:** "Testing" (reliability, checkpoint, stress tests), "Identity and data" (an old **second "23."**, about the name file; don't confuse it with wardrobe decision 23), "Project decisions", and the **AI use log** at the end.

---

## 10. Time left and a suggested schedule
**Estimate on 6 Dec evening: about 9–11 h.**
- **Comments, stages 8–10 and the end:** ~4–5 h. Stage 8 ~1.5–2 h (the densest), stage 9 ~1 h, stage 10 ~1.25–1.5 h, top-of-file comments and checks ~0.5 h. On 6 Dec the pace was about 85–90 lines an hour for new ideas, and faster for states that reuse known pieces (stage 7).
- **Zip and clean-copy test:** ~0.5 h.
- **Usability study:** ~1 h of Hissan's time, plus waiting for replies.
- **Report and video:** ~3.5–4 h.

During the build Hissan worked faster than estimates (about 1.5–1.75×). The commenting has gone slower than the plan's 2.5–3.5 h, because each function is explained in depth, so plan with the 6 Dec pace above.

| Day | Suggested work |
|---|---|
Hissan got an **extension to 16 Dec** (told on 9 Dec). Nothing was done on 7–8 Dec, so the estimate above still stands.

| Day | Suggested work |
|---|---|
| 9–10 Dec | Rebuild the tester zip and send it with the CUQ form first (5.1, 5.2); then comment stage 8 |
| 11 Dec | Comment stages 9 and 10, top-of-file comments, one conversation per stage |
| 12–13 Dec | Score the CUQ replies; write the report |
| 14 Dec | Finish the report; record the video |
| 15 Dec | Build and check the submission zip (clean-copy test) |
| 16 Dec | Spare day; submit |
