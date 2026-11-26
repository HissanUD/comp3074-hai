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
        return [0.0]*number_of_docs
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
    top_intent = rank_search(sim_scores)
    intent = match_intent(top_intent)
    if intent == 'outfit':
        return 'outfit'
    qa_sim_scores = search_docs(user_input)
    top_search = rank_search(qa_sim_scores)
    if top_search[1] >= top_intent[1]:
        return 'question'
    elif count_unknown_words(user_input) >= 2 and intent != 'set_name' and intent != 'outfit':
        # Names are always unknown words, so set_name is exempt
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
    saved = database.get_clothing_preference()
    detail = outfit.next_missing(state['details'], saved)
    if detail is None:
        state['mode'] = Mode.CONFIRM
        return "Bot: (confirmation coming soon)"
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
    reply = run_intent(intent, user_input)
    # Only non-outfit inputs count towards the next outfit offer (decision 26)
    state['offer_count'] += 1
    if state['offer_count'] == 3 and not state['outfit_made']:
        reply = reply + "\nBot: " + offer_question 
        state['mode'] = Mode.OFFER
    return reply

def offer_state(user_input:str,state):
    answer = user_input.lower().strip()
    if answer in word_lists.yes_words:
        state['details'] = {}
        return continue_outfit(state)
    elif answer in word_lists.no_words:
        state['mode'] = Mode.NORMAL
        state['offer_count'] = 0
        return "Bot: No problem, can I help you with anything else?"
    intent = route(user_input)
    if intent == 'outfit':
        state['details'] = outfit.find_details(user_input)
        return continue_outfit(state)
    state['mode'] = Mode.NORMAL
    state['offer_count'] = 0
    return normal_state(user_input,state)


# Collecting state: the bot has asked for one outfit detail (state['asking']) and reads the reply.
# The checks run in a fixed order (decision 34, "Collecting state details")
def collecting_state(user_input:str, state):
    asking = state['asking']
    details = state['details']
    # Lowercase and drop spaces and end punctuation, so "Help?" matches "help"
    answer = user_input.lower().strip(' ?!.')
    # 1. Cancel: leave the task and go back to normal chat
    if answer in word_lists.cancel_words:
        state['mode'] = Mode.NORMAL
        state['details'] = {}
        state['asking'] = None
        state['offer_count'] = 0
        return "Bot: No problem, I've stopped planning the outfit. What else can I help with?"
    # 2. Help: list every answer the bot understands for this question, then ask it again (contextual help, Lecture 11)
    if answer in word_lists.help_words:
        return f"Bot: You can say {outfit.all_options(asking, details)}.\n" + outfit.question_for(asking, details)
    found = outfit.find_details(user_input)
    # 3. Which version of a fixed outfit: stored on its own, so the saved "mix" preference isn't overwritten
    if asking == 'fixed_version' and found.get('clothing') in ['menswear', 'womenswear']:
        details['fixed_version'] = found['clothing']
        return continue_outfit(state)
    # 4. Any details found: fill them in or overwrite earlier ones ("actually it's freezing"), then the next question
    if found:
        for detail in found:
            details[detail] = found[detail]
        # The clothing preference is remembered for next time (personalisation, decision 29)
        if 'clothing' in found:
            database.save_clothing_preference(found['clothing'])
        return continue_outfit(state)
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
    state['mode'] = Mode.STUCK
    return "Bot: Sorry, I'm still not sure. Shall we skip this question or stop?"
        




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
        'swap_options':[]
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
        else:
            print("Bot: Uhhhhhh outift questions are coming soon in version 2.0!")
            state['mode'] = Mode.NORMAL

if __name__ == '__main__':
    main()
