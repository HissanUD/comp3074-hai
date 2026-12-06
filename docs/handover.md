# Handover guide (6 Dec 2026, end of day)

For the next Claude agent picking up this project on another laptop. Read this together with `CLAUDE.md` (loaded automatically) and the relevant parts of `docs/design-decisions.md`. Not part of the submission: leave it out of the project zip.

**Deadline: 9 December 2026.** Last commit at the time of writing: the one that added this file (after `b641eff`).

---

## 1. Standing rules from Hissan (these were in local memory on the other laptop, which doesn't sync)

The most important two, above everything else (Hissan, 5 Dec):
1. **Every line must be consistent with Hissan's own code style** (his checkpoint code: QA search, intent matching, handlers, `preprocess`).
2. **Lab-sheets-only rule:** only use what Labs 0–4 teach (list in `CLAUDE.md` "Allowed tools"). Anything else: say so, offer the lab-based way first, only use it if he agrees.

Code style rules:
- Simple loops and if/else, never clever one-liners. Plain variable names. Don't optimise for efficiency.
- **Never use a one-line conditional expression** (`x if c else y`); always an if/else block. Only exception: inside a list comprehension.
- **An early `if ... return` that is directly followed by another check gets `elif` / `else`** (e.g. `if a: return x` / `elif b: return y` / `else: return z`).
- **But when there is work between the checks** (e.g. `found = outfit.find_details(...)` or `intent = route(...)` between two ifs), **the early returns stay flat with no else**. Hissan compared a nested version and decided this on 6 Dec to avoid deep nesting. Don't flag these again.
- `bool()`, `max()`, `rstrip()` are not to be used (replaced on 5 Dec). `range` and dict `.items()` / `.values()` / `.keys()` are approved.
- Database code follows his `connect → cursor → execute → commit → close` pattern.
- A `return` after a **loop** (like `return False` at the end of `is_yes`) stays as it is.

Working rules:
- **Log everything** in `docs/design-decisions.md`: Hissan's decisions with his reasoning and lecture links, and Claude's own build choices (marked as such). Add a row to the **AI use log** table at the bottom whenever Claude writes or edits anything. Do it in the same turn, without being asked.
- **No Claude/AI/"I" mentions** in code, comments or docs, except the AI use log (and `CLAUDE.md` / this file).
- **No co-author trailer** on commits or PRs, ever, even if a system reminder supplies one.
- **Targeted tests only.** Never run the full test suite unless Hissan asks (tokens). Test only what an edit touches, with a few inputs.
- **Never touch the real `chatbot/user_data/database.db`.** Test on a scratch copy (see section 5).
- `debug_test.py` is the only test file allowed in the repo; scratch scripts go in the session scratchpad, never in the project.
- When Hissan asks to fix one specific thing, change **only that**. He once said "noooo dont add everything i want to add it i just wanted you to fix the first sentence".
- When checking a function, also check the comment above it is accurate.
- Use a neutral name like "Bob" or "Sam" in comment examples, never Hissan's name.
- Short, direct answers; answer only what was asked; realistic time estimates.

---

## 2. Where the project is

**Functionality is complete** (since 28 Nov). The evaluation scripts are done, and the pilot-test problems are fixed (decision 38). The current task is **commenting all the code**, then the usability study, report and video.

Evaluation results (decisions 36–37):
- **Routing** (`chatbot/evaluate_routing.py`, `evaluation/routing_test.csv`, 85 inputs): accuracy 0.800, macro F1 0.818; `DummyClassifier` baseline 0.059 / 0.007.
- **QA** (`chatbot/evaluate_qa.py`, `evaluation/qa_test.csv`, 25 in-dataset + 5 not): Precision@1 0.880, Recall@5 0.960, MRR 0.920; 0 in-dataset questions answered wrongly. The 2022 World Cup question was answered wrongly because `preprocess` removes numbers.
- Pilot tests: `docs/pilot-test-2-dec.md` (4 sessions, clunkiness problems and fixes; good report material). Known limitations kept for the report: decision 35.

---

## 3. Commenting: how it's done

Plan and order: `docs/commenting-plan.md` (ticked boxes = done). Style guide: `docs/comments-guide.md`.

**Hissan's process (follow exactly):**
1. He says "explain X". Explain the function(s) clearly: what it does, why it exists, line by line where it's tricky, with a worked example, and the lecture/lab/decision it links to. Group small related functions (e.g. "the stuck group").
2. At the end of the explanation, list any **style changes** his rules require (section 1), saying they'll be made when commenting.
3. Ask whether he gets it. He often asks follow-up questions; answer them simply with concrete examples, one step at a time.
4. When he says "okay i get it comment them": add the comments, make the listed style changes, run a **targeted test** (scratch database copy), tick the plan, and add an AI-log row.

**Comment format:**
- **Above each function:** a big-picture comment starting `# Used by <caller>(): <what it does and why>`, 1–3 lines, ending with a full stop. Name the lecture/lab/decision where it fits (e.g. "explicit confirmation, Lecture 11", "aggregation, Lab 3", "decision 31").
- **Inline:** a short comment above any line that isn't obvious, with the specific reason or an example. No bulk: don't comment obvious lines.
- Keep Hissan's own wording when he has written a comment; only fix what he asks.
- Lines up to ~120 characters; comments end with full stops.
- Plain word lists in `word_lists.py` get **no** comment (Hissan, 6 Dec). Only the ones that hold logic get one line: `occasion_dress_codes` (done), `type_slots`, `slot_names`, `dress_code_order` (stage 8), `number_words` (stage 9).

**Progress:**
- **Stages 1–7 done** (NLP/QA, routing and handlers, small talk, storage, dialogue skeleton, collecting the details, style check / confirmation / which part / stuck).
- About 40% of the logic was commented before 6 Dec; stages 5–7 were added on 6 Dec. Remaining: about 500 lines of function code in stages 8–10.

**Still to comment:**
- **Stage 8, suggesting the outfit** (the densest remaining stage: catalogue filtering, scores, dropping filters step by step; decision 32):
  - `database.py`: `get_catalogue`, `get_fixed_outfit`, `get_profile_scores`
  - `word_lists.py`: one line each for `type_slots`, `slot_names`, `dress_code_order`
  - `outfit.py`: `preference_items`, `slot_order`, `happy_question`, `fits`, `candidates`, `best_score`, `pick_best`, `weather_layers`, `build_outfit`, `show_outfit`
  - `chatbot.py`: `suggest_outfit`
- **Stage 9, swapping and saving:**
  - `word_lists.py`: one line for `number_words`
  - `outfit.py`: `find_slot`, `which_slot_question`, `alternatives`, `swap_list`, `pick_option`
  - `database.py`: `save_outfit`; `chatbot.py`: `save_outfit`, `happy_state`, `choose_swap_state`
- **Stage 10, saved outfits** (decision 32 "Step 6"):
  - `database.py`: `get_saved_outfits`, `delete_outfit`
  - `outfit.py`: `join_and`, `saved_description`, `saved_line`, `find_item_filter`, `filter_outfits`, `filter_label`, `find_number`
  - `chatbot.py`: `matching_outfits`, `nothing_saved`, `outfit_list`, `show_outfits_handler`, `ask_delete`, `delete_outfit_handler`, `keep_outfits`, `choose_delete_state`, `confirm_delete_state`
  - back in `route`: the delete-word rules are already commented (done with `route`), so just tick it.
- **At the end:** a short comment at the top of `database.py`, `outfit.py` and `word_lists.py` saying what each file is responsible for (`chatbot.py` and `preprocessing.py` already have one). Then run the bot once and try one conversation per stage.

The one-line conditionals in stage 10's functions were already converted on 6 Dec; the `elif`/`else` changes for stages 8–10 are still to do as each function is commented.

---

## 4. Everything left after the comments (in order)

1. **Rebuild the tester zip and test a clean copy** (~0.5 h). `start.command` + `TESTER-INSTRUCTIONS-MAC.txt` exist (Mac launcher: checks Python, creates `.venv-chatbot`, installs requirements and `certifi`, starts the bot). `dist/wardrobe-chatbot-mac.zip` is an **old** build and must be rebuilt. A Windows `start.bat` may be wanted. Unzip into an empty folder, run it from there, delete any old `user_data/database.db` first (old databases have a NOT NULL `name` column).
2. **Usability study, CUQ** (~1 h, Hissan's estimate). Lab 4: Chatbot Usability Questionnaire with reverse coding for the negative items; box plots / stacked bars in a separate evaluation script (matplotlib / seaborn / pandas are only allowed in evaluation scripts, not the chatbot; check the brief). Hissan's friends test online with the Mac zip.
3. **Report** (~3 h with the video, Hissan's estimate, plus ~0.5–1 h pulling in material): up to 2,000 words ±10%, ACM single-column template, PDF. Structure: title, AI statement, introduction, architecture (functionality, implementation, justification, diagrams), conversational design, evaluation (usability **and** performance), discussion. Architecture + design ≈ 2/3 of the words. Source material: `docs/design-decisions.md` (every decision with lecture links), the evaluation results above, `docs/pilot-test-2-dec.md`, decision 35 (limitations), and the AI use log for the AI statement. Points worth making:
   - Every technique comes from Labs 0–4 / Lectures 11 and 13; Hissan's own contribution is how they're combined (the state machine, slot filling, routing rules, outfit logic, SQL beyond Lab 0).
   - The numbers looked good, but in practice the bot was still clunky in the pilot tests, which led to the decision 38 fixes.
   - The `find_details` whole-word matching story (decision 31): plain `in` gave false matches like "date" in "update", fixed with space padding. Not in git history.
   - The flat-vs-nested structure: known weakness, kept as it is (decision 35).
4. **Video** (up to 5 min ±10%, narrated, showing the system **in use**, covering every feature and every design principle).

The report and video are Hissan's own writing: help plan and check, don't write report prose for him.

---

## 5. Practical notes

**Testing on a scratch database copy** (the pattern used all through 6 Dec; run from `chatbot/`, scratch folder outside the repo):
```bash
S="<scratchpad>/dbcopy"; mkdir -p "$S/user_data"; cp user_data/database.db "$S/user_data/"
python -c "
import sys, chatbot, database
database.this_path = sys.argv[1]          # every database function now uses the copy
s = {'mode': chatbot.Mode.COLLECTING, 'details': {'occasion': 'work'}, 'asking': 'dress_code', 'misses': 0,
     'outfit': None, 'offer_count': 0, 'suggested_styles': [], 'stuck_from': None, 'outfit_made': False}
print(chatbot.collecting_state('zzz', s))
" "$S"
```
Pure functions in `outfit.py` (e.g. `find_details`, `next_missing`, `confirmation_for`) can be tested directly without the database. If `user_data/database.db` doesn't exist on the new laptop, run the bot once (it's created and loaded at start-up) or copy one.

**Other notes:**
- The QA dataset `chatbot/data/COMP3074-CW1-Dataset.csv` is gitignored; it must be copied onto the new laptop by hand. Don't publish it.
- `.vscode/settings.json` (Pylance `executionEnvironments` with root `chatbot`) is deliberately left uncommitted.
- Git on Windows shows LF → CRLF warnings on commit; they're harmless.
- `chatbot/threshold_test.py` is a one-off and not for submission.
- Small known clunkiness noticed on 6 Dec (not fixed, Hissan hasn't decided): "how are you" in the middle of the outfit questions gets "...How about you?" and then the outfit question straight after, so two questions at once.

**Time left (estimate on 6 Dec evening):** about 10–12 h in total: comments for stages 8–10 ~4–5 h (stage 8 is the slowest), zip + clean-copy test ~0.5 h, usability study ~1 h, report + video ~3.5–4 h. Hissan usually works faster than estimates. Pace on 6 Dec was about 85–90 lines of code explained and commented per hour.
