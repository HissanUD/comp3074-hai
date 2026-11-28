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
# Dress codes from sportiest to most formal. When no item fits a dress code, the nearest codes in this
# order are tried first, so a business formal outfit falls back to business casual before anything casual
dress_code_order = ['sporty', 'sporty casual', 'casual', 'smart casual', 'business casual', 'business formal']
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

# Names of the details, for "Which part should I change?" ("the weather", "the style").
# Keys are in lemmatised form, like the outfit dicts above
detail_name_words = {
    'occasion': 'occasion',
    'event': 'occasion',
    'weather': 'weather',
    'temperature': 'weather',
    'style': 'dress_code',
    'dress code': 'dress_code',
    'clothing': 'clothing',
    'clothes': 'clothing',
    'preference': 'clothing'
}
# Replies to "Which part should I change?" that mean all of it, so the questions start again.
# "start over" is also in cancel_words, so that state checks these first
restart_words = ['everything', 'all of it', 'all', 'all of them', 'the lot', 'start over', 'start again',
                 'restart', 'from the start', 'from the beginning']

# Item type -> the outfit slot it fills (decision 33: written once, like posmap, so the CSV has no slot column).
# A dress replaces the top and bottom; hoodies and sweaters are only ever a mid layer;
# tights are an extra under a skirt or dress (decision 32, 26 Nov)
type_slots = {
    't-shirt': 'top',
    'graphic t-shirt': 'top',
    'shirt': 'top',
    'polo': 'top',
    'sports shirt': 'top',
    'blouse': 'top',
    'crop top': 'top',
    'hoodie': 'mid',
    'sweater': 'mid',
    'jeans': 'bottom',
    'chinos': 'bottom',
    'trousers': 'bottom',
    'joggers': 'bottom',
    'shorts': 'bottom',
    'leggings': 'bottom',
    'skirt': 'bottom',
    'dress': 'dress',
    'trainers': 'shoes',
    'boots': 'shoes',
    'smart shoes': 'shoes',
    'heels': 'shoes',
    'ballet flats': 'shoes',
    'blazer': 'outer',
    'suit jacket': 'outer',
    'coat': 'outer',
    'puffer jacket': 'outer',
    'raincoat': 'outer',
    'tights': 'legwear'
}
# How each slot is named to the user ("Mid layer: grey hoodie")
slot_names = {
    'top': 'top',
    'dress': 'dress',
    'mid': 'mid layer',
    'outer': 'outer layer',
    'bottom': 'bottom',
    'legwear': 'legwear',
    'shoes': 'shoes'
}
# Words for a slot when the user asks to swap it ("swap the jacket"), on top of the item types above
slot_words = {
    'top': 'top',
    'bottom': 'bottom',
    'bottoms': 'bottom',
    'pants': 'bottom',
    'shoes': 'shoes',
    'footwear': 'shoes',
    'jacket': 'outer',
    'outer layer': 'outer',
    'outerwear': 'outer',
    'mid layer': 'mid',
    'jumper': 'mid',
    'layer': 'mid',
    'legwear': 'legwear'
}
# Replies to "Happy with this?" that ask to swap without saying what
swap_words = ['swap', 'swap something', 'swap one', 'change', 'change something', 'something else',
              'different', 'not really', 'not quite', 'not yet']
# Replies to "Which one?" that mean keep the current item
keep_words = ['none', 'none of them', 'neither', 'keep', 'keep it', 'keep that', 'keep mine',
              'keep the old one', 'keep the current one', 'no change']
# Number words for picking from the swap list ("the second one").
# "one" isn't here, because "the black one" would then pick number 1
number_words = {
    '1': 1, 'first': 1,
    '2': 2, 'two': 2, 'second': 2,
    '3': 3, 'three': 3, 'third': 3,
    '4': 4, 'four': 4, 'fourth': 4,
    '5': 5, 'five': 5, 'fifth': 5
}

# Words a delete request must contain (route only considers the delete_outfit intent when one is there)
delete_words = ['delete', 'remove', 'get rid', 'forget', 'erase']

# Replies that mean "skip this question" when the bot is stuck ("Shall we skip this question, or stop?").
# Matched against the whole reply. "skip" is also in no_words, so the stuck state checks these first
skip_words = ['skip', 'skip it', 'skip this', 'skip this question', 'skip the question',
              'next', 'next question', 'pass', 'move on', 'you choose', 'you pick', 'just pick',
              'whatever', 'any', "doesn't matter", 'doesnt matter', "i don't mind", 'i dont mind', 'go ahead']