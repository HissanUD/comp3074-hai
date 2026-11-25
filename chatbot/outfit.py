# Outfit transaction: finding the outfit details in what the user types (decision 31)

import preprocessing
import word_lists



# Each detail the bot collects, paired with the dict of words that mean it
detail_lists = [
    ('occasion', word_lists.occasion_words),
    ('weather', word_lists.weather_words),
    ('dress_code', word_lists.dress_code_words),
    ('clothing', word_lists.clothing_words)
]

# Each question asked during the transaction
questions = {
    'clothing': "Bot: Do you like to wear menswear, womenswear, or a mix?",
    'occasion': "Bot: What kind of occasion do you want to dress up for, it could be for work or a date?",
    'weather': "Bot: What's the weather like today, is it warm or cold?",
    'fixed_version': "Bot: Would you like to wear menswear or womenswear?"
    }


# Find every outfit detail in one message, e.g. "an outfit for a cold wedding"
# -> {'occasion': 'wedding', 'weather': 'cold'} (slot filling, Lecture 13)
def find_details(user_input):
    # Lemmatise like the intent matcher (stop words kept, so "very" in "very cold" survives),
    # then join back into one string so phrases with several words can be found
    tokens = preprocessing.preprocess_intent(user_input)
    # Spaces at both ends, so every word is surrounded by spaces and "cold" can't match inside "colder"
    text = ' ' + ' '.join(tokens) + ' '
    details = {}
    for detail, words in detail_lists:
        # Longest first, so "very cold" is found before "cold" and "job interview" before "interview"
        keys = sorted(words.keys(), key=len, reverse=True)
        for key in keys:
            if ' ' + key + ' ' in text:
                details[detail] = words[key]
                # Only the first match per detail is kept (decision 31)
                break
    return details

# During transaction check which details are still to be given by user, and return the next detail to ask or None if complete
def next_missing(details,saved_preference):
    preference = details.get('clothing',saved_preference)
    if 'clothing' not in details and saved_preference is None:
        return 'clothing'
    elif 'occasion' not in details:
        return 'occasion'
    elif details['occasion'] not in word_lists.occasion_dress_codes and preference == 'mix' and 'fixed_version' not in details:
        return 'fixed_version'
    elif details['occasion'] not in word_lists.occasion_dress_codes:
        return None
    elif 'dress_code' not in details and len(word_lists.occasion_dress_codes[details['occasion']])>1:
        return 'dress_code'
    elif 'weather' not in details:
        return 'weather'
    return None

    
    
