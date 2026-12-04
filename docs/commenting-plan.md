# Commenting plan

Order for reading and commenting the chatbot, so each function only uses things already commented.
It starts with the checkpoint code (familiar), then the database, then the dialogue skeleton, then the outfit task in the order a user goes through it.

**For each function:**
1. Read it, and try it in a Python shell with one example input if it's unclear (not in a test file).
2. Write one line above it: what it does and why it exists.
3. Add a short comment on any line that isn't obvious, and link the lecture or lab it comes from.
4. Check it against its entry in `design-decisions.md` (the decision number is given where there is one).

Estimated time: about 2.5–3.5 hours in total.

---

## Stage 1: the NLP pipeline and QA (checkpoint code, ~25 min)
`preprocessing.py`
- [x] `my_stop_words`, `lemmer`, `posmap` (self-explanatory with their section labels, no comment needed)
- [x] `preprocess`: used for QA (stop words removed)
- [x] `preprocess_intent`: used for intents and details (stop words kept, lowercased before tagging)

`chatbot.py`, top of the file
- [x] the thresholds (`upper_search_threshold`, `lower_search_threshold`, `intent_threshold`), decision 8
- [x] loading the QA dataset and `intents.csv` (self-explanatory, no comment needed); `name_triggers`
- [x] the vectorizers and matrices (`vectorizer`, `tf_transformer`, `intent_vectorizer`, `questions_matrix`, `intents_matrix`), Lecture 4 / Lab 1
- [x] `process_search`, `search_docs`, `rank_search`
- [x] `does_result_pass_threshold`, `answer_question`: three-tiered confidence, Lecture 11

## Stage 2: intent routing and the simple handlers (~25 min)
`chatbot.py`
- [x] `process_intent`, `search_intents`, `match_intent`, `count_unknown_words`
- [x] `route`: fully commented (core, keyword rules and guards all done together on 4 Dec)
- [ ] `route`: comment the core first (similarity → QA comparison → unknown words), decision 17. The extra rules at the top (delete words, mood, exact match) are explained in stages 3 and 8, so come back to them then
- [x] `set_name_handler`, `ask_for_name`, `ask_name_handler`, `greeting_handler`: identity
- [x] `help_handler`, `question_handler`
- [x] `run_intent`

## Stage 3: small talk (~15 min)
`word_lists.py`
- [x] `positive_mood_words`, `negative_mood_words`, `mood_negations`, `name_words`, `mood_starts`, `small_talk_intents`, `small_talk_replies`

`chatbot.py`
- [x] `find_mood`: negation, Lecture 13
- [x] `small_talk_handler`
- [x] back in `route`: the mood rules (no renaming without a name word; a mood statement is mood) and the exact-match rule. Decision 18 "Changed (28 Nov)" (done with `route` in stage 2)

## Stage 4: storage (~15 min)
`database.py`
- [x] `this_path`, `create_tables`: the table design, decision 33
- [x] `load_catalogue`, `load_fixed_outfits`, `setup_database`
- [x] `get_user_name`, `save_user_name`, `get_clothing_preference`, `save_clothing_preference`

## Stage 5: the dialogue skeleton (~15 min)
Read these before the outfit states: they show how every turn is sent to a state.

`chatbot.py`
- [ ] `offer_question`, `Mode`: the states, decision 34 (incl. `CONFIRM_LEAVE`, decision 38)
- [ ] `is_yes`, `starts_with_no` (decision 38)
- [ ] `main`: the `state` dict (incl. `offer_gap`), the wellbeing check, the leave check and the close question, and the dispatch on `state['mode']`
- [ ] back in `route`: the intent guards (`intent_guard_words`, decision 38)
- [ ] `ask_for_name`: the name-introduction words and the re-ask (decision 38) (comment with stage 2's identity handlers if you prefer)
- [ ] `normal_state`: the offer counter, decision 26
- [ ] `offer_state`

## Stage 6: collecting the details (~30 min)
`word_lists.py`
- [ ] `yes_words`, `no_words`, `cancel_words`, `help_words`
- [ ] `weather_words`, `occasion_words`, `occasion_dress_codes`, `dress_code_words`, `clothing_words`: decisions 27–29

`outfit.py`
- [ ] `detail_lists`, `find_details`: slot filling, decision 31
- [ ] `next_missing`: the question order
- [ ] `questions`, `question_for`, `with_marker`, `acknowledgement`
- [ ] `all_options`, `join_or`

`chatbot.py`
- [ ] `continue_outfit`: every route through the task passes here
- [ ] `fill_details`, `stop_outfit`
- [ ] `collecting_state`: the six checks in order

## Stage 7: style check, confirmation, corrections, stuck (~35 min)
Style check
- [ ] `outfit.py`: `better_styles`, `style_check_question`
- [ ] `chatbot.py`: `style_check_state`

Confirmation
- [ ] `outfit.py`: `dress_code_for`, `occasion_phrases`, `clothing_phrases`, `confirmation_for`: Lab 3 NLG
- [ ] `chatbot.py`: `confirm_state`

Which part is wrong
- [ ] `word_lists.py`: `detail_name_words`, `restart_words`
- [ ] `outfit.py`: `find_detail_name`, `which_detail_question`
- [ ] `chatbot.py`: `which_detail_state`

Stuck
- [ ] `word_lists.py`: `skip_words`
- [ ] `outfit.py`: `skip_defaults`, `default_phrases`, `skip_default`, `default_phrase`
- [ ] `chatbot.py`: `stuck_question`, `go_stuck`, `stuck_state`

## Stage 8: suggesting the outfit (~30 min)
- [ ] `database.py`: `get_catalogue`, `get_fixed_outfit`, `get_profile_scores`
- [ ] `word_lists.py`: `type_slots`, `slot_names`, `dress_code_order`
- [ ] `outfit.py`: `preference_items`, `slot_order`, `happy_question`
- [ ] `outfit.py`: `fits`, `candidates`: dropping filters step by step, decision 32
- [ ] `outfit.py`: `best_score`, `pick_best`, `weather_layers`
- [ ] `outfit.py`: `build_outfit`, `show_outfit`
- [ ] `chatbot.py`: `suggest_outfit`

## Stage 9: swapping and saving (~25 min)
- [ ] `word_lists.py`: `slot_words`, `swap_words`, `keep_words`, `number_words`
- [ ] `outfit.py`: `find_slot`, `which_slot_question`, `alternatives`, `swap_list`, `pick_option`
- [ ] `database.py`: `save_outfit`
- [ ] `chatbot.py`: `save_outfit`, `happy_state`, `choose_swap_state`

## Stage 10: saved outfits (~25 min)
- [ ] `database.py`: `get_saved_outfits`, `delete_outfit`
- [ ] `word_lists.py`: `delete_words`
- [ ] `outfit.py`: `join_and`, `saved_description`, `saved_line`
- [ ] `outfit.py`: `find_item_filter`, `filter_outfits`, `filter_label`, `find_number`
- [ ] `chatbot.py`: `matching_outfits`, `nothing_saved`, `outfit_list`, `show_outfits_handler`
- [ ] `chatbot.py`: `ask_delete`, `delete_outfit_handler`, `keep_outfits`, `choose_delete_state`, `confirm_delete_state`
- [ ] back in `route`: the delete-word rules. Decision 32 "Step 6"

## At the end
- [ ] A short comment at the top of each file saying what it's responsible for
- [ ] Run the bot once and try one conversation per stage
