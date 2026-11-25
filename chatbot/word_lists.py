# Word lists and dicts used by chatbot.py, kept here so chatbot.py holds only the logic
# (same idea as database.py: one file per responsibility)

# Replies that count as "yes" when the bot asks the user to confirm a match
yes_words = ['yes', 'y', 'yeah', 'yep', 'yup', 'ya', 'sure', 'correct',
             'right', 'ok', 'okay', 'yes please']
no_words = ['no', 'n', 'nope', 'nah', 'no thanks', 'no thank you', 'not now', 'not right now', 'maybe later', 'later', 'not today', "i'm good", 'im good', "i'm fine", 'im fine', 'no need', 'skip']

# Outfit details: each dict maps a word the user might type to the value the bot stores.
# Keys are in lemmatised form, because the input is lemmatised before matching
# ("freezing" -> "freeze", and "wedding" in a sentence is tagged as a verb -> "wed"),
# so both forms are listed where they differ.

# Weather words -> one of the five weather levels (decision 27)
weather_words = {
    'scorching' : 'scorching',
    'scorch' : 'scorching',
    'boiling' : 'scorching',
    'boil' : 'scorching',
    'hot' : 'warm',
    'sunny' : 'warm',
    'warm' : 'warm',
    'nice' : 'mild',
    'fresh' : 'mild',
    'mild' : 'mild',
    'chilly' : 'cold',
    'cool' : 'cold',
    'nippy' : 'cold',
    'cold' : 'cold',
    'very cold' : 'very cold',
    'freezing' : 'very cold',
    'freeze' : 'very cold',
    'snowing' : 'very cold',
    'snow' : 'very cold',
    'icy' : 'very cold'
}
# Occasion words -> occasion (first version: 8 of the 19 occasions, decision 28)
occasion_words = {
    'everyday' : 'everyday',
    'errand' : 'everyday',
    'shopping' : 'everyday',
    'shop' : 'everyday',
    'work' : 'work',
    'office' : 'work',
    'workplace' : 'work',
    'interview' : 'job interview',
    'job interview' : 'job interview',
    'gym' : 'gym',
    'workout' : 'gym',
    'work out' : 'gym',
    'exercise' : 'gym',
    'date' : 'date night',
    'date night' : 'date night',
    'wedding' : 'wedding',
    'wed' : 'wedding',
    'funeral' : 'funeral',
    'graduation' : 'graduation',
    'graduate' : 'graduation',
    'ceremony' : 'graduation'
}
# Occasion -> the dress codes that suit it (decision 28). Two codes = ask a follow-up question.
# Wedding, funeral and graduation aren't here: they use the fixed outfits instead.
occasion_dress_codes = {
    'everyday' : ['casual', 'sporty casual'],
    'work' : ['business casual', 'business formal'],
    'job interview' : ['business formal'],
    'gym' : ['sporty'],
    'date night' : ['smart casual']
}
# Dress code words -> dress code, for answering the follow-up question
dress_code_words = {
    'casual' : 'casual',
    'sporty casual' : 'sporty casual',
    'sporty' : 'sporty',
    'smart casual' : 'smart casual',
    'smart' : 'smart casual',
    'business casual' : 'business casual',
    'business formal' : 'business formal',
    'formal' : 'business formal'
}
# Clothing preference words -> preference (decision 29). Menswear = unisex items only.
clothing_words = {
    'menswear' : 'menswear',
    'men' : 'menswear',
    'womenswear' : 'womenswear',
    'womens' : 'womenswear',
    'woman' : 'womenswear',
    'mix' : 'mix',
    'mixed' : 'mix',
    'both' : 'mix',
    'either' : 'mix',
    'anything' : 'mix',
    'no preference' : 'mix'
}

#Words for if the user wants to cancel the current transaction

cancel_words = ['cancel', 'stop', 'never mind', 'nevermind', 'forget it',
                'quit', 'abort', 'start over', "i've changed my mind", 'not anymore']

# Replies that ask for help with the current outfit question (contextual help, Lecture 11).
# Matched against the whole reply, not as keywords, so "I need help with a wedding outfit"
# still has its details filled in. "Unsure" replies count as help too, so the user sees
# the options straight away instead of getting a reprompt
help_words = ['help', 'help me', 'help please', 'please help', 'i need help',
              'what do you mean', 'what does that mean', "i don't understand", 'i dont understand',
              "i don't get it", 'i dont get it', 'confused', 'huh',
              'options', 'what are the options', 'what are my options', 'what can i say',
              'what can i choose', 'what do i say',
              'not sure', "i'm not sure", 'im not sure', "i don't know", 'i dont know', 'idk']