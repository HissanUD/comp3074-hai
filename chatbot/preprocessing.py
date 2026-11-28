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
def preprocess(text):
    new_text = text
    tokens = word_tokenize(new_text)
    post = nltk.pos_tag(tokens,tagset='universal')
    tokens_no_sw = [(word.lower(),tag) for word,tag in post if word.lower() not in my_stop_words and word.isalpha()]
    tokens_lemmatised = [lemmer.lemmatize(word,posmap[tag]) if tag in posmap.keys()
                         else lemmer.lemmatize(word) for word,tag in tokens_no_sw ]
    return tokens_lemmatised

# ---------------------------------------------------------------------------
# Preprocessing for intents and outfit details
# ---------------------------------------------------------------------------
def preprocess_intent(text):
    new_text = text.lower()
    tokens = word_tokenize(new_text)
    post = nltk.pos_tag(tokens,tagset='universal')
    tokens_no_sw = [(word.lower(),tag) for word,tag in post]
    tokens_lemmatised = [lemmer.lemmatize(word,posmap[tag]) if tag in posmap.keys()
                         else lemmer.lemmatize(word) for word,tag in tokens_no_sw ]
    return tokens_lemmatised
