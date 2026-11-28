# Outfit transaction: finding the outfit details in what the user types (decision 31)

import random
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


# How each occasion and clothing value is worded inside a sentence ("for the gym", not "for gym")
# (lexical choice with a rule-based dict, Lab 3)
occasion_phrases = {
    'everyday': 'everyday',
    'work': 'work',
    'job interview': 'a job interview',
    'gym': 'the gym',
    'date night': 'a date night',
    'wedding': 'a wedding',
    'funeral': 'a funeral',
    'graduation': 'a graduation'
}
clothing_phrases = {
    'menswear': 'menswear',
    'womenswear': 'womenswear',
    'mix': 'a mix of menswear and womenswear'
}


# What the bot assumes when the user skips a question (stuck state, decision 34).
# Fixed outfits default to menswear, because menswear means unisex items only (decision 29)
skip_defaults = {
    'occasion': 'everyday',
    'weather': 'mild',
    'clothing': 'mix',
    'fixed_version': 'menswear'
}
# How each default is said back to the user ("I'll assume mild weather"), an implicit confirmation (Lecture 11)
default_phrases = {
    'occasion': 'an everyday casual outfit',
    'weather': 'mild weather',
    'clothing': 'a mix of menswear and womenswear',
    'fixed_version': 'menswear'
}


# The default for a skipped detail. The dress code has no fixed default: it's the occasion's first code
def skip_default(detail, details):
    if detail == 'dress_code':
        return word_lists.occasion_dress_codes[details['occasion']][0]
    return skip_defaults[detail]


# The default for a skipped detail, worded for a sentence
def default_phrase(detail, details):
    if detail == 'dress_code':
        return f"a {skip_default(detail, details)} style"
    return default_phrases[detail]


# The dress codes that suit the occasion better than the one the user gave, or an empty list if theirs fits
# (or they've already said they're sure). Fixed occasions have no dress codes, so they're never checked
def better_styles(details):
    codes = word_lists.occasion_dress_codes.get(details.get('occasion'), [])
    dress_code = details.get('dress_code')
    if dress_code is None or details.get('style_confirmed') or dress_code in codes:
        return []
    return codes


# Ask whether the user really wants a style that doesn't usually suit the occasion (style check, decision 34),
# e.g. "A casual outfit for work? Are you sure? Business casual or business formal would usually suit it better."
def style_check_question(details):
    options = all_options('dress_code', details)
    return (f"Bot: A {details['dress_code']} outfit for {occasion_phrases[details['occasion']]}? "
            f"Are you sure? {options.capitalize()} would usually suit it better.")


# Find the name of a detail in a reply ("change the weather" -> 'weather'), or None.
# Same matching as find_details: lemmatised, whole words, longest name first
def find_detail_name(user_input):
    tokens = preprocessing.preprocess_intent(user_input)
    text = ' ' + ' '.join(tokens) + ' '
    names = sorted(word_lists.detail_name_words.keys(), key=len, reverse=True)
    for name in names:
        if ' ' + name + ' ' in text:
            return word_lists.detail_name_words[name]
    return None


# "Which part should I change?", listing only the parts that apply to these details
# (content determination, Lab 3): no weather for a fixed outfit, and style only where there's a choice or one was given
def which_detail_question(details):
    codes = word_lists.occasion_dress_codes.get(details['occasion'], [])
    fixed = details['occasion'] not in word_lists.occasion_dress_codes
    parts = ['occasion']
    if not fixed and (len(codes) > 1 or details.get('dress_code')):
        parts.append('style')
    if not fixed:
        parts.append('weather')
    parts.append('clothing')
    return f"Bot: Which part should I change: {join_or(parts)}?"


# The dress code given, or the only one the occasion has (a job interview is always business formal)
def dress_code_for(details):
    codes = word_lists.occasion_dress_codes.get(details['occasion'], [])
    dress_code = details.get('dress_code')
    if dress_code is None and len(codes) == 1:
        dress_code = codes[0]
    return dress_code


# Repeat the collected details back and ask the user to confirm them (explicit confirmation, Lecture 11),
# e.g. "So that's a smart casual outfit for a date night in cold weather (menswear), is that right?"
# Details that aren't there are left out
def confirmation_for(details, saved_preference):
    occasion = details['occasion']
    # Fixed occasions (wedding, funeral, graduation) have no dress code and never change with the weather
    fixed = occasion not in word_lists.occasion_dress_codes
    dress_code = dress_code_for(details)
    outfit_words = f"{dress_code} outfit" if dress_code and not fixed else "outfit"
    # "an outfit" but "a casual outfit"
    article = 'an' if outfit_words[0] in 'aeiou' else 'a'
    text = f"{article} {outfit_words} for {occasion_phrases[occasion]}"
    if 'weather' in details and not fixed:
        text = text + f" in {details['weather']} weather"
    # A fixed occasion uses the version picked for it; otherwise the preference given now, or the saved one
    if fixed and 'fixed_version' in details:
        clothing = details['fixed_version']
    else:
        clothing = details.get('clothing', saved_preference)
    if clothing:
        text = text + f" ({clothing_phrases[clothing]})"
    return f"Bot: So that's {text}, is that right?"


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
    # A dress code of None was cleared by a change of occasion, so it counts as missing
    elif details.get('dress_code') is None and len(word_lists.occasion_dress_codes[details['occasion']])>1:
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
    return join_or(options)


# Join a list as "a, b or c" (aggregation, Lab 3)
def join_or(options):
    if len(options) == 1:
        return options[0]
    return ', '.join(options[:-1]) + ' or ' + options[-1]


# ---------------------------------------------------------------------------
# Suggesting an outfit (step 5, decision 32)
# ---------------------------------------------------------------------------

# Which catalogue items each clothing preference may use (decision 29, 26 Nov): menswear is unisex only
preference_items = {
    'menswear': ['unisex'],
    'womenswear': ['unisex', 'womenswear'],
    'mix': ['unisex', 'womenswear']
}
# The order slots are shown in, from the top of the body down (document structuring, Lab 3)
slot_order = ['top', 'dress', 'mid', 'outer', 'bottom', 'legwear', 'shoes']
happy_question = "Bot: Happy with this, or want to swap something?"


# Does an item fit a slot and the filters? A filter of None isn't applied
def fits(item, slot, allowed, dress_codes, weather):
    if word_lists.type_slots.get(item['type']) != slot:
        return False
    if item['clothing'] not in allowed:
        return False
    if dress_codes is not None and not any(code in item['dress_codes'] for code in dress_codes):
        return False
    if weather is not None and weather not in item['weathers']:
        return False
    return True


# The items that could fill a slot, and which filter had to be dropped to find any (None if none were dropped).
# Each try drops one more filter (decision 32, 26 Nov): all filters, then any weather, then the dress code,
# one step at a time: the codes next to it in dress_code_order first, then the ones two steps away, and so on.
# The clothing preference is always kept
def candidates(slot, details, preference, items):
    allowed = preference_items[preference]
    dress_code = dress_code_for(details)
    weather = details.get('weather')
    tries = [
        ([dress_code], weather, None),
        ([dress_code], None, 'weather')
    ]
    order = word_lists.dress_code_order
    # Fixed outfits have no dress code, but they never come here (they use the fixed_outfits table)
    if dress_code in order:
        position = order.index(dress_code)
        for step in range(1, len(order)):
            nearby = [order[i] for i in [position - step, position + step] if 0 <= i < len(order)]
            if nearby:
                tries.append((nearby, None, 'dress code'))
    for codes, try_weather, dropped in tries:
        found = [item for item in items if fits(item, slot, allowed, codes, try_weather)]
        if found:
            return found, dropped
    return [], None


# The highest score among some items. scores maps item type -> profile score (0 if the type has none)
def best_score(found, scores):
    return max([scores[item['type']] for item in found])


# The highest-scoring item; a tie is broken at random (approved 26 Nov), so outfits vary
def pick_best(found, scores):
    top = best_score(found, scores)
    best = [item for item in found if scores[item['type']] == top]
    return random.choice(best)


# The layers the weather adds on top of the basics (26 Nov): cold -> outer; very cold -> mid + outer
def weather_layers(weather):
    layers = []
    if weather == 'very cold':
        layers.append('mid')
    if weather in ['cold', 'very cold']:
        layers.append('outer')
    return layers


# Choose an item for every slot the details need.
# Returns the outfit (slot -> item name) and notes for the user about any filter that had to be dropped
def build_outfit(details, preference, items, scores):
    weather = details.get('weather')
    # A dress or a top + bottom: a dress counts only if one fits without dropping a filter.
    # The higher score wins, and a tie is random, like any other tie
    dresses, dress_dropped = candidates('dress', details, preference, items)
    tops, top_dropped = candidates('top', details, preference, items)
    bottoms, bottom_dropped = candidates('bottom', details, preference, items)
    use_dress = False
    if dresses and dress_dropped is None:
        if tops and bottoms and top_dropped is None and bottom_dropped is None:
            dress_score = best_score(dresses, scores)
            separates_score = (best_score(tops, scores) + best_score(bottoms, scores)) / 2
            if dress_score == separates_score:
                use_dress = random.choice([True, False])
            else:
                use_dress = dress_score > separates_score
        else:
            use_dress = True
    slots = ['dress'] if use_dress else ['top']
    slots = slots + weather_layers(weather)
    if not use_dress:
        slots.append('bottom')
    slots = slots + ['legwear', 'shoes']
    chosen = {}
    notes = []
    for slot in slots:
        found, dropped = candidates(slot, details, preference, items)
        name = word_lists.slot_names[slot]
        if slot == 'legwear':
            # Tights only go under a skirt or a dress when it's mild or colder, and only if they fit exactly
            under = 'dress' in chosen or ('bottom' in chosen and chosen['bottom']['type'] == 'skirt')
            if not under or weather not in ['mild', 'cold', 'very cold'] or dropped is not None or not found:
                continue
        if not found:
            notes.append(f"I couldn't find any {name} for this outfit, so I've left it out.")
            continue
        item = pick_best(found, scores)
        chosen[slot] = item
        # Say which filter was dropped, so the user knows why the item doesn't quite match (honest, Lecture 11)
        if dropped == 'weather':
            notes.append(f"I couldn't find a {name} for {weather} weather, so I've picked the {item['name']}.")
        elif dropped == 'dress code':
            notes.append(f"I couldn't find a {dress_code_for(details)} {name}, so I've picked the {item['name']}.")
    outfit = {}
    for slot in chosen:
        outfit[slot] = chosen[slot]['name']
    return outfit, notes


# Up to 5 other items for a slot, highest score first (decision 32), for the swap list.
# Equal scores keep the catalogue order (sort is stable)
def alternatives(slot, current, details, preference, items, scores):
    found, dropped = candidates(slot, details, preference, items)
    others = [item for item in found if item['name'] != current]
    others.sort(key=lambda item: scores[item['type']], reverse=True)
    return [item['name'] for item in others[:5]]


# The outfit as a list, one line per item ("Top: white t-shirt"), then any notes, then "Happy with this?"
def show_outfit(outfit, notes):
    lines = ["Bot: Here's your outfit:"]
    for slot in slot_order:
        if slot in outfit:
            lines.append(f"  {word_lists.slot_names[slot].capitalize()}: {outfit[slot]}")
    for note in notes:
        lines.append("Bot: " + note)
    lines.append(happy_question)
    return '\n'.join(lines)


# Find the slot a user wants to swap ("swap the jacket", "different trainers"), or None.
# Matches slot words and item types, lemmatised the same way as the input, longest first
def find_slot(user_input):
    tokens = preprocessing.preprocess_intent(user_input)
    text = ' ' + ' '.join(tokens) + ' '
    pairs = list(word_lists.slot_words.items()) + list(word_lists.type_slots.items())
    pairs.sort(key=lambda pair: len(pair[0]), reverse=True)
    for word, slot in pairs:
        word_text = ' '.join(preprocessing.preprocess_intent(word))
        if ' ' + word_text + ' ' in text:
            return slot
    return None


# "Which part would you like to swap: top, bottom or shoes?", listing only the slots in this outfit
def which_slot_question(outfit):
    names = [word_lists.slot_names[slot] for slot in slot_order if slot in outfit]
    return f"Bot: Which part would you like to swap: {join_or(names)}?"


# The numbered swap list, e.g. "Here are other shoes: 1. black smart shoes 2. ... Which one would you like?"
def swap_list(slot, current, options):
    lines = [f"Bot: Here are some other options for the {word_lists.slot_names[slot]}:"]
    for number, option in enumerate(options, start=1):
        lines.append(f"  {number}. {option}")
    lines.append(f"Bot: Which one would you like? Or say none to keep the {current}.")
    return '\n'.join(lines)


# ---------------------------------------------------------------------------
# Saved outfits (step 6): showing, filtering and deleting
# ---------------------------------------------------------------------------

# Join a list as "a, b and c" (aggregation, Lab 3)
def join_and(words):
    if len(words) == 1:
        return words[0]
    return ', '.join(words[:-1]) + ' and ' + words[-1]


# One saved outfit described in a phrase, e.g. "for work in cold weather: white dress shirt, black wool coat
# and black smart shoes" (aggregation, Lab 3). Fixed outfits were saved with weather "any", which is left out
def saved_description(saved):
    text = f"for {occasion_phrases[saved['occasion']]}"
    if saved['weather'] != 'any':
        text = text + f" in {saved['weather']} weather"
    items = [saved['items'][slot] for slot in slot_order if slot in saved['items']]
    return text + ": " + join_and(items)


# A numbered line in the saved-outfits list: "  1. For work in cold weather: ..."
def saved_line(number, saved):
    return f"  {number}. {saved_description(saved).capitalize()}."


# Find an item filter in a request ("my outfits with jeans", "the navy blazer"): a catalogue item name or type.
# Returns ('name', 'navy blazer'), ('type', 'jeans') or None. Longest first, so "navy blazer" beats "blazer"
def find_item_filter(user_input, catalogue):
    text = ' ' + user_input.lower().strip(' ?!.') + ' '
    filters = []
    for item in catalogue:
        filters.append(('name', item['name']))
        filters.append(('type', item['type']))
    filters.sort(key=lambda pair: len(pair[1]), reverse=True)
    for kind, value in filters:
        if ' ' + value + ' ' in text:
            return (kind, value)
    return None


# The saved outfits that match the filters, each with its number. Numbers come from the full list
# (1 = newest), so they stay the same in every view and deleting by number is never ambiguous
def filter_outfits(saved_outfits, occasion, item_filter, catalogue):
    types = {}
    for item in catalogue:
        types[item['name']] = item['type']
    matches = []
    for number, saved in enumerate(saved_outfits, start=1):
        if occasion is not None and saved['occasion'] != occasion:
            continue
        if item_filter is not None:
            kind, value = item_filter
            names = list(saved['items'].values())
            if kind == 'name' and value not in names:
                continue
            if kind == 'type' and value not in [types.get(name) for name in names]:
                continue
        matches.append((number, saved))
    return matches


# How a filter is said in a sentence ("work", "navy blazer", "work navy blazer"), or '' with no filter
def filter_label(occasion, item_filter):
    words = []
    if occasion is not None:
        words.append(occasion)
    if item_filter is not None:
        words.append(item_filter[1])
    return ' '.join(words)


# Find an outfit number in a reply ("2", "outfit 7", "the second one"), if it's one of the numbers allowed
def find_number(user_input, allowed):
    for word in user_input.lower().strip(' ?!.').split():
        number = word_lists.number_words.get(word)
        if number is None:
            for candidate in allowed:
                if word == str(candidate):
                    number = candidate
        if number in allowed:
            return number
    return None


# The option the user picked, by number ("2", "the second one") or by name ("the black heels"), or None
def pick_option(user_input, options):
    answer = user_input.lower().strip(' ?!.')
    # Names first, longest first, so a name containing a number word still matches
    for option in sorted(options, key=len, reverse=True):
        if option in answer:
            return option
    for word in answer.split():
        if word in word_lists.number_words and word_lists.number_words[word] <= len(options):
            return options[word_lists.number_words[word] - 1]
    return None
