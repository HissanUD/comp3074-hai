# Preprocessing (NLP pipeline, Lecture 3 / Lab 0), shared by chatbot.py and the outfit code

import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem.wordnet import WordNetLemmatizer

# Download the NLTK data the bot needs, so a fresh copy doesn't crash (skipped if already downloaded)
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('averaged_perceptron_tagger_eng', quiet=True)
nltk.download('universal_tagset', quiet=True)

# NLTK's English stop word list, used by the QA preprocessing only
my_stop_words = set(stopwords.words('english'))

lemmer = WordNetLemmatizer()


# Maps the universal POS tags to the tags WordNetLemmatizer expects (Lab 0),
# so verbs are lemmatised as verbs ("is" -> "be") instead of as nouns
posmap = {
    'ADJ' : 'a',
    'ADV' : 'r',
    'NOUN' : 'n',
    'VERB' : 'v'
}

# QA preprocessing: tokenise, POS-tag, lowercase, remove stop words and non-alphabetic tokens,
# then lemmatise. Keeps the content words ("stock", "bond") that identify a factual question.
def preprocess(text):
    new_text = text
    tokens = word_tokenize(new_text)
    post = nltk.pos_tag(tokens,tagset='universal')
    tokens_no_sw = [(word.lower(),tag) for word,tag in post if word.lower() not in my_stop_words and word.isalpha()]
    tokens_lemmatised = [lemmer.lemmatize(word,posmap[tag]) if tag in posmap.keys()
                         else lemmer.lemmatize(word) for word,tag in tokens_no_sw ]
    return tokens_lemmatised

# Intent preprocessing: same as above but KEEPS stop words. Short commands like
# "how are you" or "what can you do" are made only of stop words, so removing them
# would leave an empty vector (decision 13).
def preprocess_intent(text):
    new_text = text
    tokens = word_tokenize(new_text)
    post = nltk.pos_tag(tokens,tagset='universal')
    tokens_no_sw = [(word.lower(),tag) for word,tag in post]
    tokens_lemmatised = [lemmer.lemmatize(word,posmap[tag]) if tag in posmap.keys()
                         else lemmer.lemmatize(word) for word,tag in tokens_no_sw ]
    return tokens_lemmatised
