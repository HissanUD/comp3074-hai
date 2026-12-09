# The main logic for the chatbot. It contains:
# - the settings and parameters used for the similarity scores
# - the logic for answering user questions from the QA dataset
# - intent matching and routing, which decides what each input is asking for
# - the handlers for identity (the user's name), small talk and help
# - the dialogue state machine: every state of the outfit task (collecting the details, style check,
#   confirmation, changing a detail, stuck, suggesting, swapping, saving) and the saved-outfit states
# - the main loop, which sends each input to the current state.

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import csv
import random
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

# These are the thresholds for the QA search: how high the cosine similarity score of a match must be before the chatbot
# trusts it. Having 2 thresholds makes it so the bot has 3 confidence levels: if the similarity score is at or above
# the upper threshold the bot will answer immediately, if it's only at or above the lower threshold the bot will ask the user
# if that's what they meant before answering, and if it's below the lower threshold the bot will say it doesn't
# know the answer and ask the user to rephrase.
upper_search_threshold = 0.75
lower_search_threshold = 0.5

# The intent threshold is used for intent matching. In the function match_intent, if a phrase scores at or above the
# intent threshold, the input goes to that intent; below that score, it gets sent to the QA search instead.
# It's separate from the QA thresholds, as intent scores behave differently from QA scores: the phrases are short,
# stop words are kept and there is no TF-IDF, so the same number does not mean the same thing.
intent_threshold = 0.5

# ---------------------------------------------------------------------------
# Loading the data
# ---------------------------------------------------------------------------
# The folder this file is in, so the data files are found wherever the chatbot is run from
this_path = os.path.dirname(__file__)

# Filled from the CSV files below. questions[i] and answers[i] are one QA pair,
# and intents[i] is the intent that the example phrase phrases[i] belongs to.
questions = []
answers = []
intents = []
phrases = []

# The outfit offer, stored once because it's used at start-up and again every 3 inputs.
offer_question = "Would you like to plan an outfit today?"
with open(f"{this_path}/data/COMP3074-CW1-Dataset.csv",newline='',encoding='UTF-8') as csv_file:
    reader= csv.DictReader(csv_file)
    for row in reader:
        questions.append(row['Question'])
        answers.append(row['Answer'])

with open(f"{this_path}/data/intents.csv",newline='',encoding='UTF-8') as csv_file:
    reader= csv.DictReader(csv_file)
    for row in reader:
        intents.append(row['Intent'])
        phrases.append(row['Phrase'])

# The set_name example phrases ("my name is", "call me"...), used to find where the name starts in the input.
# Sorted longest first, so "you can call me Sam" matches "you can call me" before "call me".
name_triggers = [phrase for i, phrase in enumerate(phrases) if intents[i] == 'set_name']
name_triggers.sort(key=len, reverse=True)


# ---------------------------------------------------------------------------
# Dialogue state names
# ---------------------------------------------------------------------------
# Every state the conversation can be in. state['mode'] always holds one of these, and main() uses it to send
# each input to the right state function. An Enum, so a typo in a state name raises an error straight away.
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
    CONFIRM_LEAVE = 'confirm leave'


# ---------------------------------------------------------------------------
# Vector spaces
# ---------------------------------------------------------------------------
# Bag of words for the QA search: counts the words left after preprocess, then TF-IDF weights them,
# so rare words count more than common ones; sublinear_tf uses log counts so a repeated word doesn't dominate.
vectorizer = CountVectorizer(analyzer=preprocessing.preprocess)
tf_transformer = TfidfTransformer(use_idf=True,sublinear_tf=True)

# A separate bag of words for intent matching, using preprocess_intent so stop words are kept.
# Plain counts, no TF-IDF: the phrases are short, so almost every word appears once anyway.
intent_vectorizer = CountVectorizer(analyzer=preprocessing.preprocess_intent)

# One TF-IDF vector per QA question, built once at start-up and compared with each user question.
questions_matrix_raw = vectorizer.fit_transform(questions)
questions_matrix = tf_transformer.fit_transform(questions_matrix_raw).toarray()
number_of_docs = len(questions_matrix)

# One count vector per intent example phrase, compared with each input in search_intents.
intents_matrix = intent_vectorizer.fit_transform(phrases).toarray()
number_intents = len(intents_matrix)


# ---------------------------------------------------------------------------
# Question answering
# ---------------------------------------------------------------------------

# Used by search_docs(): turns the user's question into a TF-IDF vector, the same kind of vector each QA question
# was turned into at start-up, so the two can be compared.
def process_search(q):
    q_arr = [q]
    # transform, not fit_transform, so the question keeps the vocabulary and IDF weights learned from the dataset.
    matrix = vectorizer.transform(q_arr)
    tf_matrix = tf_transformer.transform(matrix).toarray()
    return tf_matrix[0]

# Used by route() and question_handler(): compares the user input to all the different questions from the dataset
# and returns the similarity scores.
def search_docs(q):
    search = process_search(q)
    # If none of the question's words are in the dataset's vocabulary, the vector is all zeros and cosine would
    # divide by zero, so every score is 0 instead (decision 7).
    if not search.any():
        return [0.0]*number_of_docs
    else:
        # 1 - cosine distance is the cosine similarity; dataset questions with an all-zero vector also score 0.
        similarity_scores = [1-spatial.distance.cosine(search,doc) if doc.any() else 0.0 for doc in questions_matrix]
        return similarity_scores

# Used by route() and question_handler(): sorts the similarity scores (for QA or intents) and returns the top match
# as an (index, score) pair, so the caller can look up the matching answer or intent by its index.
def rank_search(similarity_scores):
    ranked = list(enumerate(similarity_scores))
    ranked.sort(key=lambda score: score[1], reverse=True)
    return ranked[0]

# Used by answer_question(): puts the top QA match into one of the 3 confidence levels from its score,
# 'answer', 'confirm' or 'reject' (three-tiered confidence, Lecture 11).
def does_result_pass_threshold(result):
    if result[1]>=upper_search_threshold:
        return 'answer'
    elif result[1]>=lower_search_threshold and result[1]<upper_search_threshold:
        return 'confirm'
    else:
        return 'reject'

# Used by question_handler(): builds the reply for the top QA match, depending on its confidence level.
# A confident match is answered straight away; a less confident one is checked with the user first; a weak one
# gets an apology that suggests rephrasing or "help", without blaming the user (error handling, Lecture 11).
def answer_question(top_doc):
    level = does_result_pass_threshold(top_doc)
    if level == 'answer':
        answer = f"Bot: {answers[top_doc[0]]}"
    elif level == 'confirm':
        # Shows the matched dataset question, so the user can see what the bot understood (explicit confirmation).
        # The reply is read straight away, so it isn't routed as a new input.
        print(f"Bot: Is this what you mean? '{questions[top_doc[0]]}'")
        confirmation = input("You: ").strip().lower()
        if is_yes(confirmation.strip(' ?!.')):
            answer = f"Bot: {answers[top_doc[0]]}"
        else:
            answer = "Bot: Sorry about that. Could you try rewording your question?"
    else:
        answer = "Bot: Sorry, I don't know the answer to that. Try rephrasing it, or type \"help\" to see what I can do."
    return answer


# ---------------------------------------------------------------------------
# Intent matching and routing
# ---------------------------------------------------------------------------

# Used by search_intents(): returns the input as a count vector, so it can be compared with the intent phrases' vectors.
def process_intent(q):
    q_arr = [q]
    # intent_vectorizer runs preprocess_intent() on the input, because of this stop words are kept.
    # The counts aren't TF-IDF weighted, as the intent phrases are short.
    matrix = intent_vectorizer.transform(q_arr).toarray()
    return matrix[0]

# Used by route(): runs process_intent to get the count vector and gets the cosine similarity between the input
# and all the intent phrases, then returns a list with all the similarity scores.
def search_intents(q):
    search = process_intent(q)
    # If none of the input's words are in the intent vocabulary, the vector is all zeros and cosine would
    # divide by zero, so every phrase scores 0 instead.
    if not search.any():
        return [0.0]*len(intents)
    else:
        similarity_scores = [1-spatial.distance.cosine(search,doc) if doc.any() else 0.0 for doc in intents_matrix]
        return similarity_scores

# Used by route(): top_doc is the (index, score) of the most similar phrase from the intents.csv dataset
# to the user input. If the score is at or above the intent threshold, the function looks up the intent
# for that phrase; if not, it returns 'question', so the input goes to QA.
def match_intent(top_doc):
    intent = ""
    if top_doc[1]>=intent_threshold:
        intent = intents[top_doc[0]]
    else:
        return 'question'
    return intent

# Used by route(): takes the user input, preprocesses it using the intent version, and then makes a list
# of the tokens that are not in the intent vocabulary and returns how many there are. Many unknown words
# suggest the input is a factual question rather than an intent, so route() sends inputs with 2 or more to QA.
def count_unknown_words(user_input):
    tokens = preprocessing.preprocess_intent(user_input)
    unknown = [token for token in tokens if token not in intent_vectorizer.vocabulary_]
    return len(unknown)


# Used by route(): sets the similarity score of every phrase of one intent to 0.0, so that intent can't be chosen.
def switch_off(intent_name, sim_scores):
    new_scores = []
    for i, score in enumerate(sim_scores):
        if intents[i] == intent_name:
            new_scores.append(0.0)
        else:
            new_scores.append(score)
    return new_scores

# Used by normal_state(), offer_state() and collecting_state(): takes the user input and decides which intent it's
# for. First it uses keyword rules to switch off the intents that can't apply (their similarity scores go to 0.0),
# then the best remaining phrase is turned into an intent and compared with the QA dataset.
def route(user_input):
    # First runs search_intents() to get the intent similarity scores, then lowercases the input.
    sim_scores = search_intents(user_input)
    text = user_input.lower()
    # Checks if it contains any words that might imply the user wants to delete an outfit and the word outfit,
    # if it passes both checks it will return 'delete_outfit'. If there are no delete words, it changes the sim
    # scores for the intent delete_outfit to 0.0 and leaves the other scores the same.
    has_delete_word = any(text.find(word) != -1 for word in word_lists.delete_words)
    if has_delete_word and text.find('outfit') != -1:
        return 'delete_outfit'
    if not has_delete_word:
        sim_scores = switch_off('delete_outfit', sim_scores)
    # Checks if the input contains any word that might imply the user wants to tell or change their name, then does
    # the same but with words implying the user wants to talk about their mood, and if the prompt is about an outfit
    # (an outfit word or an outfit detail). If the input is a mood statement about the user ("I am tired") with no
    # name word and nothing about an outfit, it returns 'small_talk_mood'.
    has_name_word = any(text.find(word) != -1 for word in word_lists.name_words)
    has_mood_word = find_mood(user_input) != 'mood_neutral'
    has_outfit_word = text.find('outfit') != -1 or text.find('wear') != -1
    about_outfit = has_outfit_word or outfit.find_details(user_input) != {}
    starts_like_mood = any(text.strip().find(start) == 0 for start in word_lists.mood_starts)
    if has_mood_word and starts_like_mood and not has_name_word and not about_outfit:
        return 'small_talk_mood'
    # Unless the input contains a name trigger phrase ("call me", "my name is"...), it switches the set_name
    # scores to 0, so something like "I am tired" cannot rename the user.
    has_name_trigger = any(text.find(trigger) != -1 for trigger in name_triggers)
    if not has_name_trigger:
        sim_scores = switch_off('set_name', sim_scores)
    # The input's words without punctuation, with a space at each end, so the guard check below only
    # matches whole words (" you " is found in " who are you ", but " u " isn't found in " who is a uruguayan ").
    clean_words = [word.strip(' ?!.,') for word in text.split()]
    words = ' ' + ' '.join(clean_words) + ' '
    # Intent guards: each intent in intent_guard_words needs at least one of its words in the input
    # (e.g. ask_name needs "name"), or its phrases score 0. This stops matches on function words alone, like
    # "who is a singer" matching "who am i". An outfit request also passes if it contains an outfit detail.
    for guarded, guard_words in word_lists.intent_guard_words.items():
        has_guard_word = any(words.find(' ' + word + ' ') != -1 for word in guard_words)
        if guarded == 'outfit' and about_outfit:
            has_guard_word = True
        if not has_guard_word:
            sim_scores = switch_off(guarded, sim_scores)
    # Finally, the best remaining phrase is turned into an intent by match_intent(). An outfit request is returned
    # straight away, so it beats QA.
    top_intent = rank_search(sim_scores)
    intent = match_intent(top_intent)
    if intent == 'outfit':
        return 'outfit'
    # Otherwise the input is compared with the QA dataset: if the best QA question scores at least as high as the
    # best intent phrase, it's a question, unless the intent match was exact (1.0).
    else:
        qa_sim_scores = search_docs(user_input)
        top_search = rank_search(qa_sim_scores)
        unknown_words_allowed = ['set_name', 'outfit', 'show_outfits', 'delete_outfit', 'small_talk_mood', 'help']
        if top_search[1] >= top_intent[1] and top_intent[1] < 1.0:
            return 'question'
        # It's also a question if it has 2 or more unknown words, except for intents whose inputs naturally contain
        # unknown words (names, filters, moods, long help requests).
        elif count_unknown_words(user_input) >= 2 and intent not in unknown_words_allowed:
            return 'question'
        # If none of these apply, the matched intent is returned.
        else:
            return intent


# ---------------------------------------------------------------------------
# Handlers: identity
# ---------------------------------------------------------------------------
# Used by run_intent() and ask_for_name(): finds the name in a name statement ("call me Sam", "my name is Sam"),
# saves it and greets the user with it. If no name follows the trigger phrase, it asks for the name instead.
def set_name_handler(user_input:str):
    name = ""
    # The name is everything after the trigger phrase. The triggers are sorted longest first, so
    # "you can call me Sam" is cut after "you can call me", not after "call me".
    for trigger in name_triggers:
        pos = user_input.lower().find(trigger)
        if pos != -1:
            name = user_input[pos+len(trigger):]
            name = name.strip(" .,!?")
            break
    if name:
        # Only the first letter is capitalised, so "bob" becomes "Bob" but "McLean" stays as it is.
        name = name[0].upper() + name[1:]
        database.save_user_name(name)
        return f"Bot: Nice to meet you, {name}!"
    else:
        return "Bot: Sorry, I didn't catch your name. What should I call you?"

# Used by ask_name_handler() and greeting_handler(): asks the user for their name and reads the reply straight
# away, then saves the name. The reply can be just a name ("Sam"), a name statement ("call me Sam") or a
# sentence with an introduction ("hi mate, I'm Sam").
def ask_for_name(question:str):
    reply = input(f"{question}\nYou: ").strip()
    if any(trigger in reply.lower() for trigger in name_triggers):
        return set_name_handler(reply)
    # Looks for an introduction ("i'm", "i am", "it's", "this is"...) and keeps only the words after it, so
    # "Hi mate im Bob" gives "Bob". Spaces around the reply make it match whole words only.
    padded = ' ' + reply.lower() + ' '
    intro_found = False
    intros = sorted(word_lists.name_intro_words, key=len, reverse=True)
    for intro in intros:
        position = padded.find(' ' + intro + ' ')
        if position != -1:
            reply = reply[position + len(intro):]
            intro_found = True
            break
    # A longer reply with no introduction probably isn't just a name, so the bot asks once more
    # instead of saving a whole sentence as the name.
    if not intro_found and len(reply.split()) > 2:
        reply = input("Bot: Sorry, what should I call you? Just your name is fine.\nYou: ").strip()
    name = reply.strip(" .,!?")
    if name:
        name = name[0].upper() + name[1:]
        database.save_user_name(name)
        return f"Bot: Nice to meet you, {name}!"
    else:
        return "Bot: No problem! You can tell me later by saying \"call me ...\"."

# Used by run_intent(): tells the user their saved name, or asks for it if the bot doesn't know it yet.
def ask_name_handler(user_input:str):
    name = database.get_user_name()
    if name:
        return f"Bot: Your name is {name}."
    else:
        return ask_for_name("Bot: I don't know your name yet. What should I call you?")

# Used by run_intent() and main() at start-up: greets a returning user by name, or asks a new user for theirs.
def greeting_handler(user_input:str):
    name = database.get_user_name()
    if name:
        return f"Bot: Hello again, {name}!"
    else:
        return ask_for_name("Bot: Hello! What's your name?")

# ---------------------------------------------------------------------------
# Handlers: small talk
# ---------------------------------------------------------------------------
# Used by route() and small_talk_handler(): finds the first mood word in the input and returns 'mood_positive',
# 'mood_negative', or 'mood_neutral' if there is no mood word.
def find_mood(user_input:str):
    # The words aren't lemmatised, because the lemmatiser turns "exhausted" into "exhaust" and "bored" into "bore".
    tokens = preprocessing.word_tokenize(user_input.lower())
    for position, token in enumerate(tokens):
        if token in word_lists.positive_mood_words or token in word_lists.negative_mood_words:
            positive = token in word_lists.positive_mood_words
            # A negation up to 2 words before the mood word flips it ("not good", "not feeling great", "not bad").
            if position >= 2:
                start = position - 2
            else:
                start = 0
            before = tokens[start:position]
            if any(word in word_lists.mood_negations for word in before):
                positive = not positive
            if positive:
                return 'mood_positive'
            else:
                return 'mood_negative'
    return 'mood_neutral'

# Used by run_intent(): picks a random reply for any small talk intent and fills in the user's name.
def small_talk_handler(intent:str, user_input:str):
    name = database.get_user_name()
    # What goes in the reply's {name} gap: ", Bob" if the name is known, otherwise nothing.
    if name:
        name_part = f", {name}"
    else:
        name_part = ""
    # For the mood intent, find_mood() chooses the positive, negative or neutral replies.
    if intent == 'small_talk_mood':
        topic = find_mood(user_input)
    else:
        topic = intent
    reply = random.choice(word_lists.small_talk_replies[topic])
    return reply.format(name=name_part)

# ---------------------------------------------------------------------------
# Handlers: help and questions
# ---------------------------------------------------------------------------
# Used by run_intent(): lists everything the bot can do, each with an example the user can copy, and uses the
# name if it's known.
def help_handler(user_input:str):
    name = database.get_user_name()
    if name:
        opening = f"Here's what I can do, {name}:"
    else:
        opening = "Here's what I can do:"
    return (f"Bot: {opening}\n"
            "  - Plan an outfit, e.g. \"I need an outfit for work\"\n"
            "  - See your saved outfits, e.g. \"show my outfits\"\n"
            "  - Delete a saved outfit, e.g. \"delete an outfit\"\n"
            "  - Answer questions, e.g. \"What are stocks and bonds?\"\n"
            "  - Remember your name, e.g. \"call me Sam\"\n"
            "  - Tell you your name, e.g. \"What is my name?\"\n"
            "  - Have a chat, e.g. \"How are you?\"\n"
            "  - Type \"help\" at any time to see this again, or \"exit\" to leave.")

# Used by run_intent(): finds the most similar question in the QA dataset and replies based on how confident
# the match is (answer_question()).
def question_handler(user_input:str):
    top_doc = rank_search(search_docs(user_input))
    return answer_question(top_doc)


# ---------------------------------------------------------------------------
# Outfit task: moving to the next step
# ---------------------------------------------------------------------------
# Used by normal_state(), offer_state() and every outfit state whenever the details change: decides the next step
# of the task, switches the mode to match, and returns what the bot says. A dress code that doesn't suit the occasion
# goes to the style check first; if nothing is missing, the bot confirms the details; otherwise it asks the next one.
def continue_outfit(state):
    # True if no details have been collected yet, so the first question gets "First,".
    first = not state['details']
    # Caught before any more questions, so the user isn't asked more on top of a mismatch.
    better = outfit.better_styles(state['details'])
    if better:
        state['mode'] = Mode.STYLE_CHECK
        state['suggested_styles'] = better
        state['misses'] = 0
        return outfit.style_check_question(state['details'])
    saved = database.get_clothing_preference()
    detail = outfit.next_missing(state['details'], saved)
    # Everything is known, so the details are repeated back for a yes or no (explicit confirmation, Lecture 11).
    if detail is None:
        state['mode'] = Mode.CONFIRM
        state['asking'] = None
        state['misses'] = 0
        return outfit.confirmation_for(state['details'], saved)
    else:
        state['mode'] = Mode.COLLECTING
        # So collecting_state() knows which question the next input answers.
        state['asking'] = detail
        # A new question, so the escalating reprompts start again.
        state['misses'] = 0
        question = outfit.question_for(detail, state['details'])
        # Conversational markers (Lecture 11): weather and fixed_version are always the last questions.
        if detail in ['weather', 'fixed_version']:
            question = outfit.with_marker(question, 'Last question:')
        elif first:
            question = outfit.with_marker(question, 'First,')
        return question


# ---------------------------------------------------------------------------
# Running an intent
# ---------------------------------------------------------------------------
# Used by normal_state() and collecting_state(): sends a non-outfit intent to its handler and returns the reply.
# It's kept separate from normal_state(), so the outfit task can answer a side request ("what's my name?")
# without running the outfit offer counter. Anything that isn't a known intent is a question for QA.
def run_intent(intent, user_input):
    if intent == 'greeting':
        return greeting_handler(user_input)
    elif intent == 'set_name':
        return set_name_handler(user_input)
    elif intent == 'ask_name':
        return ask_name_handler(user_input)
    elif intent in word_lists.small_talk_intents:
        return small_talk_handler(intent, user_input)
    elif intent == 'help':
        return help_handler(user_input)
    return question_handler(user_input)


# ---------------------------------------------------------------------------
# Dialogue states: normal and offer
# ---------------------------------------------------------------------------
# Used by every yes/no question (the confirm, style check, happy, stuck and delete states, QA's "Is this what you
# mean?" and closing the chat): True if the reply is a yes phrase or starts with one ("yes man", "looks good I guess").
def is_yes(answer):
    text = answer.replace(',', '')
    for phrase in word_lists.yes_words:
        if text == phrase:
            return True
        # The space after the phrase means "yesterday" doesn't count as starting with "yes".
        elif text.find(phrase + ' ') == 0:
            return True
    return False

# Used by normal_state() and main(): True if the reply is a no phrase or its first word is a no word
# ("no that is all", "nah, I'm fine").
def starts_with_no(answer):
    words = answer.split()
    if not words:
        return False
    else:
        first_word = words[0].strip(',.!')
        return answer in word_lists.no_words or first_word in word_lists.no_words

# Used by main() and offer_state(): handles every input when no task is running. A "no" closes the topic, the
# task intents (outfit, show and delete outfits) start their task, and everything else goes to run_intent(),
# with the outfit offer added every few inputs (decision 26).
def normal_state(user_input,state):
    # Answers a "no" to "anything else?" politely, instead of routing it like a normal input.
    if starts_with_no(user_input.lower().strip(' ?!.')):
        return "Bot: No problem! I'm here if you need anything else. Type \"exit\" whenever you want to leave."
    intent = route(user_input)
    if intent == 'outfit':
        # Keeps any details already given ("an outfit for a wedding"), so the bot doesn't ask for them again.
        found = outfit.find_details(user_input)
        state['details'] = found
        reply = continue_outfit(state)
        # Repeats the details back before the next question (implicit confirmation, Lecture 11).
        if found:
            return outfit.acknowledgement(found) + "\n" + reply
        else:
            return reply
    elif intent == 'show_outfits':
        return show_outfits_handler(user_input, state)
    elif intent == 'delete_outfit':
        return delete_outfit_handler(user_input, state)
    else:
        reply = run_intent(intent, user_input)
        state['offer_count'] += 1
        # The offer is only added after enough inputs, if no outfit has been made yet, and if the reply doesn't
        # already ask a question, so the bot never asks two at once (discoverability, Lecture 11).
        if state['offer_count'] >= state['offer_gap'] and not state['outfit_made'] and not reply.strip().endswith('?'):
            reply = reply + "\nBot: " + offer_question
            # The next input is the answer to the offer.
            state['mode'] = Mode.OFFER
        return reply

# Used by main(): handles the reply to the outfit offer. A yes starts the task, a no goes back to normal chat,
# details ("yes, for the gym") start the task with them, and anything else is answered by normal_state(),
# so the user doesn't have to answer the offer (Lecture 11).
def offer_state(user_input:str,state):
    answer = user_input.lower().strip()
    # Details the offer already knows, e.g. {'occasion': 'work'} after "You haven't saved any work outfits yet".
    # Emptied straight away, so they can't carry over to a later offer.
    known = state['offer_details']
    state['offer_details'] = {}
    if answer in word_lists.yes_words:
        state['details'] = known
        return continue_outfit(state)
    if answer:
        first_word = answer.split()[0].strip(',.!')
    else:
        first_word = ''
    if answer in word_lists.no_words or first_word in word_lists.no_words:
        state['mode'] = Mode.NORMAL
        state['offer_count'] = 0
        # After a no, the bot waits 6 inputs instead of 3 before offering again, so it doesn't feel pushy (decision 38).
        state['offer_gap'] = 6
        return "Bot: No problem, can I help you with anything else?"
    found = outfit.find_details(user_input)
    # Details in the reply ("a wedding") or a yes with more words ("yes please mate") also start the task.
    if found or first_word in word_lists.yes_words:
        if found:
            state['details'] = found
        else:
            state['details'] = known
        reply = continue_outfit(state)
        if found:
            return outfit.acknowledgement(found) + "\n" + reply
        else:
            return reply
    # An outfit request in other words ("help me pick something to wear") still starts the task.
    intent = route(user_input)
    if intent == 'outfit':
        state['details'] = outfit.find_details(user_input)
        return continue_outfit(state)
    # Anything else changes the topic, so it's answered as a normal input instead of being lost.
    else:
        state['mode'] = Mode.NORMAL
        state['offer_count'] = 0
        return normal_state(user_input,state)


# ---------------------------------------------------------------------------
# Outfit task: shared helpers
# ---------------------------------------------------------------------------
# Used by every outfit state when the user cancels, and by stuck_state() when it gives up: clears the task and goes
# back to normal chat, so the user can leave the task at any point (Lecture 11).
def stop_outfit(state):
    state['mode'] = Mode.NORMAL
    state['details'] = {}
    state['asking'] = None
    state['outfit'] = None
    # So the outfit isn't offered again straight after the user cancelled one.
    state['offer_count'] = 0
    return "Bot: No problem, I've stopped planning the outfit. What else can I help with?"


# Used by go_stuck() and stuck_state(): offers to skip or stop, worded for the state the user got stuck in, and says
# exactly what skipping will do (e.g. "I'll assume mild weather") before they choose (Lecture 11).
def stuck_question(state):
    origin = state['stuck_from']
    details = state['details']
    if origin == Mode.CONFIRM:
        return "Bot: Shall we skip this and go with these details, or stop?"
    elif origin == Mode.WHICH_DETAIL:
        return "Bot: Shall we skip this and go with the details as they are, or stop?"
    elif origin == Mode.STYLE_CHECK:
        return f"Bot: Shall we skip this and keep {details['dress_code']}, or stop?"
    else:
        return f"Bot: Shall we skip this question (I'll assume {outfit.default_phrase(state['asking'], details)}), or stop?"


# Used by every outfit state on the third miss in a row: the last step of the escalating reprompts (decision 31).
# It remembers which state the user was in, so stuck_state() can go back to it.
def go_stuck(state):
    state['stuck_from'] = state['mode']
    state['mode'] = Mode.STUCK
    return "Bot: Sorry, I'm still not sure.\n" + stuck_question(state)


# Used by collecting_state(), style_check_state(), confirm_state() and which_detail_state(): adds the details just
# found to the ones collected so far, and resets anything the new details affect.
def fill_details(found, state):
    details = state['details']
    # A new detail is added, and one already there is replaced ("actually it's cold" replaces "warm").
    for detail in found:
        details[detail] = found[detail]
    # A new occasion clears the old dress code, as it may not suit it (work -> gym), so it's asked again.
    if 'occasion' in found and 'dress_code' not in found:
        details['dress_code'] = None
    # A new occasion or dress code means the style check has to run again.
    if 'occasion' in found or 'dress_code' in found:
        details['style_confirmed'] = False
    # Saved straight away, so the clothing question is skipped in future sessions (personalisation, Lecture 11).
    if 'clothing' in found:
        database.save_clothing_preference(found['clothing'])


# ---------------------------------------------------------------------------
# Dialogue state: collecting the details
# ---------------------------------------------------------------------------
# Used by main(): handles every answer while the bot is asking an outfit question (state['asking'] says which).
# The checks go in order: cancel, help, saved outfits, details, side requests, and finally the escalating reprompts
# when the answer isn't understood (decision 31).
def collecting_state(user_input:str, state):
    asking = state['asking']
    details = state['details']
    answer = user_input.lower().strip(' ?!.')
    # Cancel is checked first, so the user can always leave the task (Lecture 11).
    if answer in word_lists.cancel_words:
        return stop_outfit(state)
    # Contextual help: lists the answers for the current question, then asks it again.
    elif answer in word_lists.help_words:
        return f"Bot: You can say {outfit.all_options(asking, details)}.\n" + outfit.question_for(asking, details)
    # Saved outfits can be shown mid-task, but deleting waits until this outfit is finished. Any other outfit
    # input carries on to the details check below.
    elif answer.find('outfit') != -1:
        saved_intent = route(user_input)
        if saved_intent == 'show_outfits':
            return show_outfits_handler(user_input, state, in_task=True) + "\n" + outfit.question_for(asking, details)
        elif saved_intent == 'delete_outfit':
            return ("Bot: You can delete a saved outfit once we've finished this one.\n"
                    + outfit.question_for(asking, details))
    found = outfit.find_details(user_input)
    # "menswear" for a fixed outfit is found as clothing, but it's stored as fixed_version so the user's
    # saved "mix" preference isn't overwritten.
    if asking == 'fixed_version' and found.get('clothing') in ['menswear', 'womenswear']:
        details['fixed_version'] = found['clothing']
        return outfit.acknowledgement({'fixed_version': found['clothing']}) + "\n" + continue_outfit(state)
    # Any details found are added, even ones for other questions (slot filling, Lecture 13).
    elif found:
        fill_details(found, state)
        # continue_outfit() resets the misses, but if the same question is still pending (a different detail
        # was given), the count carries on so the escalation doesn't start over.
        misses = state['misses']
        reply = continue_outfit(state)
        if state['mode'] == Mode.COLLECTING and state['asking'] == asking:
            state['misses'] = misses
        return outfit.acknowledgement(found) + "\n" + reply
    # A side request ("what's my name?") is answered, then the question is repeated, so the task isn't lost.
    # A 'question' isn't answered here, as an answer the bot doesn't understand usually routes to QA.
    intent = route(user_input)
    if intent not in ['question', 'outfit']:
        return run_intent(intent, user_input) + "\n" + outfit.question_for(asking, details)
    # Escalating reprompts (Lecture 11): each miss gives more help, and the third offers to skip or stop.
    state['misses'] += 1
    if state['misses'] == 1:
        return "Bot: Sorry, I didn't catch that. (Say \"stop\" to cancel.)\n" + outfit.question_for(asking, details)
    elif state['misses'] == 2:
        return f"Bot: Sorry, I still didn't catch that. You can say {outfit.all_options(asking, details)}."
    else:
        return go_stuck(state)


# ---------------------------------------------------------------------------
# Dialogue state: style check
# ---------------------------------------------------------------------------
# Used by main(): handles the answer to the style check. The user can switch to a suggested style, keep their own,
# or change another detail; the bot only suggests, so the choice stays with the user (Lecture 11).
def style_check_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    details = state['details']
    # The styles suggested by continue_outfit(), also joined into "a or b" for the replies.
    suggested = state['suggested_styles']
    options = ' or '.join(suggested)
    if answer in word_lists.cancel_words:
        return stop_outfit(state)
    elif answer in word_lists.help_words:
        return (f"Bot: Say {options} to change the style, or yes to keep {details['dress_code']}.\n"
                + outfit.style_check_question(details))
    found = outfit.find_details(user_input)
    # They pick one of the suggested styles.
    if found.get('dress_code') in suggested:
        details['dress_code'] = found['dress_code']
        return continue_outfit(state)
    # A yes, or repeating their own style, keeps it; style_confirmed stops them being asked again.
    elif is_yes(answer) or found.get('dress_code') == details['dress_code']:
        details['style_confirmed'] = True
        return continue_outfit(state)
    # A no with only one suggestion means they want that one; with two, the bot asks which.
    elif answer in word_lists.no_words:
        if len(suggested) == 1:
            details['dress_code'] = suggested[0]
            return continue_outfit(state)
        else:
            return f"Bot: No problem. Which one would you like: {options}?"
    # Other details ("actually it's for the gym") are added, and the check is redone if it's still needed.
    elif found:
        fill_details(found, state)
        return continue_outfit(state)
    # Not understood: the same reprompt twice, then the stuck state offers to skip or stop.
    state['misses'] += 1
    if state['misses'] < 3:
        return f"Bot: Sorry, I didn't catch that. Would you like {options}, or to keep {details['dress_code']}?"
    else:
        return go_stuck(state)


# ---------------------------------------------------------------------------
# Dialogue state: confirm details
# ---------------------------------------------------------------------------
# Used by main(): handles the answer to the confirmation. A yes suggests the outfit, a no asks which part is wrong,
# and a new detail ("no, it's for the gym") is changed straight away and confirmed again.
def confirm_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    # Rebuilt so it can be repeated in the help and reprompt replies.
    confirmation = outfit.confirmation_for(state['details'], database.get_clothing_preference())
    if answer in word_lists.cancel_words:
        return stop_outfit(state)
    elif answer in word_lists.help_words:
        return "Bot: Say yes if that's right, or tell me what to change, e.g. the occasion or the weather.\n" + confirmation
    elif answer in word_lists.yes_words:
        return suggest_outfit(state)
    elif answer in word_lists.no_words:
        state['mode'] = Mode.WHICH_DETAIL
        state['misses'] = 0
        return outfit.which_detail_question(state['details'])
    found = outfit.find_details(user_input)
    # A new detail is changed straight away, so the user doesn't have to say no and then answer "which part?".
    if found:
        fill_details(found, state)
        return continue_outfit(state)
    # Checked after the details, so "yes but for the gym" is a correction, not a yes.
    elif is_yes(answer):
        return suggest_outfit(state)
    state['misses'] += 1
    if state['misses'] < 3:
        return "Bot: Sorry, is that right? Please answer yes or no.\n" + confirmation
    else:
        return go_stuck(state)


# ---------------------------------------------------------------------------
# Dialogue state: which detail is wrong
# ---------------------------------------------------------------------------
# Used by main(): handles the answer to "Which part should I change?" after a no to the confirmation, so the user
# only changes the wrong part instead of starting the whole task again (decision 31).
def which_detail_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    details = state['details']
    question = outfit.which_detail_question(details)
    # "everything" clears the details, so the questions start again from the first one.
    if answer in word_lists.restart_words:
        state['details'] = {}
        return "Bot: No problem, let's start again.\n" + continue_outfit(state)
    elif answer in word_lists.cancel_words:
        return stop_outfit(state)
    elif answer in word_lists.help_words:
        return ("Bot: Tell me which part to change, e.g. the weather, or just give the new answer, e.g. freezing. "
                "Say everything to start again.\n" + question)
    # A new value is checked before a detail name, so "the weather is warm" is changed in one step.
    found = outfit.find_details(user_input)
    if found:
        fill_details(found, state)
        return continue_outfit(state)
    name = outfit.find_detail_name(user_input)
    # A fixed outfit has no style, so the bot explains that instead of asking for one.
    if name == 'dress_code' and details['occasion'] not in word_lists.occasion_dress_codes:
        return (f"Bot: An outfit for {outfit.occasion_phrases[details['occasion']]} is a set, so it has no style to change.\n"
                + question)
    # A named detail goes back to the collecting state to ask its question again.
    elif name:
        clothing = details.get('clothing', database.get_clothing_preference())
        # For a fixed outfit and a "mix" user, the clothing to change is the menswear or womenswear version.
        if name == 'clothing' and details['occasion'] not in word_lists.occasion_dress_codes and clothing == 'mix':
            name = 'fixed_version'
        state['mode'] = Mode.COLLECTING
        state['asking'] = name
        state['misses'] = 0
        return outfit.question_for(name, details)
    state['misses'] += 1
    if state['misses'] < 3:
        return "Bot: Sorry, I didn't catch that.\n" + question
    else:
        return go_stuck(state)


# ---------------------------------------------------------------------------
# Suggesting and saving the outfit
# ---------------------------------------------------------------------------
# Used by confirm_state(): makes the outfit once the details are confirmed, either the fixed outfit for a wedding,
# funeral or graduation or one built from the catalogue, then shows it and waits for the user's verdict.
def suggest_outfit(state):
    details = state['details']
    # The clothing given in this task, otherwise the saved preference.
    preference = details.get('clothing', database.get_clothing_preference())
    # Occasions without dress codes have a fixed outfit; a "mix" user chose its version (fixed_version).
    if details['occasion'] not in word_lists.occasion_dress_codes:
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


# Used by happy_state(): saves the outfit, clears the task and goes back to normal chat.
def save_outfit(state, opening):
    details = state['details']
    # Fixed outfits have no weather, so they're saved with 'any'.
    database.save_outfit(details['occasion'], details.get('weather', 'any'), state['outfit'])
    state['mode'] = Mode.NORMAL
    state['details'] = {}
    state['outfit'] = None
    # No more outfit offers this session (decision 26).
    state['outfit_made'] = True
    state['offer_count'] = 0
    return opening + " Can I help you with anything else?"


# ---------------------------------------------------------------------------
# Dialogue states: happy with outfit and choose swap
# ---------------------------------------------------------------------------
# Used by main(): handles the answer to "Happy with this, or want to swap something?". A yes saves the outfit, a part
# of the outfit (or a no) starts a swap, and after 3 misses the outfit is saved anyway (decision 32).
def happy_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    chosen = state['outfit']
    fixed = state['details']['occasion'] not in word_lists.occasion_dress_codes
    if answer in word_lists.cancel_words:
        return stop_outfit(state)
    elif answer in word_lists.help_words:
        return ("Bot: Say yes and I'll save this outfit, or tell me which part to swap, e.g. the shoes.\n"
                + outfit.happy_question)
    elif answer in word_lists.yes_words:
        return save_outfit(state, "Bot: Great, I've saved this outfit for you.")
    slot = outfit.find_slot(user_input)
    # A part of the outfit, a no or a swap word ("change something") all start a swap.
    if slot is not None or answer in word_lists.no_words or answer in word_lists.swap_words:
        if fixed:
            return "Bot: Sorry, this outfit is a set, so its items can't be swapped.\n" + outfit.happy_question
        # No part named yet, so the bot asks which one.
        elif slot is None:
            return outfit.which_slot_question(chosen)
        elif slot not in chosen:
            return (f"Bot: There's no {word_lists.slot_names[slot]} in this outfit.\n"
                    + outfit.which_slot_question(chosen))
        details = state['details']
        preference = details.get('clothing', database.get_clothing_preference())
        options = outfit.alternatives(slot, chosen[slot], details, preference, database.get_catalogue(),
                                      database.get_profile_scores())
        if not options:
            return (f"Bot: Sorry, nothing else fits this outfit for the {word_lists.slot_names[slot]}.\n"
                    + outfit.happy_question)
        # The slot and the options are kept, so the next answer can be matched to the list (context tracking).
        else:
            state['mode'] = Mode.CHOOSE_SWAP
            state['swap_slot'] = slot
            state['swap_options'] = options
            state['misses'] = 0
            return outfit.swap_list(slot, chosen[slot], options)
    # A longer yes, e.g. "yes looks good".
    elif is_yes(answer):
        return save_outfit(state, "Bot: Great, I've saved this outfit for you.")
    state['misses'] += 1
    if state['misses'] < 3:
        return "Bot: Sorry, I didn't catch that. Happy with this outfit? Say yes, or tell me what to swap, e.g. the shoes."
    # After 3 misses the outfit is saved anyway, so the user isn't stuck (escalating reprompts, Lecture 11).
    else:
        return save_outfit(state, "Bot: I'll save this one for you, you can always ask for another.")


# Used by main(): handles the answer to the numbered list of other options. A pick swaps the item, "none" keeps it,
# and naming another part starts swapping that part instead.
def choose_swap_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    slot = state['swap_slot']
    options = state['swap_options']
    chosen = state['outfit']
    current = chosen[slot]
    if answer in word_lists.cancel_words:
        return stop_outfit(state)
    elif answer in word_lists.help_words:
        return ("Bot: Say the number or the name of the one you'd like, or none to keep the current one.\n"
                + outfit.swap_list(slot, current, options))
    elif answer in word_lists.keep_words or answer in word_lists.no_words:
        state['mode'] = Mode.HAPPY
        state['misses'] = 0
        return f"Bot: No problem, I'll keep the {current}.\n" + outfit.happy_question
    picked = outfit.pick_option(user_input, options)
    # The whole outfit is shown again, so the user sees the result before saying yes.
    if picked:
        chosen[slot] = picked
        state['mode'] = Mode.HAPPY
        state['misses'] = 0
        return outfit.show_outfit(chosen, [])
    # Another part named ("change the bottom"): happy_state() starts the swap for that part.
    other_slot = outfit.find_slot(user_input)
    if other_slot is not None and other_slot != slot:
        state['mode'] = Mode.HAPPY
        state['misses'] = 0
        return happy_state(user_input, state)
    state['misses'] += 1
    if state['misses'] < 3:
        return "Bot: Sorry, I didn't catch that.\n" + outfit.swap_list(slot, current, options)
    # After 3 misses the current item is kept, and the bot goes back to the happy question.
    else:
        state['mode'] = Mode.HAPPY
        state['misses'] = 0
        return f"Bot: Sorry, I'm still not sure, so I'll keep the {current}.\n" + outfit.happy_question


# ---------------------------------------------------------------------------
# Saved outfits: show, filter and delete
# ---------------------------------------------------------------------------
# Used by the show and delete handlers: finds the occasion and item filter in the input and returns the matching
# saved outfits, the occasion and the label for the replies.
def matching_outfits(user_input):
    catalogue = database.get_catalogue()
    occasion = outfit.find_details(user_input).get('occasion')
    item_filter = outfit.find_item_filter(user_input, catalogue)
    matches = outfit.filter_outfits(database.get_saved_outfits(), occasion, item_filter, catalogue)
    return matches, occasion, outfit.filter_label(occasion, item_filter)


# Used by the show and delete handlers: says no saved outfits match and offers to plan one.
def nothing_saved(state, occasion, label):
    if label:
        text = f"Sorry, you haven't saved any {label} outfits yet."
    else:
        text = "You haven't saved any outfits yet."
    state['mode'] = Mode.OFFER
    # The occasion is kept, so a yes starts planning an outfit for it straight away (context tracking).
    if occasion:
        state['offer_details'] = {'occasion': occasion}
    else:
        state['offer_details'] = {}
    return f"Bot: {text} Would you like to plan one?"


# Used by the show and delete handlers: lists the 5 most recent matches, or all of them if the input says "all".
# Returns the text and the outfits shown.
def outfit_list(user_input, matches, label):
    show_all = 'all' in user_input.lower().strip(' ?!.').split()
    if show_all:
        shown = matches
    else:
        shown = matches[:5]
    if label:
        kind = f"{label} outfits"
    else:
        kind = "outfits"
    if len(shown) < len(matches):
        lines = [f"Bot: Here are your {len(shown)} most recent {kind}:"]
    else:
        lines = [f"Bot: Here are your saved {kind}:"]
    for number, saved in shown:
        lines.append(outfit.saved_line(number, saved))
    # Tells the user how to see the rest (discoverability, Lecture 11).
    if len(shown) < len(matches):
        if label:
            all_request = f"show all my {label} outfits"
        else:
            all_request = "show all"
        lines.append(f"Bot: You have {len(matches)} saved {kind}. Say \"{all_request}\" to see them all.")
    return '\n'.join(lines), shown


# Used by normal_state() and collecting_state(): shows the saved outfits the user asks for ("show my work outfits").
def show_outfits_handler(user_input:str, state, in_task=False):
    matches, occasion, label = matching_outfits(user_input)
    if not matches:
        # In the middle of planning an outfit (in_task), there's no offer to plan one.
        if in_task:
            if label:
                return f"Bot: Sorry, you haven't saved any {label} outfits yet."
            else:
                return "Bot: You haven't saved any outfits yet."
        else:
            return nothing_saved(state, occasion, label)
    else:
        text, shown = outfit_list(user_input, matches, label)
        return text


# Used by delete_outfit_handler() and choose_delete_state(): asks before deleting, as it can't be undone
# (explicit confirmation, Lecture 11).
def ask_delete(state, number, saved):
    state['mode'] = Mode.CONFIRM_DELETE
    state['delete_target'] = (number, saved)
    state['misses'] = 0
    return f"Bot: Delete outfit {number} ({outfit.saved_description(saved)})? This can't be undone."


# Used by normal_state(): handles "delete an outfit". A number or a filter that matches one outfit goes straight
# to the confirmation; several matches are listed for the user to choose from.
def delete_outfit_handler(user_input:str, state):
    saved_outfits = database.get_saved_outfits()
    if not saved_outfits:
        return "Bot: You haven't saved any outfits yet."
    # A number in the input ("delete outfit 2"), from 1 up to the number of saved outfits.
    number = outfit.find_number(user_input, list(range(1, len(saved_outfits) + 1)))
    if number is not None:
        return ask_delete(state, number, saved_outfits[number - 1])
    matches, occasion, label = matching_outfits(user_input)
    if not matches:
        return nothing_saved(state, occasion, label)
    elif len(matches) == 1:
        return ask_delete(state, matches[0][0], matches[0][1])
    # The outfits shown are kept, so the user can only pick one of them.
    else:
        text, shown = outfit_list(user_input, matches, label)
        state['mode'] = Mode.CHOOSE_DELETE
        state['listed'] = shown
        state['misses'] = 0
        return text + "\nBot: Which one should I delete? Say its number, or none to keep them all."


# Used by the delete states: goes back to normal chat without deleting anything.
def keep_outfits(state, text):
    state['mode'] = Mode.NORMAL
    state['listed'] = []
    state['delete_target'] = None
    return text


# Used by main(): handles the answer to "Which one should I delete?". A listed number goes to the confirmation;
# after 3 misses nothing is deleted.
def choose_delete_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    numbers = [number for number, saved in state['listed']]
    if answer in word_lists.cancel_words or answer in word_lists.keep_words or answer in word_lists.no_words:
        return keep_outfits(state, "Bot: No problem, I haven't deleted anything.")
    elif answer in word_lists.help_words:
        return (f"Bot: Say the number of the outfit to delete, e.g. {numbers[0]}, or none to keep them all.")
    number = outfit.find_number(user_input, numbers)
    if number is not None:
        for listed_number, saved in state['listed']:
            if listed_number == number:
                return ask_delete(state, number, saved)
    state['misses'] += 1
    if state['misses'] < 3:
        number_texts = [str(n) for n in numbers]
        return f"Bot: Sorry, I didn't catch that. Which one should I delete: {outfit.join_or(number_texts)}? Or say none."
    # When the bot isn't sure, nothing is deleted.
    else:
        return keep_outfits(state, "Bot: Sorry, I'm still not sure, so I haven't deleted anything.")


# Used by main(): handles the answer to "Delete outfit 2 (...)? This can't be undone.". Only a yes deletes it.
def confirm_delete_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    number, saved = state['delete_target']
    if answer in word_lists.cancel_words or answer in word_lists.no_words:
        return keep_outfits(state, "Bot: No problem, I've kept it.")
    elif answer in word_lists.help_words:
        return "Bot: Say yes to delete it, or no to keep it."
    elif is_yes(answer):
        database.delete_outfit(saved['id'])
        return keep_outfits(state, f"Bot: Done, I've deleted outfit {number}.")
    state['misses'] += 1
    if state['misses'] < 3:
        return f"Bot: Sorry, should I delete outfit {number}? Please answer yes or no."
    # When the bot isn't sure, the outfit is kept.
    else:
        return keep_outfits(state, "Bot: Sorry, I'm still not sure, so I've kept it.")


# ---------------------------------------------------------------------------
# Dialogue state: stuck
# ---------------------------------------------------------------------------
# Used by main(): handles the answer to the stuck question. Skip fills in a default (or keeps the details as they
# are), stop leaves the task, and a real answer goes back to the state the user came from. If it's still not
# understood, the task is stopped kindly, with a hint on how to start again.
def stuck_state(user_input:str, state):
    answer = user_input.lower().strip(' ?!.')
    origin = state['stuck_from']
    details = state['details']
    asking = state['asking']
    if answer in word_lists.cancel_words:
        return stop_outfit(state)
    elif answer in word_lists.help_words:
        return ("Bot: Say skip and I'll go with what's suggested, say stop to leave the outfit, "
                "or just answer the question.\n" + stuck_question(state))
    elif answer in word_lists.skip_words or is_yes(answer):
        state['misses'] = 0
        # Stuck at the confirmation or "which part": go with the details as they are, as if the user said yes.
        if origin == Mode.CONFIRM or origin == Mode.WHICH_DETAIL:
            state['mode'] = Mode.CONFIRM
            return confirm_state('yes', state)
        # Stuck at the style check: keep the user's own style.
        elif origin == Mode.STYLE_CHECK:
            details['style_confirmed'] = True
            return f"Bot: No problem, I'll keep {details['dress_code']}.\n" + continue_outfit(state)
        # Stuck on a question: fill in its default and carry on.
        else:
            phrase = outfit.default_phrase(asking, details)
            details[asking] = outfit.skip_default(asking, details)
            # A skipped occasion also gets the default dress code, so the bot doesn't ask about the style of an
            # occasion the user didn't choose.
            if asking == 'occasion' and details.get('dress_code') is None:
                details['dress_code'] = outfit.skip_default('dress_code', details)
            return f"Bot: No problem, I'll assume {phrase}.\n" + continue_outfit(state)
    # A real answer that fits the state the user came from is passed back to that state, as if they weren't stuck.
    found = outfit.find_details(user_input)
    if origin == Mode.COLLECTING and found:
        state['mode'] = Mode.COLLECTING
        state['misses'] = 0
        return collecting_state(user_input, state)
    elif origin == Mode.CONFIRM and (found or answer in word_lists.no_words):
        state['mode'] = Mode.CONFIRM
        state['misses'] = 0
        return confirm_state(user_input, state)
    elif origin == Mode.WHICH_DETAIL and (found or outfit.find_detail_name(user_input)
                                          or answer in word_lists.restart_words):
        state['mode'] = Mode.WHICH_DETAIL
        state['misses'] = 0
        return which_detail_state(user_input, state)
    elif origin == Mode.STYLE_CHECK and (found or answer in word_lists.no_words):
        state['mode'] = Mode.STYLE_CHECK
        state['misses'] = 0
        return style_check_state(user_input, state)
    # Still not understood, so the task is stopped without blaming the user.
    else:
        stop_outfit(state)
        return "Bot: Sorry, I'm still not sure, so I've stopped planning the outfit. Ask me for an outfit any time to start again."


# ---------------------------------------------------------------------------
# Main loop (dialogue manager)
# ---------------------------------------------------------------------------
# The dialogue manager: sets up the database and the state dict, greets the user and makes the outfit offer,
# then loops forever. Each input first goes through the checks that apply in every state (empty input, exit,
# closing the chat, wellbeing, leave phrases), and is then sent to the function for the current state.
def main():
    database.setup_database()
    # The bot's memory for the conversation (context tracking, Lecture 11). Every state function reads and changes it.
    state = {
        'mode':Mode.NORMAL,
        'details':{},
        'misses':0, # Failed answers in a row, for the escalating reprompts.
        'offer_count':0,
        'asking': None, # The detail the bot has just asked for.
        'outfit_made': False,
        'suggested_styles':[],
        'outfit': None,
        'swap_slot':None,
        'swap_options':[],
        'stuck_from': None, # The state to go back to after the stuck state.
        'offer_details': {}, # Details given in the reply to the offer ("yes, for the gym").
        'listed': [],
        'delete_target': None,
        'leave_from': None, # The state to go back to if the user doesn't want to close the chat.
        'offer_gap': 3 # How many inputs to wait before making the offer again.
        }
    print(greeting_handler(""))
    print("Bot: " + offer_question)
    # The first input is treated as the reply to the offer.
    state['mode'] = Mode.OFFER
    while True:
        user_input = input('You: ').strip()
        # Empty input gets a reprompt that doesn't blame the user, then the bot waits for the next input.
        if not user_input:
            print("Bot: Sorry, I didn't catch that. Type \"help\" to see what I can do.")
            continue
        if user_input.lower() == 'exit':
            print('Bot: Goodbye!')
            break
        # Lowercased, with spaces and ?!. removed from the ends, so "Yes!" matches "yes".
        answer = user_input.lower().strip(' ?!.')
        # The bot has just asked "Do you want to close the chat?".
        if state['mode'] == Mode.CONFIRM_LEAVE:
            if is_yes(answer):
                print('Bot: Goodbye!')
                break
            elif starts_with_no(answer):
                state['mode'] = state['leave_from']
                reply = "Bot: No problem, let's carry on."
                # Repeats the outfit question the bot was asking, so the user knows where they were.
                if state['mode'] == Mode.COLLECTING:
                    reply = reply + "\n" + outfit.question_for(state['asking'], state['details'])
                print(reply)
            else:
                print("Bot: Sorry, do you want to close the chat? Please answer yes or no.")
            continue
        # Checked in every state: points the user to support services (ethics, Lecture 12).
        if any(answer.find(word) != -1 for word in word_lists.wellbeing_words):
            print("Bot: I'm sorry you're going through this. I'm only a wardrobe assistant, so I can't help with this, but you don't have to deal with it alone.\n"
                  "Bot: In the UK you can call Samaritans free on 116 123 at any time, or NHS 111. In an emergency, call 999.")
            continue
        # Leave phrases ("close the chat") are confirmed first, as closing the chat can't be undone (explicit
        # confirmation, Lecture 11). The current state is saved, so a "no" can go back to it.
        if answer in word_lists.leave_words:
            state['leave_from'] = state['mode']
            state['mode'] = Mode.CONFIRM_LEAVE
            print("Bot: Do you want to close the chat?")
            continue
        # Sends the input to the function for the current state (the chatbot as a state machine, Lab 2).
        # Each one returns the reply and changes state['mode'] if the conversation moves on.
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

# Only starts the chat when this file is run directly, not when the evaluation scripts import it.
if __name__ == '__main__':
    main()
