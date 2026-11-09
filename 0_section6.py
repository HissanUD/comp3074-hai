import nltk
import os
from nltk.stem.wordnet import WordNetLemmatizer
from nltk.corpus import stopwords



user_name = open('document.txt','r')


my_stopwords = set(stopwords.words('english'))
posmap = {
    'ADJ' : 'a',
    'ADV' : 'r',
    'NOUN' : 'n',
    'VERB' : 'v'
    }

def process(user_input):
    tokens = nltk.word_tokenize(user_input)
    
    lemmer = WordNetLemmatizer()
    tagged = nltk.pos_tag(tokens,tagset='universal')
    post = [(word.lower(), tag) for word, tag in tagged if word.lower() not in my_stopwords]
    final = []
    for token in post:
        word = token[0]
        tag = token[1]
        if tag in posmap.keys():
            final.append((lemmer.lemmatize(word,posmap[tag]))) 
        else:
            final.append((lemmer.lemmatize(word)))
    
    return final


def main():
    if not os.path.exists('name.txt'):
        with open('name.txt','w') as file:
            file.write('')
        
    with open('name.txt','r') as f:
        content = f.read().strip().title()
        
    if content == '':
                name = input('Bot: Hi what is your name\nYou: ').strip().title()
                with open('name.txt','w') as f:
                    f.write(name)
                print(f'Hi {name}')
    else:
        restore_session = input(f'Hello am I still speaking to glourious {content}\nYou: ').strip().lower()
        if restore_session == 'no':
            new_name = input('Bot: Then please enter your new name glourious one\nYou: ').strip().title()
            with open('name.txt','w') as f:
                f.write(new_name)
            print(f'Bot: Hello my glurious {new_name}')
        else:
            print(f'Welcome back my glourious succulent {content}')
        
    while True:
            user_input = input('You: ')
            if user_input == 'Exit'.strip() or user_input == 'exit'.strip():
                print('Bot: Farewell')
                break
            processed_input = process(user_input)
            print(f'Bot: You said {processed_input} lolz')
        
            
if __name__ == '__main__':
    main()