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


# The question text for a detail. Kept separate from continue_outfit, so a reprompt can repeat
# the question without restarting it (which would reset the miss count)
def question_for(detail, details):
    # The dress-code question is built from the occasion's options (template NLG, Lab 3)
    if detail == 'dress_code':
        codes = word_lists.occasion_dress_codes[details['occasion']]
        return f"Bot: Should it be {' or '.join(codes)}?"
    return questions[detail]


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


# Every answer the bot understands for a question, as one string, e.g. "scorching, warm, mild, cold or very cold".
# Used by the help reply and the 2nd-miss reprompt (contextual help, Lecture 11).
# Built from the word lists, so it never goes out of date when they change
def all_options(detail, details):
    # The dress code options depend on the occasion, so only the ones that suit it are listed
    if detail == 'dress_code':
        options = word_lists.occasion_dress_codes[details['occasion']]
    else:
        # The fixed outfits only come in menswear and womenswear, so their question uses the clothing values
        option_words = {
            'occasion': word_lists.occasion_words,
            'weather': word_lists.weather_words,
            'clothing': word_lists.clothing_words,
            'fixed_version': word_lists.clothing_words
        }
        options = []
        # Each value once, in the order the dict lists them (a set would lose the order)
        for value in option_words[detail].values():
            if value not in options:
                options.append(value)
        # No "mix" version of a fixed outfit
        if detail == 'fixed_version':
            options = [value for value in options if value != 'mix']
    # Aggregation (Lab 3): "a, b or c"
    if len(options) == 1:
        return options[0]
    return ', '.join(options[:-1]) + ' or ' + options[-1]
