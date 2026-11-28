# Comments guide

How to write the comments, then the key points each function's comment should cover.
Use it with `commenting-plan.md` (same stage order). The points are hints about what to explain, not wording: write the comments in your own words.

---

## Part 1: style guide

**What the marker looks for:** "comments explaining the logic" (core architecture criterion). Comments should explain **why**, not repeat the code.

**Three kinds of comment:**
1. **Above each function (always):** one or two lines saying what it does, what it returns, and why it exists.
2. **On a line inside (only when needed):** when a line isn't obvious, has a reason behind it, or handles an edge case.
3. **Theory link (optional, not in the brief):** the lecture, lab or decision it implements, in brackets at the end, e.g. `(three-tiered confidence, Lecture 11)`. Not required; it helps a comment explain *why*, and gives you lecture references to reuse in the report. The brief only asks for comments, and for citing any inspiration or reference code you used.

**Rules:**
- Explain the reason, not the syntax. Not "loop over the tokens", but "check each word, because a mood can appear anywhere in the sentence".
- Mention edge cases the code handles ("empty input would give 0/0, so it scores 0").
- Give a small example when it helps (`"its raining" -> "it raining"`, `"a, b or c"`).
- Keep it short: most function comments are 1–2 lines.
- Write it as you'd explain it to a classmate.
- Don't comment every line. A plain `return reply` needs nothing.

**Worked example** (format only; `rank_search` is from your checkpoint code):
```python
# Pair each score with its index, sort from highest to lowest, and return the best (index, score) pair
# (ranking with tuples, Lab 1)
def rank_search(similarity_scores):
    ranked = list(enumerate(similarity_scores))
    ranked.sort(key=lambda score: score[1], reverse=True)
    return ranked[0]
```

**At the top of each file:** 1–3 lines saying what the file is responsible for (e.g. "everything to do with storage").

---

## Part 2: key points per function

### Stage 1: the NLP pipeline and QA
**`preprocessing.py`**
- `my_stop_words`, `lemmer`, `posmap`: the stop word set; `posmap` maps the universal POS tags to WordNet's (a, r, n, v) so the lemmatiser knows the word type (Lecture 3, Lab 0).
- `preprocess`: for QA. Tokenise → POS tag → lowercase → drop stop words and non-words → lemmatise. Why stop words are dropped here (they'd dominate the similarity of long questions).
- `preprocess_intent`: for intents and outfit details. Same, but **stop words kept** ("what is **my** name" vs "what is **your** name"), and the text is **lowercased before tagging**, so input and the lowercase phrases are tagged the same way (decision 18 "Changed").

**`chatbot.py`, top**
- The thresholds: what each one does; values from the threshold test (decision 8).
- Loading the QA dataset and `intents.csv`: why `csv.DictReader` (answers contain commas) and UTF-8; QA isn't hard-coded (checkpoint rule).
- `name_triggers`: the set_name phrases, longest first, so "you can call me" is found before "call me".
- The vectorizers: QA uses TF-IDF with `sublinear_tf`; intents use plain counts with stop words kept; both fitted once at start-up (Lecture 4, Lab 1). Why a separate vectorizer for intents.
- `process_search`, `search_docs`: input → vector → cosine against every question; empty vectors score 0 instead of 0/0 (decision 7).
- `rank_search`: see the example above.
- `does_result_pass_threshold`, `answer_question`: three tiers: answer, ask "Is this what you mean?", or say sorry and suggest help (three-tiered confidence, Lecture 11). Don't blame the user.

### Stage 2: intent routing and the simple handlers
- `process_intent`, `search_intents`: like the QA versions but for the intent phrases; empty input → one 0 per phrase (the length bug fixed on 28 Nov).
- `match_intent`: below `intent_threshold` → not an intent, so QA.
- `count_unknown_words`: words the intent vocabulary has never seen suggest a factual question.
- `route`, core: the order of the checks and why (decision 17): outfit beats QA; QA wins if it matches at least as well; 2+ unknown words → QA, with the exemptions (names, filters). Comment the extra rules later (stages 3 and 10).
- `set_name_handler`: finds a trigger phrase, takes the words after it as the name, strips punctuation, doesn't save an empty name.
- `ask_for_name`: the nested question; accepts a plain name or a trigger phrase. (Known limit: `exit` doesn't work inside it, decision 35.)
- `ask_name_handler`, `greeting_handler`: personalisation: use the name when known, otherwise ask (identity, checkpoint tick 3).
- `help_handler`: lists every ability with a copyable example (discoverability, Lecture 11, decision 19).
- `question_handler`: wraps the QA steps so every handler takes the same argument.
- `run_intent`: one place mapping intent → handler, kept separate so the outfit task can answer a side request without the offer counter.

### Stage 3: small talk
- The word lists: what each is for; `mood_starts` (statements about yourself); `small_talk_replies` holds 2–3 variants per topic with `{name}`.
- `find_mood`: checks the words as typed (not lemmatised, because "exhausted" → "exhaust"); a negation up to two words before flips the mood (handling negation, Lecture 13); no mood word → neutral.
- `small_talk_handler`: picks the reply list (mood → positive/negative/neutral), `random.choice` so it doesn't repeat itself, fills in the name (personalisation).
- Back in `route`: the mood rules (a mood word with no name word never renames the user; "I am…" + a mood word is mood, unless it's about an outfit) and the exact-match rule (an exact phrase beats a QA tie).

### Stage 4: storage
- `this_path`, `create_tables`: the tables and why link tables (an item can have several dress codes/weathers; decision 33); `IF NOT EXISTS`.
- `load_catalogue`, `load_fixed_outfits`: rebuilt from the CSVs at every start; `|` separates several values in one cell; fixed outfits are dropped and recreated so older databases get the new column.
- `setup_database`: what runs at start-up.
- `get_user_name` … `save_clothing_preference`: one user row (id 1); insert the first time, update after, so the name and preference don't overwrite each other; the name can be NULL if the preference was saved first.

### Stage 5: the dialogue skeleton
- `offer_question`, `Mode`: one name per state; an `Enum` so a typo fails straight away (decision 34).
- `main`: the `state` dict (what each key remembers between turns); the start-up greeting and offer; empty input and `exit` handled before any state; dispatch on `state['mode']` (state machine, Lab 2 appendix).
- `normal_state`: outfit first, then the saved-outfit intents (they change the mode, so no counter), then any other intent; the offer every 3 non-outfit inputs (decision 26).
- `offer_state`: the order of checks: exact yes / no, a reply starting with yes/no, details in the reply, then routing; `offer_details` pre-fills an occasion after "no work outfits yet".

### Stage 6: collecting the details
- The word lists: keys are lemmatised forms ("wed" for "wedding" in a sentence); `occasion_dress_codes` (two codes → follow-up question; fixed occasions aren't there).
- `detail_lists`, `find_details`: every detail found in one message (slot filling, Lecture 13); spaces around the text so "cold" can't match inside "colder"; longest key first ("very cold" before "cold").
- `next_missing`: the question order and why clothing comes first (decision 31, changed 25 Nov); `None` dress code counts as missing.
- `questions`, `question_for`: separate from `continue_outfit` so a reprompt doesn't reset the miss count; the dress-code question is built from the occasion (template NLG, Lab 3).
- `with_marker`, `acknowledgement`: conversational markers (Lecture 11): "First," / "Last question:" only where always true; "Got it, work." repeats the details back (also an implicit confirmation).
- `all_options`, `join_or`: generated from the word lists so they never go out of date; a loop instead of `set()` keeps the order; "a, b or c" (aggregation, Lab 3).
- `continue_outfit`: the one place every route through the task passes: the style check first, then the next question or the confirmation; resets the miss count.
- `fill_details`: overwrite earlier answers (corrections); a new occasion clears the old dress code; saves the clothing preference (personalisation).
- `stop_outfit`: what cancel resets (and why the offer counter too).
- `collecting_state`: the six checks in order and why that order (decision 34 "Collecting state details"): cancel, help, the fixed version, details (the miss count carries on), a side request, then escalating misses (Lecture 11).

### Stage 7: style check, confirmation, corrections, stuck
- `better_styles`, `style_check_question`, `style_check_state`: suggest, don't overrule; "the user is sure" stored in the details so it resets for each new task; "no" with one vs two suggestions (disambiguation).
- `dress_code_for`, `occasion_phrases`, `clothing_phrases`, `confirmation_for`: explicit confirmation before acting (Lecture 11); content determination, lexical choice, "a"/"an" (Lab 3); fixed outfits leave out the weather.
- `confirm_state`: yes / plain no / a no that already holds the correction; misses → stuck.
- `detail_name_words`, `restart_words`, `find_detail_name`, `which_detail_question`, `which_detail_state`: only the parts that apply are listed; naming a part asks it again directly; "start over" restarts here (but cancels elsewhere); a fixed outfit has no style to change.
- `skip_words`, `skip_defaults`, `default_phrases`, `skip_default`, `default_phrase`: why menswear for fixed outfits (unisex items); the default is said back (implicit confirmation, Lecture 11).
- `stuck_question`, `go_stuck`, `stuck_state`: remembers where it got stuck; skip means something different per origin; a skipped preference isn't saved; unclear again → stop, so it never loops.

### Stage 8: suggesting the outfit
- `get_catalogue`, `get_fixed_outfit`, `get_profile_scores`: rows grouped in Python with `defaultdict` (Lab 1) instead of SQL joins; profile types with no row score 0.
- `type_slots`, `slot_names`, `dress_code_order`: slot from type, written once (decision 33); dress codes ordered sportiest → most formal.
- `preference_items`, `slot_order`, `happy_question`: menswear = unisex only; the order outfits are shown in (document structuring, Lab 3).
- `fits`, `candidates`: the filters; drop the weather first, then the dress code one step at a time (nearest codes first), never the preference (decision 32).
- `best_score`, `pick_best`: highest score wins; ties are random so outfits vary.
- `weather_layers`: cold → outer; very cold → mid + outer.
- `build_outfit`: dress vs top + bottom (best dress score vs the average of top and bottom); tights only under a skirt/dress when mild or colder; notes when a filter was dropped (honest).
- `show_outfit`: one line per slot, then notes, then "Happy with this?".
- `suggest_outfit`: fixed outfit vs generated one.

### Stage 9: swapping and saving
- `slot_words`, `swap_words`, `keep_words`, `number_words`: why "one" isn't a number word.
- `find_slot`: slot words and item types, lemmatised like the input.
- `which_slot_question`, `alternatives`, `swap_list`, `pick_option`: up to 5, highest score first, catalogue order among ties; pick by name first, then by number.
- `save_outfit` (database): one outfit row, then one row per item; the new id with `MAX(ID)`.
- `save_outfit` (chatbot): saves, then no more offers this session.
- `happy_state`, `choose_swap_state`: fixed outfits can't be swapped; a part not in the outfit; nothing else fits; a different part while choosing; 3 misses → save / keep.

### Stage 10: saved outfits
- `get_saved_outfits`, `delete_outfit`: newest first; items deleted before the outfit row.
- `delete_words`, and back in `route`: deleting needs a delete word; a delete word + "outfit" is always a delete (found in testing).
- `join_and`, `saved_description`, `saved_line`: one sentence per outfit (aggregation, Lab 3).
- `find_item_filter`, `filter_outfits`, `filter_label`, `find_number`: filter by occasion or item; numbers come from the full list so they stay the same in every view.
- `matching_outfits`, `nothing_saved`, `outfit_list`, `show_outfits_handler`: 5 at a time or all; nothing saved → offer to plan one, pre-filled; mid-task there's no offer.
- `ask_delete`, `delete_outfit_handler`, `keep_outfits`, `choose_delete_state`, `confirm_delete_state`: explicit confirmation because it can't be undone (Lecture 11); one match goes straight to the confirmation.
