# COMP3074 checkpoint chatbot
# A command-line chatbot that:
#   - matches the user's input to an intent by similarity (greeting, set_name, ask_name, small_talk, help)
#   - answers factual questions from the QA dataset (TF-IDF + cosine similarity)
#   - remembers the user's name between sessions
# Run with: python chatbot.py   (type "exit" to quit)

import csv
from sklearn.feature_extraction.text import CountVectorizer,TfidfTransformer
from scipy import spatial
import os
import database
import preprocessing
import word_lists
import outfit
from enum import Enum


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

# QA confidence tiers (three-tiered confidence, Lecture 11):
# score >= upper -> answer straight away, between the two -> ask "did you mean?", below lower -> reprompt.
# Values chosen from the threshold test (see docs/design-decisions.md, decision 8)
upper_search_threshold = 0.75
lower_search_threshold = 0.5

# Minimum similarity for an input to count as one of the intents; below it, the input goes to QA
intent_threshold = 0.5

# Folder this file is in, so data paths work whichever folder the bot is run from
this_path = os.path.dirname(__file__)


# ---------------------------------------------------------------------------
# Loading the data
# ---------------------------------------------------------------------------

# QA dataset: questions[i] and answers[i] are a matching pair (parallel lists, so the
# list index works as the id, and repeated questions with different answers are all kept)
questions = []
answers = []
# Intent examples: phrases[i] is an example utterance, intents[i] is the intent it belongs to
intents = []
phrases = []

offer_question = "Would you like to plan an outfit today?"
# Load the QA pairs from the CSV file (QA is not hard-coded).
# csv.DictReader handles answers that contain commas inside quotes; UTF-8 avoids decode errors on Windows
with open(f"{this_path}/data/COMP3074-CW1-Dataset.csv",newline='',encoding='UTF-8') as csv_file:
    reader= csv.DictReader(csv_file)
    for row in reader:
        questions.append(row['Question'])
        answers.append(row['Answer'])

# Load the intent example phrases (one "Intent,Phrase" row per example)
with open(f"{this_path}/data/intents.csv",newline='',encoding='UTF-8') as csv_file:
    reader= csv.DictReader(csv_file)
    for row in reader:
        intents.append(row['Intent'])
        phrases.append(row['Phrase'])

# The set_name phrases ("my name is", "call me", ...) are the triggers the name comes after.
# Longest first, so "you can call me" is tried before "call me".
name_triggers = [phrase for i, phrase in enumerate(phrases) if intents[i] == 'set_name']
name_triggers.sort(key=len, reverse=True)


# The dialogue states (decision 34): what the bot is currently waiting for
class Mode(Enum):
    NORMAL = 'normal'
    OFFER = 'offer'
    COLLECTING = 'collecting'
    STYLE_CHECK = 'style check'
    STUCK = 'stuck'
    CONFIRM = 'confirm details'
    WHICH_DETAIL = 'which detail is wrong'
    HAPPY = 'happy with outfit'
    CHOOSE_SWAP = 'choose swap'
    CHOOSE_DELETE = 'choose delete'
    CONFIRM_DELETE = 'confirm delete'


# ---------------------------------------------------------------------------
# Vector spaces (bag of words, Lecture 4 / Lab 1)
# ---------------------------------------------------------------------------

# QA: counts of the preprocessed questions, then TF-IDF weighting (log-scaled TF)
vectorizer = CountVectorizer(analyzer=preprocessing.preprocess)
tf_transformer = TfidfTransformer(use_idf=True,sublinear_tf=True)

# Intents: a separate vectorizer with its own preprocessing; plain counts for the checkpoint
intent_vectorizer = CountVectorizer(analyzer=preprocessing.preprocess_intent)

# Fit ONCE on the stored text; user input is only ever transformed into this space (Lab 1 B6)
questions_matrix_raw = vectorizer.fit_transform(questions)
questions_matrix = tf_transformer.fit_transform(questions_matrix_raw).toarray()
number_of_docs = len(questions_matrix)

intents_matrix = intent_vectorizer.fit_transform(phrases).toarray()
number_intents = len(intents_matrix)


# ---------------------------------------------------------------------------
# Question answering (search as similarity, Lab 1 Task 8)
# ---------------------------------------------------------------------------

# Turn the user's query into a TF-IDF vector in the questions' vector space
def process_search(q):
    q_arr = [q]
    matrix = vectorizer.transform(q_arr)
    tf_matrix = tf_transformer.transform(matrix).toarray()
    return tf_matrix[0]

# Cosine similarity between the query and every stored question.
# Empty vectors (all zeros) on either side would give 0/0 = nan, so they score 0 instead (decision 7)
def search_docs(q):
    search = process_search(q)
    if not search.any():
        return [0.0]*number_of_docs
    else:
        similarity_scores = [1-spatial.distance.cosine(search,doc) if doc.any() else 0.0 for doc in questions_matrix]
        return similarity_scores

# Rank (index, score) pairs by score and return the best one
def rank_search(similarity_scores):
    ranked = list(enumerate(similarity_scores))
    ranked.sort(key=lambda score: score[1], reverse=True)
    return ranked[0]

# Three-tiered confidence (Lecture 11): decide what to do with the best QA match
def does_result_pass_threshold(result):
    if result[1]>=upper_search_threshold:
        return 'answer'
    elif result[1]>lower_search_threshold and result[1]<upper_search_threshold:
        return 'confirm'
    else:
        return 'reject'

# Build the QA reply for the best match: answer it, confirm it first, or ask the user to reword
def answer_question(top_doc):
    answer = ""
    if(does_result_pass_threshold(top_doc) == 'answer'):
        answer = f"Bot: {answers[top_doc[0]]}"
    elif does_result_pass_threshold(top_doc) == 'confirm':
        # Explicit confirmation: show the matched question, and read the yes/no straight away
        # so it isn't treated as a new query (context tracking)
        print(f"Bot: Is this what you mean ? '{questions[top_doc[0]]}'")
        confirmation = input("You: ").strip().lower()
        if confirmation in word_lists.yes_words:
            answer = f"Bot: {answers[top_doc[0]]}"
        else:
            answer = "Bot: Sorry about that. Could you try rewording your question?"
    elif does_result_pass_threshold(top_doc) == 'reject':
        # Don't blame the user; say what the bot can do instead (error handling)
        answer = "Bot: Sorry, I don't know the answer to that. Try rephrasing it, or type \"help\" to see what I can do."
    return answer


# ---------------------------------------------------------------------------
# Intent matching and routing (similarity-based intent matching)
# ---------------------------------------------------------------------------

# Turn the user's input into a count vector in the intent phrases' vector space
def process_intent(q):
    q_arr = [q]
    matrix = intent_vectorizer.transform(q_arr).toarray()
    return matrix[0]

# Cosine similarity between the input and every example phrase (same empty-vector guard as QA)
def search_intents(q):
    search = process_intent(q)
    if not search.any():
        # One score per intent phrase (this used to be one per QA question, the wrong length)
        return [0.0]*len(intents)
    else:
        similarity_scores = [1-spatial.distance.cosine(search,doc) if doc.any() else 0.0 for doc in intents_matrix]
        return similarity_scores

# Turn the best-matching phrase into its intent label, or 'question' if it isn't similar enough
def match_intent(top_doc):
    intent = ""
    if top_doc[1]>=intent_threshold:
        intent = intents[top_doc[0]]
    else:
        return 'question'
    return intent

def count_unknown_words(user_input):
    # Words the intent vectorizer never saw in intents.csv are dropped by transform,
    # so count them: many unknown words suggests a factual question, not an intent
    tokens = preprocessing.preprocess_intent(user_input)
    unknown = [token for token in tokens if token not in intent_vectorizer.vocabulary_]
    return len(unknown)

# Decide which handler gets the input (decision 17):
#   1. if QA matches at least as well as the best intent -> question
#   2. if 2+ words are unknown to the intent matcher (and it isn't a name) -> question
#   3. otherwise -> the matched intent
def route(user_input):
    sim_scores = search_intents(user_input)
    # Deleting can only be asked for with a delete word ("delete", "remove", "get rid of"...). Without one, the
    # delete phrases score 0, so requests like "I want an outfit" or "outfit for a funeral", which share words
    # with them, go to the best other intent instead (28 Nov, found in the reliability tests)
    # The other way round, a delete word together with "outfit" is always a delete request, even worded in a way the
    # phrases don't cover ("erase outfit 1", "forget my wedding outfit")
    text = user_input.lower()
    has_delete_word = any(text.find(word) != -1 for word in word_lists.delete_words)
    if has_delete_word and text.find('outfit') != -1:
        return 'delete_outfit'
    if not has_delete_word:
        sim_scores = [0.0 if intents[i] == 'delete_outfit' else score for i, score in enumerate(sim_scores)]
    top_intent = rank_search(sim_scores)
    intent = match_intent(top_intent)
    if intent == 'outfit':
        return 'outfit'
    qa_sim_scores = search_docs(user_input)
    top_search = rank_search(qa_sim_scores)
    if top_search[1] >= top_intent[1]:
        return 'question'
    elif count_unknown_words(user_input) >= 2 and intent not in ['set_name', 'outfit', 'show_outfits', 'delete_outfit']:
        # Names are always unknown words, so set_name is exempt; so are the saved-outfit intents,
        # because their filters ("the navy blazer", "wedding") are words the intent phrases don't contain
        return 'question'
    else:
        return intent


# ---------------------------------------------------------------------------
# Identity management: the user's name is stored in the database's user table
# (get_user_name and save_user_name are in database.py)
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Handlers: one per intent. Each takes the user's input and returns the 
# bot's reply.
# ---------------------------------------------------------------------------

# set_name: pull the name out of "my name is X" / "call me X" / ... and save it
def set_name_handler(user_input:str):
    name = ""
    for trigger in name_triggers:
        # Search a lowercase copy (triggers are lowercase), but cut from the original to keep capitals
        pos = user_input.lower().find(trigger)
        if pos != -1:
            name = user_input[pos+len(trigger):]
            # strip() returns a new string, so keep the result; also drop punctuation like "Hissan!"
            name = name.strip(" .,!?")
            # Stop at the first (longest) trigger found
            break
    if name:
        database.save_user_name(name)
        return f"Bot: Nice to meet you, {name}!"
    else:
        # No name after the trigger (e.g. just "call me"): don't overwrite the saved name, ask again
        return "Bot: Sorry, I didn't catch your name. What should I call you?"

# Shared by greeting and ask_name: ask for the name and handle the reply
def ask_for_name(question:str):
    # Ask for the name and read the answer straight away, because a bare reply
    # like "Hissan" has no trigger phrase and wouldn't be routed to set_name
    reply = input(f"{question}\nYou: ").strip()
    if any(trigger in reply.lower() for trigger in name_triggers):
        # e.g. "my name is Hissan": set_name_handler already extracts and saves it
        return set_name_handler(reply)
    name = reply.strip(" .,!?")
    if name:
        database.save_user_name(name)
        return f"Bot: Nice to meet you, {name}!"
    else:
        return "Bot: No problem! You can tell me later by saying \"call me ...\"."

# ask_name: tell the user their name, or ask for it if it isn't known yet
def ask_name_handler(user_input:str):
    name = database.get_user_name()
    if name:
        return f"Bot: Your name is {name}."
    else:
        # Unknown name: ask for it and read the reply in place
        return ask_for_name("Bot: I don't know your name yet. What should I call you?")

# greeting: welcome back a known user, or say hello and ask a new user's name
def greeting_handler(user_input:str):
    name = database.get_user_name()
    if name:
        # Returning user: welcome them back by name (personalisation)
        return f"Bot: Hello again, {name}!"
    # New user: say hello and ask for the name
    return ask_for_name("Bot: Hello! What's your name?")

# small_talk: a friendly fixed reply (conversational markers, Lecture 11)
def small_talk_handler(user_input:str):
    name = database.get_user_name()
    # Use the name when we know it (personalisation), then point back to what the bot can do
    if name:
        return f"Bot: I'm doing well, thanks for asking, {name}! Ask me a question whenever you're ready."
    else:
        return "Bot: I'm doing well, thanks for asking! Ask me a question whenever you're ready."

# help: list what the bot can do (discoverability, Lecture 11)
def help_handler(user_input:str):
    name = database.get_user_name()
    opening = f"Here's what I can do, {name}:" if name else "Here's what I can do:"
    # Discoverability: each ability comes with an example the user can copy
    return (f"Bot: {opening}\n"
            "  - Plan an outfit, e.g. \"I need an outfit for work\"\n"
            "  - See your saved outfits, e.g. \"show my outfits\"\n"
            "  - Delete a saved outfit, e.g. \"delete an outfit\"\n"
            "  - Answer questions, e.g. \"What are stocks and bonds?\"\n"
            "  - Remember your name, e.g. \"call me Sam\"\n"
            "  - Tell you your name, e.g. \"What is my name?\"\n"
            "  - Have a chat, e.g. \"How are you?\"\n"
            "  - Type \"help\" at any time to see this again, or \"exit\" to leave.")

# question: search the QA dataset and reply
def question_handler(user_input:str):
    # Wraps the QA search so every handler takes user_input
    top_doc = rank_search(search_docs(user_input))
    return answer_question(top_doc)


#----------------------------------------------------------------------------
# Dialogue States
#----------------------------------------------------------------------------
def continue_outfit(state):
    # A style that doesn't suit the occasion ("casual" for work) is checked before anything else.
    # Every route through the task passes here, so it's caught however the style was given
    better = outfit.better_styles(state['details'])
    if better:
        state['mode'] = Mode.STYLE_CHECK
        state['suggested_styles'] = better
        state['misses'] = 0
        return outfit.style_check_question(state['details'])
    saved = database.get_clothing_preference()
    detail = outfit.next_missing(state['details'], saved)
    if detail is None:
        state['mode'] = Mode.CONFIRM
        state['asking'] = None
        state['misses'] = 0
        return outfit.confirmation_for(state['details'], saved)
    else:
        state['mode'] = Mode.COLLECTING
        state['asking'] = detail
        state['misses'] = 0
        return outfit.question_for(detail, state['details'])


# Run the handler for a non-outfit intent and return its reply.
# Kept separate from normal_state, so the outfit task can answer an unrelated request
# without running the offer counter (which could switch the mode in the middle of the task)
def run_intent(intent, user_input):
    if intent == 'greeting':
        return greeting_handler(user_input)
    elif intent == 'set_name':
        return set_name_handler(user_input)
    elif intent == 'ask_name':
        return ask_name_handler(user_input)
    elif intent == 'small_talk':
        return small_talk_handler(user_input)
    elif intent == 'help':
        return help_handler(user_input)
    # Anything that didn't match an intent well enough is a question for the QA dataset
    return question_handler(user_input)


def normal_state(user_input,state):
    # Similarity-based intent matching picks the intent, then the matching handler replies
    intent = route(user_input)
    if intent == 'outfit':
        state['details'] = outfit.find_details(user_input)
        return continue_outfit(state)
    # The saved-outfit intents can change the mode (to the offer, or to choosing which outfit to delete),
    # so they return straight away, without the offer counter
    if intent == 'show_outfits':
        return show_outfits_handler(user_input, state)
    if intent == 'delete_outfit':
        return delete_outfit_handler(user_input, state)
    reply = run_intent(intent, user_input)
    # Only non-outfit inputs count towards the next outfit offer (decision 26)
    state['offer_count'] += 1
    if state['offer_count'] == 3 and not state['outfit_made']:
        reply = reply + "\nBot: " + offer_question 
        state['mode'] = Mode.OFFER
    return reply

def offer_state(user_input:str,state):
    answer = user_input.lower().strip()
    # Details already known from what led to the offer ("no work outfits yet, plan one?" -> work).
    # Used once, so a later offer starts empty
    known = state['offer_details']
    state['offer_details'] = {}
    if answer in word_lists.yes_words:
        state['details'] = known
        return continue_outfit(state)
    # The first word on its own, so longer replies like "yes, for a wedding" or "no, I'm fine" are understood
    first_word = answer.split()[0].strip(',.!') if answer else ''
    # A no, or a reply that starts with one: decline. Checked before details, so "no, maybe a wedding later" isn't a yes
    if answer in word_lists.no_words or first_word in word_lists.no_words:
        state['mode'] = Mode.NORMAL
        state['offer_count'] = 0
        return "Bot: No problem, can I help you with anything else?"
    # A reply with outfit details ("yes for a gym session", "sure, it's for work"), or one that starts with yes
    # ("yes I'd love that"): start the task. Checked before route, which can send these to QA or set_name
    found = outfit.find_details(user_input)
    if found or first_word in word_lists.yes_words:
        # New details in the reply ("yes, a wedding") replace the known ones
        state['details'] = found if found else known
        return continue_outfit(state)
    intent = route(user_input)
    if intent == 'outfit':
        state['details'] = outfit.find_details(user_input)
        return continue_outfit(state)
    state['mode'] = Mode.NORMAL
    state['offer_count'] = 0
    return normal_state(user_input,state)


# Leave the outfit task and go back to normal chat (used by every outfit state when the user cancels)
def stop_outfit(state):
    state['mode'] = Mode.NORMAL
    state['details'] = {}
    state['asking'] = None
    state['outfit'] = None
    state['offer_count'] = 0
    return "Bot: No problem, I've stopped planning the outfit. What else can I help with?"


# The stuck question, worded for where the bot got stuck. It says what skipping will do,
# so the default is never a surprise
def stuck_question(state):
    origin = state['stuck_from']
    details = state['details']
    if origin == Mode.CONFIRM:
        return "Bot: Shall we skip this and go with these details, or stop?"
    elif origin == Mode.WHICH_DETAIL:
        return "Bot: Shall we skip this and go with the details as they are, or stop?"
    elif origin == Mode.STYLE_CHECK:
        return f"Bot: Shall we skip this and keep {details['dress_code']}, or stop?"
    return f"Bot: Shall we skip this question (I'll assume {outfit.default_phrase(state['asking'], details)}), or stop?"


# After the 3rd miss in any outfit state: remember where the bot got stuck, then offer skip or stop
# (escalating error handling, Lecture 11: the last level offers a way out)
def go_stuck(state):
    state['stuck_from'] = state['mode']
    state['mode'] = Mode.STUCK
    return "Bot: Sorry, I'm still not sure.\n" + stuck_question(state)


# Fill in or overwrite the details found in a reply ("actually it's freezing" changes an earlier answer)
def fill_details(found, state):
    details = state['details']
    for detail in found:
        details[detail] = found[detail]
    # A new occasion makes the old dress code out of date (casual for everyday doesn't suit work),
    # so it's cleared (None) and asked again, unless the reply gave a new one too
    if 'occasion' in found and 'dress_code' not in found:
        details['dress_code'] = None
    # A new occasion or style hasn't been through the style check yet
    if 'occasion' in found or 'dress_code' in found:
        details['style_confirmed'] = False
    # The clothing preference is remembered for next time (personalisation, decision 29)
    if 'clothing' in found:
        database.save_clothing_preference(found['clothing'])


# Collecting state: the bot has asked for one outfit detail (state['asking']) and reads the reply.
# The checks run in a fixed order (decision 34, "Collecting state details")
def collecting_state(user_input:str, state):
    asking = state['asking']
    details = state['details']
    # Lowercase and drop spaces and end punctuation, so "Help?" matches "help"
    answer = user_input.lower().strip(' ?!.')
    # 1. Cancel: leave the task and go back to normal chat
    if answer in word_lists.cancel_words:
        return stop_outfit(state)
    # 2. Help: list every answer the bot understands for this question, then ask it again (contextual help, Lecture 11)
    if answer in word_lists.help_words:
        return f"Bot: You can say {outfit.all_options(asking, details)}.\n" + outfit.question_for(asking, details)
    # Saved-outfit requests mention outfits ("show my work outfits"), so they're checked before the details,
    # which would otherwise read "work" as the answer. Showing works mid-task (without the "plan one?" offer);
    # deleting waits until the task is done. Only inputs with "outfit" are routed here, so short answers
    # like "work" are still read as details first (decision 31)
    if answer.find('outfit') != -1:
        saved_intent = route(user_input)
        if saved_intent == 'show_outfits':
            return show_outfits_handler(user_input, state, in_task=True) + "\n" + outfit.question_for(asking, details)
        if saved_intent == 'delete_outfit':
            return ("Bot: You can delete a saved outfit once we've finished this one.\n"
                    + outfit.question_for(asking, details))
    found = outfit.find_details(user_input)
    # 3. Which version of a fixed outfit: stored on its own, so the saved "mix" preference isn't overwritten
    if asking == 'fixed_version' and found.get('clothing') in ['menswear', 'womenswear']:
        details['fixed_version'] = found['clothing']
        return continue_outfit(state)
    # 4. Any details found: fill them in or overwrite earlier ones ("actually it's freezing"), then the next question
    if found:
        fill_details(found, state)
        misses = state['misses']
        reply = continue_outfit(state)
        # A different detail instead of the one asked isn't a miss, but it doesn't answer the question either,
        # so if the same question is asked again its miss count carries on (decision 31: the count belongs to
        # the question, and is reset only when it's answered). continue_outfit resets it, so it's put back here
        if state['mode'] == Mode.COLLECTING and state['asking'] == asking:
            state['misses'] = misses
        return reply
    # 5. An unrelated request ("what's my name?"): answer it, then repeat the question, so the task isn't lost (context tracking).
    # QA doesn't count: a reply QA would get ("dunno") is treated as not understood instead
    intent = route(user_input)
    if intent not in ['question', 'outfit']:
        return run_intent(intent, user_input) + "\n" + outfit.question_for(asking, details)
    # 6. Not understood: each miss gives more help (escalating reprompts, Lecture 11), never blaming the user
    state['misses'] += 1
    if state['misses'] == 1:
        return "Bot: Sorry, I didn't catch that.\n" + outfit.question_for(asking, details)
    elif state['misses'] == 2:
        return f"Bot: Sorry, I still didn't catch that. You can say {outfit.all_options(asking, details)}."
    return go_stuck(state)


# Style check state: the user picked a style that doesn't usually suit the occasion, and the bot
# suggested better ones (state['suggested_styles']). The user can switch, or keep their own (decision 34)
def style_check_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    details = state['details']
    suggested = state['suggested_styles']
    # The suggestions joined as "a or b" (aggregation, Lab 3)
    options = ' or '.join(suggested)
    if answer in word_lists.cancel_words:
        return stop_outfit(state)
    # Help: say what each answer does, then ask again (contextual help, Lecture 11)
    if answer in word_lists.help_words:
        return (f"Bot: Say {options} to change the style, or yes to keep {details['dress_code']}.\n"
                + outfit.style_check_question(details))
    found = outfit.find_details(user_input)
    # One of the suggested styles: switch to it
    if found.get('dress_code') in suggested:
        details['dress_code'] = found['dress_code']
        return continue_outfit(state)
    # "Yes" (= "I'm sure") or their own style again: keep it, and don't ask again
    if answer in word_lists.yes_words or found.get('dress_code') == details['dress_code']:
        details['style_confirmed'] = True
        return continue_outfit(state)
    # "No": with one suggestion, use it; with two, ask which one and stay in this state
    if answer in word_lists.no_words:
        if len(suggested) == 1:
            details['dress_code'] = suggested[0]
            return continue_outfit(state)
        return f"Bot: No problem. Which one would you like: {options}?"
    # Any other detail (a different style, or a new occasion): fill it in, which checks the style again
    if found:
        fill_details(found, state)
        return continue_outfit(state)
    # Not understood: reprompt with the choices, and the 3rd miss goes to stuck (escalating reprompts, Lecture 11)
    state['misses'] += 1
    if state['misses'] < 3:
        return f"Bot: Sorry, I didn't catch that. Would you like {options}, or to keep {details['dress_code']}?"
    return go_stuck(state)


# Confirm details state: the bot has repeated the details back and asked "is that right?"
# (explicit confirmation before suggesting, decision 34)
def confirm_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    confirmation = outfit.confirmation_for(state['details'], database.get_clothing_preference())
    # Cancel: leave the task
    if answer in word_lists.cancel_words:
        return stop_outfit(state)
    # Help: say how to answer, then ask again (contextual help, Lecture 11)
    if answer in word_lists.help_words:
        return "Bot: Say yes if that's right, or tell me what to change, e.g. the occasion or the weather.\n" + confirmation
    # Yes: suggest the outfit
    if answer in word_lists.yes_words:
        return suggest_outfit(state)
    # A plain no: ask which part is wrong
    if answer in word_lists.no_words:
        state['mode'] = Mode.WHICH_DETAIL
        state['misses'] = 0
        return outfit.which_detail_question(state['details'])
    # A no that already holds the correction ("no, it's freezing"): fill it in and confirm again,
    # skipping the "which part?" question. continue_outfit asks any question the change makes necessary
    found = outfit.find_details(user_input)
    if found:
        fill_details(found, state)
        return continue_outfit(state)
    # Not understood: ask for a yes or no, and the 3rd miss goes to stuck (escalating reprompts, Lecture 11)
    state['misses'] += 1
    if state['misses'] < 3:
        return "Bot: Sorry, is that right? Please answer yes or no.\n" + confirmation
    return go_stuck(state)


# Which detail is wrong state: the user said no to the confirmation, and the bot asked which part to change (decision 34)
def which_detail_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    details = state['details']
    question = outfit.which_detail_question(details)
    # All of it: start the questions again. Checked before cancel, because "start over" is in both lists
    if answer in word_lists.restart_words:
        state['details'] = {}
        return "Bot: No problem, let's start again.\n" + continue_outfit(state)
    if answer in word_lists.cancel_words:
        return stop_outfit(state)
    # Help: explain both ways of answering (contextual help, Lecture 11)
    if answer in word_lists.help_words:
        return ("Bot: Tell me which part to change, e.g. the weather, or just give the new answer, e.g. freezing. "
                "Say everything to start again.\n" + question)
    # The new value straight away ("it's freezing"): fill it in, then confirm again
    found = outfit.find_details(user_input)
    if found:
        fill_details(found, state)
        return continue_outfit(state)
    # The name of a part ("the weather"): ask its question again directly. The answer goes through the
    # collecting state, which fills it in (and saves a new clothing preference), then confirms again
    name = outfit.find_detail_name(user_input)
    # Fixed outfits have no style to change (it isn't in their list of parts, but the user can still name it)
    if name == 'dress_code' and details['occasion'] not in word_lists.occasion_dress_codes:
        return (f"Bot: An outfit for {outfit.occasion_phrases[details['occasion']]} is a set, so it has no style to change.\n"
                + question)
    if name:
        clothing = details.get('clothing', database.get_clothing_preference())
        # For a fixed outfit with a mix preference, "clothing" means which version of the outfit
        if name == 'clothing' and details['occasion'] not in word_lists.occasion_dress_codes and clothing == 'mix':
            name = 'fixed_version'
        state['mode'] = Mode.COLLECTING
        state['asking'] = name
        state['misses'] = 0
        return outfit.question_for(name, details)
    # Not understood: ask again, and the 3rd miss goes to stuck (escalating reprompts, Lecture 11)
    state['misses'] += 1
    if state['misses'] < 3:
        return "Bot: Sorry, I didn't catch that.\n" + question
    return go_stuck(state)


# Suggest the outfit once the details are confirmed (step 5, decision 32): the fixed outfit for
# wedding, funeral and graduation, otherwise the highest-scoring item for every slot
def suggest_outfit(state):
    details = state['details']
    preference = details.get('clothing', database.get_clothing_preference())
    if details['occasion'] not in word_lists.occasion_dress_codes:
        # The version picked for this outfit, or the preference (a "mix" user always picks a version)
        version = details.get('fixed_version', preference)
        chosen = {}
        for slot, item in database.get_fixed_outfit(details['occasion'], version):
            chosen[slot] = item
        notes = []
    else:
        chosen, notes = outfit.build_outfit(details, preference, database.get_catalogue(),
                                            database.get_profile_scores())
    state['outfit'] = chosen
    state['mode'] = Mode.HAPPY
    state['misses'] = 0
    return outfit.show_outfit(chosen, notes)


# Save the outfit and go back to normal chat. No more outfit offers this session (decision 34)
def save_outfit(state, opening):
    details = state['details']
    # Fixed outfits don't depend on the weather, so it may not be known
    database.save_outfit(details['occasion'], details.get('weather') or 'any', state['outfit'])
    state['mode'] = Mode.NORMAL
    state['details'] = {}
    state['outfit'] = None
    state['outfit_made'] = True
    state['offer_count'] = 0
    return opening + " Can I help you with anything else?"


# Happy with outfit state: the bot showed the outfit and asked "Happy with this, or want to swap something?"
def happy_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    chosen = state['outfit']
    fixed = state['details']['occasion'] not in word_lists.occasion_dress_codes
    # Cancel: leave without saving
    if answer in word_lists.cancel_words:
        return stop_outfit(state)
    # Help: say what each answer does (contextual help, Lecture 11)
    if answer in word_lists.help_words:
        return ("Bot: Say yes and I'll save this outfit, or tell me which part to swap, e.g. the shoes.\n"
                + outfit.happy_question)
    # Yes: done, so the outfit is saved automatically (decision 32: no separate "shall I save?")
    if answer in word_lists.yes_words:
        return save_outfit(state, "Bot: Great, I've saved this outfit for you.")
    slot = outfit.find_slot(user_input)
    if slot is not None or answer in word_lists.no_words or answer in word_lists.swap_words:
        # Fixed outfits are a set, so they can't be swapped
        if fixed:
            return "Bot: Sorry, this outfit is a set, so its items can't be swapped.\n" + outfit.happy_question
        # A plain no or "swap": ask which part
        if slot is None:
            return outfit.which_slot_question(chosen)
        if slot not in chosen:
            return (f"Bot: There's no {word_lists.slot_names[slot]} in this outfit.\n"
                    + outfit.which_slot_question(chosen))
        details = state['details']
        preference = details.get('clothing', database.get_clothing_preference())
        options = outfit.alternatives(slot, chosen[slot], details, preference, database.get_catalogue(),
                                      database.get_profile_scores())
        # Nothing else fits: say so and stay here (choose swap is never entered)
        if not options:
            return (f"Bot: Sorry, nothing else fits this outfit for the {word_lists.slot_names[slot]}.\n"
                    + outfit.happy_question)
        state['mode'] = Mode.CHOOSE_SWAP
        state['swap_slot'] = slot
        state['swap_options'] = options
        state['misses'] = 0
        return outfit.swap_list(slot, chosen[slot], options)
    # Not understood: reprompt with an example; on the 3rd miss the outfit is saved, because it's complete
    # and the user didn't reject it (decision 34)
    state['misses'] += 1
    if state['misses'] < 3:
        return "Bot: Sorry, I didn't catch that. Happy with this outfit? Say yes, or tell me what to swap, e.g. the shoes."
    return save_outfit(state, "Bot: I'll save this one for you, you can always ask for another.")


# Choose swap state: the bot listed up to 5 other items for one slot and asked which one
def choose_swap_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    slot = state['swap_slot']
    options = state['swap_options']
    chosen = state['outfit']
    current = chosen[slot]
    if answer in word_lists.cancel_words:
        return stop_outfit(state)
    if answer in word_lists.help_words:
        return ("Bot: Say the number or the name of the one you'd like, or none to keep the current one.\n"
                + outfit.swap_list(slot, current, options))
    # Keep the current item: back to "Happy with this?"
    if answer in word_lists.keep_words or answer in word_lists.no_words:
        state['mode'] = Mode.HAPPY
        state['misses'] = 0
        return f"Bot: No problem, I'll keep the {current}.\n" + outfit.happy_question
    # Picked by number or name: swap it in and show the updated outfit
    picked = outfit.pick_option(user_input, options)
    if picked:
        chosen[slot] = picked
        state['mode'] = Mode.HAPPY
        state['misses'] = 0
        return outfit.show_outfit(chosen, [])
    # A different part instead ("actually, different shoes"): handle it as a swap request from "Happy with this?"
    other_slot = outfit.find_slot(user_input)
    if other_slot is not None and other_slot != slot:
        state['mode'] = Mode.HAPPY
        state['misses'] = 0
        return happy_state(user_input, state)
    # Not understood: reprompt with the list; on the 3rd miss keep the current item
    state['misses'] += 1
    if state['misses'] < 3:
        return "Bot: Sorry, I didn't catch that.\n" + outfit.swap_list(slot, current, options)
    state['mode'] = Mode.HAPPY
    state['misses'] = 0
    return f"Bot: Sorry, I'm still not sure, so I'll keep the {current}.\n" + outfit.happy_question


# ---------------------------------------------------------------------------
# Saved outfits (step 6): show, filter and delete
# ---------------------------------------------------------------------------

# The saved outfits that match the request's filters (occasion and/or item), each with its number,
# and how the filter is said ("work", "navy blazer", or '' with no filter)
def matching_outfits(user_input):
    catalogue = database.get_catalogue()
    occasion = outfit.find_details(user_input).get('occasion')
    item_filter = outfit.find_item_filter(user_input, catalogue)
    matches = outfit.filter_outfits(database.get_saved_outfits(), occasion, item_filter, catalogue)
    return matches, occasion, outfit.filter_label(occasion, item_filter)


# Nothing saved (or nothing matching the filter): say so and offer to plan one. The offer state handles the reply,
# and a plain yes starts an outfit for the filtered occasion (context tracking, Lecture 13)
def nothing_saved(state, occasion, label):
    text = f"Sorry, you haven't saved any {label} outfits yet." if label else "You haven't saved any outfits yet."
    state['mode'] = Mode.OFFER
    state['offer_details'] = {'occasion': occasion} if occasion else {}
    return f"Bot: {text} Would you like to plan one?"


# The numbered list: the 5 newest matches, or all of them if the request says "all".
# Returns the text and the (number, outfit) pairs shown
def outfit_list(user_input, matches, label):
    show_all = 'all' in user_input.lower().strip(' ?!.').split()
    shown = matches if show_all else matches[:5]
    kind = f"{label} outfits" if label else "outfits"
    if len(shown) < len(matches):
        lines = [f"Bot: Here are your {len(shown)} most recent {kind}:"]
    else:
        lines = [f"Bot: Here are your saved {kind}:"]
    for number, saved in shown:
        lines.append(outfit.saved_line(number, saved))
    if len(shown) < len(matches):
        all_request = f"show all my {label} outfits" if label else "show all"
        lines.append(f"Bot: You have {len(matches)} saved {kind}. Say \"{all_request}\" to see them all.")
    return '\n'.join(lines), shown


# show_outfits: list the saved outfits, newest first, filtered by occasion or item (decision 32, 28 Nov)
def show_outfits_handler(user_input:str, state, in_task=False):
    matches, occasion, label = matching_outfits(user_input)
    if not matches:
        # In the middle of a task the offer would make no sense, so it only says what's missing
        if in_task:
            return f"Bot: Sorry, you haven't saved any {label} outfits yet." if label else "Bot: You haven't saved any outfits yet."
        return nothing_saved(state, occasion, label)
    text, shown = outfit_list(user_input, matches, label)
    return text


# Ask to confirm a delete, naming the outfit in full, because it can't be undone (explicit confirmation, Lecture 11)
def ask_delete(state, number, saved):
    state['mode'] = Mode.CONFIRM_DELETE
    state['delete_target'] = (number, saved)
    state['misses'] = 0
    return f"Bot: Delete outfit {number} ({outfit.saved_description(saved)})? This can't be undone."


# delete_outfit: "delete outfit 2" goes straight to the confirmation; otherwise the (filtered) list is shown
# and the user picks one. With only one match there's nothing to choose, so it's confirmed straight away
def delete_outfit_handler(user_input:str, state):
    saved_outfits = database.get_saved_outfits()
    if not saved_outfits:
        return "Bot: You haven't saved any outfits yet."
    number = outfit.find_number(user_input, list(range(1, len(saved_outfits) + 1)))
    if number is not None:
        return ask_delete(state, number, saved_outfits[number - 1])
    matches, occasion, label = matching_outfits(user_input)
    if not matches:
        return nothing_saved(state, occasion, label)
    if len(matches) == 1:
        return ask_delete(state, matches[0][0], matches[0][1])
    text, shown = outfit_list(user_input, matches, label)
    state['mode'] = Mode.CHOOSE_DELETE
    state['listed'] = shown
    state['misses'] = 0
    return text + "\nBot: Which one should I delete? Say its number, or none to keep them all."


# Leave the delete without deleting anything
def keep_outfits(state, text):
    state['mode'] = Mode.NORMAL
    state['listed'] = []
    state['delete_target'] = None
    return text


# Choose delete state: the bot listed the outfits and asked which one to delete
def choose_delete_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    numbers = [number for number, saved in state['listed']]
    if answer in word_lists.cancel_words or answer in word_lists.keep_words or answer in word_lists.no_words:
        return keep_outfits(state, "Bot: No problem, I haven't deleted anything.")
    if answer in word_lists.help_words:
        return (f"Bot: Say the number of the outfit to delete, e.g. {numbers[0]}, or none to keep them all.")
    number = outfit.find_number(user_input, numbers)
    if number is not None:
        for listed_number, saved in state['listed']:
            if listed_number == number:
                return ask_delete(state, number, saved)
    # Not understood: reprompt with the numbers; the 3rd miss keeps everything (escalating reprompts, Lecture 11)
    state['misses'] += 1
    if state['misses'] < 3:
        return f"Bot: Sorry, I didn't catch that. Which one should I delete: {outfit.join_or([str(n) for n in numbers])}? Or say none."
    return keep_outfits(state, "Bot: Sorry, I'm still not sure, so I haven't deleted anything.")


# Confirm delete state: the bot asked "Delete outfit 2 (...)? This can't be undone."
def confirm_delete_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    number, saved = state['delete_target']
    if answer in word_lists.cancel_words or answer in word_lists.no_words:
        return keep_outfits(state, "Bot: No problem, I've kept it.")
    if answer in word_lists.help_words:
        return "Bot: Say yes to delete it, or no to keep it."
    if answer in word_lists.yes_words:
        database.delete_outfit(saved['id'])
        return keep_outfits(state, f"Bot: Done, I've deleted outfit {number}.")
    state['misses'] += 1
    if state['misses'] < 3:
        return f"Bot: Sorry, should I delete outfit {number}? Please answer yes or no."
    return keep_outfits(state, "Bot: Sorry, I'm still not sure, so I've kept it.")


# Stuck state: after 3 misses the bot asked "Shall we skip this, or stop?" (decision 34).
# What skip and a valid answer mean depends on where it got stuck (state['stuck_from'])
def stuck_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    origin = state['stuck_from']
    details = state['details']
    asking = state['asking']
    # Stop: leave the task
    if answer in word_lists.cancel_words:
        return stop_outfit(state)
    # Help: say what each answer does, then ask again (contextual help, Lecture 11)
    if answer in word_lists.help_words:
        return ("Bot: Say skip and I'll go with what's suggested, say stop to leave the outfit, "
                "or just answer the question.\n" + stuck_question(state))
    # Skip ("yes" to "shall we skip?" counts too). Checked before no_words, which also holds "skip"
    if answer in word_lists.skip_words or answer in word_lists.yes_words:
        state['misses'] = 0
        if origin == Mode.CONFIRM or origin == Mode.WHICH_DETAIL:
            # Go ahead with the details as they are, like a "yes" to the confirmation
            state['mode'] = Mode.CONFIRM
            return confirm_state('yes', state)
        elif origin == Mode.STYLE_CHECK:
            # Keep the user's own style: the bot only suggested, it doesn't overrule them
            details['style_confirmed'] = True
            return f"Bot: No problem, I'll keep {details['dress_code']}.\n" + continue_outfit(state)
        # A question: use its default and say so (implicit confirmation, Lecture 11).
        # Set directly, not through fill_details, so a default clothing preference is never saved
        phrase = outfit.default_phrase(asking, details)
        details[asking] = outfit.skip_default(asking, details)
        # The default occasion comes with its dress code ("everyday casual"), unless one was given
        if asking == 'occasion' and details.get('dress_code') is None:
            details['dress_code'] = outfit.skip_default('dress_code', details)
        return f"Bot: No problem, I'll assume {phrase}.\n" + continue_outfit(state)
    # A valid answer after all: go back to the state it came from with no misses, and let that state handle it
    found = outfit.find_details(user_input)
    if origin == Mode.COLLECTING and found:
        state['mode'] = Mode.COLLECTING
        state['misses'] = 0
        return collecting_state(user_input, state)
    if origin == Mode.CONFIRM and (found or answer in word_lists.no_words):
        state['mode'] = Mode.CONFIRM
        state['misses'] = 0
        return confirm_state(user_input, state)
    if origin == Mode.WHICH_DETAIL and (found or outfit.find_detail_name(user_input)
                                        or answer in word_lists.restart_words):
        state['mode'] = Mode.WHICH_DETAIL
        state['misses'] = 0
        return which_detail_state(user_input, state)
    if origin == Mode.STYLE_CHECK and (found or answer in word_lists.no_words):
        state['mode'] = Mode.STYLE_CHECK
        state['misses'] = 0
        return style_check_state(user_input, state)
    # Still unclear: stop the task, so the bot never loops forever
    stop_outfit(state)
    return "Bot: Sorry, I'm still not sure, so I've stopped planning the outfit. Ask me for an outfit any time to start again."
        




# ---------------------------------------------------------------------------
# Main loop (dialogue manager)
# ---------------------------------------------------------------------------

def main():
    # Build the database tables and fill the catalogue from the CSVs before chatting
    database.setup_database()
    # Dictionary which holds the current state information
    state = {
        'mode':Mode.NORMAL,
        'details':{},
        'misses':0,
        'offer_count':0,
        'asking': None,
        'outfit_made': False,
        'suggested_styles':[],
        'outfit': None,
        'swap_slot':None,
        'swap_options':[],
        'stuck_from': None,
        'offer_details': {},
        'listed': [],
        'delete_target': None
        }
    # The bot speaks first: greets a returning user by name, or asks a new user for their name
    print(greeting_handler(""))
    print("Bot: " + offer_question)
    state['mode'] = Mode.OFFER
    while True:
        user_input = input('You: ').strip()
        # Empty input (just Enter or spaces): reprompt instead of searching for nothing
        if not user_input:
            print("Bot: Sorry, I didn't catch that. Type \"help\" to see what I can do.")
            continue
        if user_input.lower() == 'exit':
            print('Bot: Goodbye!')
            break
        if state['mode'] == Mode.NORMAL:
            print(normal_state(user_input,state))
        elif state['mode'] == Mode.OFFER:
            print(offer_state(user_input,state))
        elif state['mode'] == Mode.COLLECTING:
            print(collecting_state(user_input,state))
        elif state['mode'] == Mode.CONFIRM:
            print(confirm_state(user_input,state))
        elif state['mode'] == Mode.STYLE_CHECK:
            print(style_check_state(user_input,state))
        elif state['mode'] == Mode.STUCK:
            print(stuck_state(user_input,state))
        elif state['mode'] == Mode.WHICH_DETAIL:
            print(which_detail_state(user_input,state))
        elif state['mode'] == Mode.HAPPY:
            print(happy_state(user_input,state))
        elif state['mode'] == Mode.CHOOSE_SWAP:
            print(choose_swap_state(user_input,state))
        elif state['mode'] == Mode.CHOOSE_DELETE:
            print(choose_delete_state(user_input,state))
        elif state['mode'] == Mode.CONFIRM_DELETE:
            print(confirm_delete_state(user_input,state))

if __name__ == '__main__':
    main()
