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

with open(f"{this_path}/data/COMP3074-CW1-Dataset.csv",newline='',encoding='UTF-8') as csv_file:
    reader= csv.DictReader(csv_file)
    for row in reader:
        questions.append(row['Question'])
        answers.append(row['Answer'])
        
def preprocess(text):
    new_text = text
    tokens = word_tokenize(new_text)
    post = nltk.pos_tag(tokens,tagset='universal')
    tokens_no_sw = [(word.lower(),tag) for word,tag in post if word.lower() not in my_stop_words and word.isalpha()]
    tokens_lemmatised = [lemmer.lemmatize(word,posmap[tag]) if tag in posmap.keys() 
                         else lemmer.lemmatize(word) for word,tag in tokens_no_sw ]
    return tokens_lemmatised

vectorizer = CountVectorizer(analyzer=preprocess)
tf_transformer = TfidfTransformer(use_idf=True,sublinear_tf=True)

questions_matrix_raw = vectorizer.fit_transform(questions)
questions_matrix = tf_transformer.fit_transform(questions_matrix_raw).toarray()
number_of_docs = len(questions_matrix)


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
            answer = "Bot: Sorry I did not understand what you mean could you please reword it"
    elif does_result_pass_threshold(top_doc) == 'reject':
        answer = "Bot: Sorry I did not understand what you mean"
    return answer
























def main():
    print(f'Bot Hello how can I assist you today')
    while True:
        user_input = input('You: ').strip()
        if user_input.lower() == 'exit':
            print('Bot: Farewell')
            break
        search_scores = search_docs(user_input)
        top_doc = rank_search(search_scores)
        print(answer_question(top_doc=top_doc))
        
if __name__ == '__main__':
    main()