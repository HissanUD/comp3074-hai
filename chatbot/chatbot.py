import csv
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem.wordnet import WordNetLemmatizer
from sklearn.feature_extraction.text import CountVectorizer,TfidfTransformer
from scipy import spatial
import os



my_stop_words = set(stopwords.words('english'))
upper_search_threshold = 0.75
lower_search_threshold = 0.5
intent_threshold = 0.5
posmap = {
    'ADJ' : 'a',
    'ADV' : 'r',
    'NOUN' : 'n',
    'VERB' : 'v'
}
# Replies that count as "yes" when the bot asks the user to confirm a match
yes_words = ['yes', 'y', 'yeah', 'yep', 'yup', 'ya', 'sure', 'correct', 
             'right', 'ok', 'okay', 'yes please']
lemmer = WordNetLemmatizer()
this_path = os.path.dirname(__file__)
questions = []
answers = []
intents = []
phrases = []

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

# The set_name phrases ("my name is", "call me", ...) are the triggers the name comes after.
# Longest first, so "you can call me" is tried before "call me".
name_triggers = [phrase for i, phrase in enumerate(phrases) if intents[i] == 'set_name']
name_triggers.sort(key=len, reverse=True)

def preprocess(text):
    new_text = text
    tokens = word_tokenize(new_text)
    post = nltk.pos_tag(tokens,tagset='universal')
    tokens_no_sw = [(word.lower(),tag) for word,tag in post if word.lower() not in my_stop_words and word.isalpha()]
    tokens_lemmatised = [lemmer.lemmatize(word,posmap[tag]) if tag in posmap.keys() 
                         else lemmer.lemmatize(word) for word,tag in tokens_no_sw ]
    return tokens_lemmatised

def preprocess_intent(text):
    new_text = text
    tokens = word_tokenize(new_text)
    post = nltk.pos_tag(tokens,tagset='universal')
    tokens_no_sw = [(word.lower(),tag) for word,tag in post]
    tokens_lemmatised = [lemmer.lemmatize(word,posmap[tag]) if tag in posmap.keys() 
                         else lemmer.lemmatize(word) for word,tag in tokens_no_sw ]
    return tokens_lemmatised

vectorizer = CountVectorizer(analyzer=preprocess)
tf_transformer = TfidfTransformer(use_idf=True,sublinear_tf=True)

intent_vectorizer = CountVectorizer(analyzer=preprocess_intent)

questions_matrix_raw = vectorizer.fit_transform(questions)
questions_matrix = tf_transformer.fit_transform(questions_matrix_raw).toarray()
number_of_docs = len(questions_matrix)

intents_matrix = intent_vectorizer.fit_transform(phrases).toarray()
number_intents = len(intents_matrix)


def process_search(q):
    q_arr = [q]
    matrix = vectorizer.transform(q_arr)
    tf_matrix = tf_transformer.transform(matrix).toarray()
    return tf_matrix[0]

def search_docs(q):
    search = process_search(q)
    if not search.any():
        return [0.0]*number_of_docs
    else:
        similarity_scores = [1-spatial.distance.cosine(search,doc) if doc.any() else 0.0 for doc in questions_matrix]
        return similarity_scores
    
def rank_search(similarity_scores):
    ranked = list(enumerate(similarity_scores))
    ranked.sort(key=lambda score: score[1], reverse=True)
    return ranked[0]

def does_result_pass_threshold(result):
    if result[1]>=upper_search_threshold:
        return 'answer'
    elif result[1]>lower_search_threshold and result[1]<upper_search_threshold:
        return 'confirm'
    else:
        return 'reject'
    
def answer_question(top_doc):
    answer = ""
    if(does_result_pass_threshold(top_doc) == 'answer'):
        answer = f"Bot: {answers[top_doc[0]]}"
    elif does_result_pass_threshold(top_doc) == 'confirm':
        print(f"Bot: Is this what you mean ? '{questions[top_doc[0]]}'")
        confirmation = input("You: ").strip().lower()
        if confirmation in yes_words:
            answer = f"Bot: {answers[top_doc[0]]}"
        else:
            answer = "Bot: Sorry about that. Could you try rewording your question?"
    elif does_result_pass_threshold(top_doc) == 'reject':
        # Don't blame the user; say what the bot can do instead (error handling)
        answer = "Bot: Sorry, I don't know the answer to that. Try rephrasing it, or type \"help\" to see what I can do."
    return answer

def process_intent(q):
    q_arr = [q]
    matrix = intent_vectorizer.transform(q_arr).toarray()
    return matrix[0]

def search_intents(q):
    search = process_intent(q)
    if not search.any():
        return [0.0]*number_of_docs
    else:
        similarity_scores = [1-spatial.distance.cosine(search,doc) if doc.any() else 0.0 for doc in intents_matrix]
        return similarity_scores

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
    tokens = preprocess_intent(user_input)
    unknown = [token for token in tokens if token not in intent_vectorizer.vocabulary_]
    return len(unknown)

def route(user_input):
    sim_scores = search_intents(user_input)
    top_intent = rank_search(sim_scores)
    intent = match_intent(top_intent)
    qa_sim_scores = search_docs(user_input)
    top_search = rank_search(qa_sim_scores)
    if top_search[1] >= top_intent[1]:
        return 'question'
    elif count_unknown_words(user_input) >= 2 and intent != 'set_name':
        return 'question'
    else:
        return intent
    
def get_user_name():
    user_file = f"{this_path}/user_data/user.txt"
    # First run (or a fresh copy): no saved name yet, so don't try to open the file
    if not os.path.exists(user_file):
        return None
    with open(user_file,newline='',encoding='UTF-8') as f:
        name = f.readline()
    name = name.strip()
    if name:
        return name
    else:
        return None

def save_user_name(name):
    user_folder = f"{this_path}/user_data"
    # A fresh copy has no user_data folder (it's gitignored), and open() can't create folders
    os.makedirs(user_folder, exist_ok=True)
    # 'w' creates user.txt if it's missing and replaces any old name
    with open(f"{user_folder}/user.txt",'w',newline='',encoding='UTF-8') as f:
        f.write(name)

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
        save_user_name(name)
        return f"Bot: Nice to meet you, {name}!"
    else:
        # No name after the trigger (e.g. just "call me"): don't overwrite the saved name, ask again
        return "Bot: Sorry, I didn't catch your name. What should I call you?"

def ask_for_name(question:str):
    # Ask for the name and read the answer straight away, because a bare reply
    # like "Hissan" has no trigger phrase and wouldn't be routed to set_name
    reply = input(f"{question}\nYou: ").strip()
    if any(trigger in reply.lower() for trigger in name_triggers):
        # e.g. "my name is Hissan": set_name_handler already extracts and saves it
        return set_name_handler(reply)
    name = reply.strip(" .,!?")
    if name:
        save_user_name(name)
        return f"Bot: Nice to meet you, {name}!"
    else:
        return "Bot: No problem! You can tell me later by saying \"call me ...\"."

def ask_name_handler(user_input:str):
    name = get_user_name()
    if name:
        return f"Bot: Your name is {name}."
    else:
        # Unknown name: ask for it and read the reply in place
        return ask_for_name("Bot: I don't know your name yet. What should I call you?")

def greeting_handler(user_input:str):
    name = get_user_name()
    if name:
        # Returning user: welcome them back by name (personalisation)
        return f"Bot: Hello again, {name}! How can I help you today?"
    # New user: say hello and ask for the name
    return ask_for_name("Bot: Hello! What's your name?")

def small_talk_handler(user_input:str):
    name = get_user_name()
    # Use the name when we know it (personalisation), then point back to what the bot can do
    if name:
        return f"Bot: I'm doing well, thanks for asking, {name}! Ask me a question whenever you're ready."
    else:
        return "Bot: I'm doing well, thanks for asking! Ask me a question whenever you're ready."

def help_handler(user_input:str):
    name = get_user_name()
    opening = f"Here's what I can do, {name}:" if name else "Here's what I can do:"
    # Discoverability: each ability comes with an example the user can copy
    return (f"Bot: {opening}\n"
            "  - Answer questions, e.g. \"What are stocks and bonds?\"\n"
            "  - Remember your name, e.g. \"call me Sam\"\n"
            "  - Tell you your name, e.g. \"What is my name?\"\n"
            "  - Have a chat, e.g. \"How are you?\"\n"
            "  - Type \"help\" at any time to see this again, or \"exit\" to leave.")

def question_handler(user_input:str):
    # Wraps the QA search so every handler takes user_input
    top_doc = rank_search(search_docs(user_input))
    return answer_question(top_doc)











def main():
    # The bot speaks first: greets a returning user by name, or asks a new user for their name
    print(greeting_handler(""))
    while True:
        user_input = input('You: ').strip()
        # Empty input (just Enter or spaces): reprompt instead of searching for nothing
        if not user_input:
            print("Bot: Sorry, I didn't catch that. Type \"help\" to see what I can do.")
            continue
        if user_input.lower() == 'exit':
            print('Bot: Goodbye!')
            break
        # Similarity-based intent matching picks the intent, then the matching handler replies
        intent = route(user_input)
        if intent == 'greeting':
            reply = greeting_handler(user_input)
        elif intent == 'set_name':
            reply = set_name_handler(user_input)
        elif intent == 'ask_name':
            reply = ask_name_handler(user_input)
        elif intent == 'small_talk':
            reply = small_talk_handler(user_input)
        elif intent == 'help':
            reply = help_handler(user_input)
        else:
            reply = question_handler(user_input)
        print(reply)

if __name__ == '__main__':
    main()