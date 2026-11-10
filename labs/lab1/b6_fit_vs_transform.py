import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem.wordnet import WordNetLemmatizer
from sklearn.feature_extraction.text import CountVectorizer,TfidfTransformer
from scipy import spatial
import os


my_stop_words = set(stopwords.words('english'))
search_threshold_value = 0.2
lemmer = WordNetLemmatizer()
posmap = {
    'ADJ' : 'a',
    'ADV' : 'r',
    'NOUN' : 'n',
    'VERB' : 'v'
}
def preprocess(text):
    new_text = text
    tokens = word_tokenize(new_text)
    post = nltk.pos_tag(tokens,tagset='universal')
    tokens_no_sw = [(word.lower(),tag) for word,tag in post if word.lower() not in my_stop_words and word.isalpha()]
    tokens_lemmatised = [lemmer.lemmatize(word,posmap[tag]) if tag in posmap.keys() 
                         else lemmer.lemmatize(word) for word,tag in tokens_no_sw ]
    
    
    return tokens_lemmatised
documents = [
    "To reset your password, click the reset link sent to your email.",
    "You can change your email address in your account settings.",
    "Track your order from the orders page in your account.",
    "If your order arrives damaged, you can return the order for a refund.",
    "Contact support by email if you cannot log in to your account.",
]

doc = ["I want to reset my password"]

vectorizer = CountVectorizer(analyzer=preprocess)
_vectorizer = CountVectorizer(analyzer=preprocess)

vocabulary_matrix = vectorizer.fit_transform(documents)
_vectorizer.fit(doc)
doc_matrix = _vectorizer.transform(doc)
doc_fitted_matrix = vectorizer.transform(doc)

print(vocabulary_matrix.shape)
print(doc_matrix.shape)
print(doc_fitted_matrix.shape)
