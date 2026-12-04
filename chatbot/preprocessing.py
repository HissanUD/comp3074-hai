# The NLP pipeline (tokenise, POS tag, remove stop words, lemmatise) used by the rest of the chatbot:
# preprocess for the QA search, and preprocess_intent for intent matching and finding outfit details.

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem.wordnet import WordNetLemmatizer

# ---------------------------------------------------------------------------
# NLTK data
# ---------------------------------------------------------------------------
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('averaged_perceptron_tagger_eng', quiet=True)
nltk.download('universal_tagset', quiet=True)

# ---------------------------------------------------------------------------
# Stop words and lemmatiser
# ---------------------------------------------------------------------------
my_stop_words = set(stopwords.words('english'))

lemmer = WordNetLemmatizer()


# ---------------------------------------------------------------------------
# POS tags to WordNet tags
# ---------------------------------------------------------------------------
posmap = {
    'ADJ' : 'a',
    'ADV' : 'r',
    'NOUN' : 'n',
    'VERB' : 'v'
}

# ---------------------------------------------------------------------------
# Preprocessing for QA
# ---------------------------------------------------------------------------

# Used for the QA search: it takes text, turns it into tokens, tags them with part of speech tags, lowercases them,
# removes stop words and anything that isn't a word (punctuation, numbers), lemmatises them and returns a token list.
def preprocess(text):
    new_text = text
    tokens = word_tokenize(new_text)
    post = nltk.pos_tag(tokens,tagset='universal')
    # Stop words are removed so that common words like "the" and "is" don't dominate the similarity between questions.
    tokens_no_sw = [(word.lower(),tag) for word,tag in post if word.lower() not in my_stop_words and word.isalpha()]
    tokens_lemmatised = [lemmer.lemmatize(word,posmap[tag]) if tag in posmap.keys()
                         else lemmer.lemmatize(word) for word,tag in tokens_no_sw ]
    return tokens_lemmatised

# ---------------------------------------------------------------------------
# Preprocessing for intents and outfit details
# ---------------------------------------------------------------------------

# Used for intent matching and for finding outfit details: it takes text and preprocesses it just like preprocess, with two differences.
def preprocess_intent(text):
    # It lowercases the text before tagging, so the input gets the same tags and lemmas as the lowercase phrases in intents.csv.
    new_text = text.lower()
    tokens = word_tokenize(new_text)
    post = nltk.pos_tag(tokens,tagset='universal')
    # It does not remove the stop words, because these small words carry meaning when intent matching
    # ("what is my name" and "what is your name" would look the same without them), and it does not remove punctuation either.
    tagged_tokens = [(word.lower(),tag) for word,tag in post]
    tokens_lemmatised = [lemmer.lemmatize(word,posmap[tag]) if tag in posmap.keys()
                         else lemmer.lemmatize(word) for word,tag in tagged_tokens ]
    return tokens_lemmatised
