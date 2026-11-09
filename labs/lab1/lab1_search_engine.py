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

                
vectorizer = CountVectorizer(analyzer=preprocess)
tf_transformer = TfidfTransformer(use_idf=True,sublinear_tf=True)

vocabulary_matrix = vectorizer.fit_transform(documents)
vocabulary = vectorizer.get_feature_names_out()

tf_idf_weights = tf_transformer.fit_transform(vocabulary_matrix).toarray()

number_of_docs = len(tf_idf_weights)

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
        similarity_scores = [1-spatial.distance.cosine(search,doc) for doc in tf_idf_weights]
        return similarity_scores
    
def rank_search(similarity_scores):
    ranked = list(enumerate(similarity_scores))
    ranked.sort(key=lambda score: score[1], reverse=True)
    return ranked    


def main():
    print(f'Bot Hello sir how can I assist you today')
    while True:
        user_input = input('You: ').strip()
        if user_input.lower() == 'exit':
            print('Bot: Farewell')
            break
        search_scores = search_docs(user_input)
        docs_ranked = rank_search(search_scores)
        filtered_docs = [(document_id,sim_score) for document_id,sim_score in docs_ranked if sim_score>search_threshold_value]
        if not filtered_docs:
            print("Bot: sorry I couldn't find any relevant searches")
        else:
            for ranking,(document_id,sim_score) in enumerate(filtered_docs,start=1):
                print(f'{ranking} - {document_id} - {documents[document_id]} - {sim_score:.2f}')
                
        
            
if __name__ == '__main__':
    main()
