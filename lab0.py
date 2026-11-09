import nltk
nltk.download('gutenberg')
nltk.download('stopwords')
nltk.download('punkt_tab')
nltk.download('punkt')
nltk.download('wordnet')
nltk.download('averaged_perceptron_tagger')
nltk.download('universal_tagset')
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem.porter import PorterStemmer
from nltk.stem.snowball import SnowballStemmer
from nltk.stem.wordnet import WordNetLemmatizer


text = "Artificial intelligence is cool but I am not too keen on Skynet."
text_tokens = word_tokenize(text=text)
tokens_no_sw = [word.lower() for word in text_tokens if not word in stopwords.words()]
print(tokens_no_sw)
filtered_sentence = (' ').join(tokens_no_sw)
print(filtered_sentence)
text = nltk.Text(tokens_no_sw)

p_stemmer = PorterStemmer()
sb_stemmer = SnowballStemmer('english')
sentence = "This is a test sentence, and I am hoping it doesn't get chopped up too much."
print(sentence)
for token in word_tokenize(sentence):
    print(p_stemmer.stem(token))
    print(sb_stemmer.stem(token))
    print("---")

lemmatiser = WordNetLemmatizer()

posmap = {
    'ADJ' : 'a',
    'ADV' : 'r',
    'NOUN' : 'n',
    'VERB' : 'v'
}

post = nltk.pos_tag(word_tokenize(sentence),tagset='universal')
print(post)

for token in post:
    word = token[0]
    token = token[1]
    if token in posmap.keys():
        print(lemmatiser.lemmatize(word,posmap[token]))
    else:
        print(lemmatiser.lemmatize(word))
    print (" ---")
        


