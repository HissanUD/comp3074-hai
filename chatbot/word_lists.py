# Every word list and dictionary the chatbot uses to understand the user (yes/no, outfit details, commands, slots,
# small talk...), kept in one place so they can be changed without touching the logic.

# ---------------------------------------------------------------------------
# Yes and no
# ---------------------------------------------------------------------------
yes_words = ['yes', 'y', 'yeah', 'yep', 'yup', 'ya', 'sure', 'correct',
             'right', 'ok', 'okay', 'yes please', 'looks good', 'looks great', 'perfect', 'love it', 'great',
             'good', 'nice', 'sounds good', 'happy', 'all good', 'that works', 'cool']
no_words = ['no', 'n', 'nope', 'nah', 'no thanks', 'no thank you', 'not now', 'not right now', 'maybe later', 'later', 'not today', "i'm good", 'im good', "i'm fine", 'im fine', 'no need', 'skip']


# ---------------------------------------------------------------------------
# Outfit details
# ---------------------------------------------------------------------------
weather_words = {
    'scorching' : 'scorching',
    'scorch' : 'scorching',
    'boiling' : 'scorching',
    'boil' : 'scorching',
    'hot' : 'warm',
    'sunny' : 'warm',
    'warm' : 'warm',
    'warmish' : 'warm',
    'hottish' : 'warm',
    'nice' : 'mild',
    'fresh' : 'mild',
    'mild' : 'mild',
    'chilly' : 'cold',
    'cool' : 'cold',
    'nippy' : 'cold',
    'cold' : 'cold',
    'coldish' : 'cold',
    'chillyish' : 'cold',
    'very cold' : 'very cold',
    'freezing' : 'very cold',
    'freeze' : 'very cold',
    'snowing' : 'very cold',
    'snow' : 'very cold',
    'icy' : 'very cold'
}
occasion_words = {
    'everyday' : 'everyday',
    'errand' : 'everyday',
    'shopping' : 'everyday',
    'shop' : 'everyday',
    'outside' : 'everyday',
    'go out' : 'everyday',
    'day out' : 'everyday',
    'walk' : 'everyday',
    'town' : 'everyday',
    'uni' : 'everyday',
    'university' : 'everyday',
    'class' : 'everyday',
    'college' : 'everyday',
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
# The dress codes that suit each occasion; the first is the default when the user skips. Occasions not in here
# (wedding, funeral, graduation) get a fixed outfit, and the dress code is only asked if there's more than one.
occasion_dress_codes = {
    'everyday' : ['casual', 'sporty casual'],
    'work' : ['business casual', 'business formal'],
    'job interview' : ['business formal'],
    'gym' : ['sporty'],
    'date night' : ['smart casual']
}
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
# Used by candidates(): the dress codes from sportiest to most formal, so the nearest ones can be tried when nothing
# fits the exact dress code.
dress_code_order = ['sporty', 'sporty casual', 'casual', 'smart casual', 'business casual', 'business formal']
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


# ---------------------------------------------------------------------------
# Commands during the outfit task
# ---------------------------------------------------------------------------
cancel_words = ['cancel', 'stop', 'never mind', 'nevermind', 'forget it',
                'quit', 'abort', 'start over', "i've changed my mind", 'not anymore']

help_words = ['help', 'help me', 'help please', 'please help', 'i need help',
              'what do you mean', 'what does that mean', "i don't understand", 'i dont understand',
              "i don't get it", 'i dont get it', 'confused', 'huh',
              'options', 'what are the options', 'what are my options', 'what can i say',
              'what can i choose', 'what do i say',
              'not sure', "i'm not sure", 'im not sure', "i don't know", 'i dont know', 'idk']

# ---------------------------------------------------------------------------
# Which detail is wrong
# ---------------------------------------------------------------------------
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
restart_words = ['everything', 'all of it', 'all', 'all of them', 'the lot', 'start over', 'start again',
                 'restart', 'from the start', 'from the beginning']

# ---------------------------------------------------------------------------
# Outfit slots
# ---------------------------------------------------------------------------
# Used by fits() and find_slot(): the part of the outfit each item type goes in, e.g. jeans are a bottom.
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
# Used whenever a slot is put in a sentence: how each slot is said to the user, e.g. "mid layer" for 'mid'.
slot_names = {
    'top': 'top',
    'dress': 'dress',
    'mid': 'mid layer',
    'outer': 'outer layer',
    'bottom': 'bottom',
    'legwear': 'legwear',
    'shoes': 'shoes'
}

# ---------------------------------------------------------------------------
# Swapping
# ---------------------------------------------------------------------------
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
swap_words = ['swap', 'swap something', 'swap one', 'change', 'change something', 'something else',
              'different', 'not really', 'not quite', 'not yet']
keep_words = ['none', 'none of them', 'neither', 'keep', 'keep it', 'keep that', 'keep mine',
              'keep the old one', 'keep the current one', 'no change']
# Used by pick_option() and find_number(): numbers as digits or words. "one" is left out, as "the black one" would
# pick option 1 (decision 32).
number_words = {
    '1': 1, 'first': 1,
    '2': 2, 'two': 2, 'second': 2,
    '3': 3, 'three': 3, 'third': 3,
    '4': 4, 'four': 4, 'fourth': 4,
    '5': 5, 'five': 5, 'fifth': 5
}

# ---------------------------------------------------------------------------
# Deleting saved outfits
# ---------------------------------------------------------------------------
delete_words = ['delete', 'remove', 'get rid', 'forget', 'erase']

# ---------------------------------------------------------------------------
# Stuck state
# ---------------------------------------------------------------------------
skip_words = ['skip', 'skip it', 'skip this', 'skip this question', 'skip the question',
              'next', 'next question', 'pass', 'move on', 'you choose', 'you pick', 'just pick',
              'whatever', 'any', "doesn't matter", 'doesnt matter', "i don't mind", 'i dont mind', 'go ahead']

# ---------------------------------------------------------------------------
# Small talk
# ---------------------------------------------------------------------------
# Used by find_mood(): words that show a good or a bad mood. "well" isn't a positive word, because it's often
# a filler ("well, I have a question").
positive_mood_words = ['good', 'great', 'fine', 'happy', 'okay', 'ok', 'alright', 'amazing', 'excellent',
                       'brilliant', 'awesome', 'fantastic', 'lovely', 'better']
negative_mood_words = ['bad', 'tired', 'sad', 'stressed', 'awful', 'terrible', 'rough', 'exhausted', 'sick', 'ill',
                       'unwell', 'upset', 'down', 'worried', 'bored', 'lonely', 'rubbish', 'horrible']
# Used by find_mood(): one of these up to 2 words before a mood word flips the mood ("not good", "not bad").
mood_negations = ['not', "n't", 'no']
# Used by route(): a mood word together with one of these is about the user's name, not their mood.
name_words = ['name', 'call', 'go by']
# Used by route(): how a statement about the user's own mood starts ("I am tired"), which goes straight to mood.
mood_starts = ['i am', "i'm", 'im ', 'i feel', 'feeling', 'i was', "i've been", 'ive been', 'i have been']

# Used by run_intent(): all the small talk intents, which all go to small_talk_handler().
small_talk_intents = ['small_talk', 'small_talk_thanks', 'small_talk_identity', 'small_talk_mood',
                      'small_talk_bye', 'small_talk_compliment', 'small_talk_weather']

# Used by small_talk_handler(): 2-3 replies per topic, one picked at random; {name} is replaced by the user's name.
# The mood intent has three lists (positive, negative, neutral), chosen by find_mood().
small_talk_replies = {
    'small_talk': ["Bot: I'm doing well, thanks for asking{name}! How about you?",
                   "Bot: All good here, thanks{name}! How are you doing?",
                   "Bot: I'm great, thanks{name}! Ready to help whenever you are. How are you?"],
    'small_talk_thanks': ["Bot: You're welcome{name}!",
                          "Bot: No problem at all{name}!",
                          "Bot: Happy to help{name}!"],
    'small_talk_identity': ["Bot: I'm your wardrobe assistant. I can plan outfits for any occasion, save them for you, and answer questions.",
                            "Bot: I'm a chatbot that helps you plan what to wear{name}. Type \"help\" to see everything I can do."],
    'mood_positive': ["Bot: Great to hear{name}!",
                      "Bot: Glad to hear it{name}!",
                      "Bot: That's good to hear{name}!"],
    'mood_negative': ["Bot: Sorry to hear that{name}. I hope your day gets better.",
                      "Bot: Oh no, sorry to hear that{name}. Maybe a comfy outfit would help?",
                      "Bot: Sorry to hear that{name}. I'm here if you need anything."],
    'mood_neutral': ["Bot: Thanks for telling me{name}!",
                     "Bot: Got it{name}. Let me know if you need anything."],
    'small_talk_bye': ["Bot: Bye{name}! Type \"exit\" whenever you want to close the chat.",
                       "Bot: See you{name}! Type \"exit\" to close the chat."],
    'small_talk_compliment': ["Bot: Thank you{name}, that's kind of you!",
                              "Bot: Aw, thanks{name}! Happy to help."],
    'small_talk_weather': ["Bot: I can't check the weather, but tell me what it's like and I'll plan an outfit for it, e.g. \"an outfit for a cold day\".",
                           "Bot: I don't have a forecast, sorry{name}! If you tell me the weather, I can pick something to wear for it."]
}

leave_words = ['leave', 'i want to leave', 'i wanna leave', 'let me leave', 'leave me', 'leave me alone', 'go away',
               'i quit', "i'm done", 'im done', 'i am done', 'close', 'close the chat', 'close chat', 'end the chat',
               'end chat', 'leave the chat', 'leave chat', 'i want to go', 'i have to go', 'i need to go', 'gotta go']

name_intro_words = ["i'm", 'im', 'i am', "it's", 'its', 'this is']

wellbeing_words = ['mental help', 'mental health', 'depressed', 'depression', 'suicidal', 'suicide', 'kill myself',
                   'self harm', 'self-harm', 'hurt myself', 'want to die', 'end my life', 'panic attack']

intent_guard_words = {
    'outfit': ['outfit', 'outfits', 'wear', 'wearing', 'clothes', 'clothing', 'dress', 'dressed', 'put on'],
    'ask_name': ['name', 'who am i', 'call me', 'called'],
    'small_talk_identity': ['you', 'your', 'yourself', "you're", 'u', 'ur']
}