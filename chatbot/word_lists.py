
yes_words = ['yes', 'y', 'yeah', 'yep', 'yup', 'ya', 'sure', 'correct',
             'right', 'ok', 'okay', 'yes please']
no_words = ['no', 'n', 'nope', 'nah', 'no thanks', 'no thank you', 'not now', 'not right now', 'maybe later', 'later', 'not today', "i'm good", 'im good', "i'm fine", 'im fine', 'no need', 'skip']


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


cancel_words = ['cancel', 'stop', 'never mind', 'nevermind', 'forget it',
                'quit', 'abort', 'start over', "i've changed my mind", 'not anymore']

help_words = ['help', 'help me', 'help please', 'please help', 'i need help',
              'what do you mean', 'what does that mean', "i don't understand", 'i dont understand',
              "i don't get it", 'i dont get it', 'confused', 'huh',
              'options', 'what are the options', 'what are my options', 'what can i say',
              'what can i choose', 'what do i say',
              'not sure', "i'm not sure", 'im not sure', "i don't know", 'i dont know', 'idk']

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
slot_names = {
    'top': 'top',
    'dress': 'dress',
    'mid': 'mid layer',
    'outer': 'outer layer',
    'bottom': 'bottom',
    'legwear': 'legwear',
    'shoes': 'shoes'
}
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
number_words = {
    '1': 1, 'first': 1,
    '2': 2, 'two': 2, 'second': 2,
    '3': 3, 'three': 3, 'third': 3,
    '4': 4, 'four': 4, 'fourth': 4,
    '5': 5, 'five': 5, 'fifth': 5
}

delete_words = ['delete', 'remove', 'get rid', 'forget', 'erase']

skip_words = ['skip', 'skip it', 'skip this', 'skip this question', 'skip the question',
              'next', 'next question', 'pass', 'move on', 'you choose', 'you pick', 'just pick',
              'whatever', 'any', "doesn't matter", 'doesnt matter', "i don't mind", 'i dont mind', 'go ahead']