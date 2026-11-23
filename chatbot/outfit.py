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
