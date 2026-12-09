# The outfit task's logic and wording: finding the details in the input (slot filling), the questions and the
# confirmation, building an outfit from the catalogue, swapping items and describing saved outfits.

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import random
import preprocessing
import word_lists


# ---------------------------------------------------------------------------
# Outfit details
# ---------------------------------------------------------------------------
# Each outfit detail (slot) with the dictionary of words that can fill it, so find_details() can search all four
# with one loop. The dictionaries map what the user says to the value stored ("workout" -> "gym").
detail_lists = [
    ('occasion', word_lists.occasion_words),
    ('weather', word_lists.weather_words),
    ('dress_code', word_lists.dress_code_words),
    ('clothing', word_lists.clothing_words)
]

# ---------------------------------------------------------------------------
# Questions
# ---------------------------------------------------------------------------
# The question for each detail. Each one gives examples of answers the bot understands (prompt design, Lecture 11).
# The dress code isn't here, because its options depend on the occasion.
questions = {
    'clothing': "Bot: Do you like to wear menswear, womenswear, or a mix?",
    'occasion': "Bot: What kind of occasion do you want to dress up for, it could be for work or a date?",
    'weather': "Bot: What's the weather like today, is it warm or cold?",
    'fixed_version': "Bot: Would you like to wear menswear or womenswear?"
    }


# Used by continue_outfit(), collecting_state(), which_detail_state() and main(): returns the question for one
# detail. The dress code question is built from the occasion's options, so work gives
# "Should it be business casual or business formal?".
def question_for(detail, details):
    if detail == 'dress_code':
        codes = word_lists.occasion_dress_codes[details['occasion']]
        return f"Bot: Should it be {' or '.join(codes)}?"
    else:
        return questions[detail]

# Used by continue_outfit(): puts a conversational marker ("First,", "Last question:") after "Bot: ", so the user
# knows where they are in the task (Lecture 11). The question's first letter is lowercased, as it's no longer the
# start of the sentence: "Bot: What kind..." becomes "Bot: First, what kind...".
def with_marker(text, marker):
    return text[:5] + marker + ' ' + text[5].lower() + text[6:]

# Used by normal_state(), offer_state() and collecting_state(): repeats the details just found back to the user,
# e.g. "Got it, work and cold weather." (implicit confirmation, Lecture 11), so a wrong detail can be spotted
# without a yes/no question. The parts are joined like a sentence (aggregation, Lab 3).
def acknowledgement(found):
    # Separate ifs, not elifs, so every detail found is added.
    parts = []
    if 'occasion' in found:
        parts.append(found['occasion'])
    if 'dress_code' in found:
        parts.append(found['dress_code'])
    if 'weather' in found:
        parts.append(f"{found['weather']} weather")
    if 'clothing' in found:
        # "a mix of menswear and womenswear" instead of just "mix" (lexical choice, Lab 3).
        parts.append(clothing_phrases[found['clothing']])
    if 'fixed_version' in found:
        parts.append(found['fixed_version'])
    return f"Bot: Got it, {join_and(parts)}."


# ---------------------------------------------------------------------------
# Wording for sentences
# ---------------------------------------------------------------------------
# How the stored values are worded in a sentence, e.g. "for the gym", "a mix of menswear and womenswear"
# (lexical choice, Lab 3).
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


# ---------------------------------------------------------------------------
# Skip defaults (stuck state)
# ---------------------------------------------------------------------------
# The value used when the user skips a question in the stuck state, and how it's said ("I'll assume mild weather").
# They're the most neutral choices; the dress code's default depends on the occasion, so it's in skip_default().
skip_defaults = {
    'occasion': 'everyday',
    'weather': 'mild',
    'clothing': 'mix',
    'fixed_version': 'menswear'
}
default_phrases = {
    'occasion': 'an everyday casual outfit',
    'weather': 'mild weather',
    'clothing': 'a mix of menswear and womenswear',
    'fixed_version': 'menswear'
}


# Used by stuck_state(): returns the default for a skipped question. For the dress code it's the occasion's first
# option (casual for everyday, business casual for work).
def skip_default(detail, details):
    if detail == 'dress_code':
        return word_lists.occasion_dress_codes[details['occasion']][0]
    else:
        return skip_defaults[detail]


# Used by stuck_question() and stuck_state(): returns how the default is said, e.g. "a business casual style".
def default_phrase(detail, details):
    if detail == 'dress_code':
        return f"a {skip_default(detail, details)} style"
    else:
        return default_phrases[detail]


# ---------------------------------------------------------------------------
# Style check
# ---------------------------------------------------------------------------
# Used by continue_outfit(): if the chosen dress code doesn't suit the occasion ("sporty for a job interview"),
# returns the ones that do, so the bot can check with the user; otherwise returns [], meaning no check is needed.
def better_styles(details):
    # Fixed occasions (wedding...) have no dress codes, so they get [].
    codes = word_lists.occasion_dress_codes.get(details.get('occasion'), [])
    dress_code = details.get('dress_code')
    # No check if there's no dress code yet, the user already said to keep it, or it already suits the occasion.
    if dress_code is None or details.get('style_confirmed') or dress_code in codes:
        return []
    else:
        return codes


# Used by continue_outfit() and style_check_state(): asks whether the user is sure about a style that doesn't suit
# the occasion, and suggests the ones that would, e.g. "Business formal would usually suit it better.".
def style_check_question(details):
    options = all_options('dress_code', details)
    return (f"Bot: A {details['dress_code']} outfit for {occasion_phrases[details['occasion']]}? "
            f"Are you sure? {options.capitalize()} would usually suit it better.")


# ---------------------------------------------------------------------------
# Which detail is wrong
# ---------------------------------------------------------------------------
# Used by which_detail_state() and stuck_state(): finds which detail the user names ("the weather", "change the
# style") and returns it, or None. It matches whole words the same way as find_details(), but finds the names of
# details rather than their values.
def find_detail_name(user_input):
    tokens = preprocessing.preprocess_intent(user_input)
    text = ' ' + ' '.join(tokens) + ' '
    names = sorted(word_lists.detail_name_words.keys(), key=len, reverse=True)
    for name in names:
        if ' ' + name + ' ' in text:
            return word_lists.detail_name_words[name]
    return None


# Used by confirm_state() and which_detail_state(): asks which part of the outfit to change, listing only the parts
# that can change for this outfit, so a wedding gives "occasion or clothing" (prompt design, Lecture 11).
def which_detail_question(details):
    codes = word_lists.occasion_dress_codes.get(details['occasion'], [])
    fixed = details['occasion'] not in word_lists.occasion_dress_codes
    parts = ['occasion']
    # Style is only offered if the occasion has more than one, or one was set; fixed outfits have no style or weather.
    if not fixed and (len(codes) > 1 or details.get('dress_code')):
        parts.append('style')
    if not fixed:
        parts.append('weather')
    parts.append('clothing')
    return f"Bot: Which part should I change: {join_or(parts)}?"


# ---------------------------------------------------------------------------
# Confirmation
# ---------------------------------------------------------------------------
# Used by confirmation_for() and when building the outfit: returns the dress code to use. If the occasion has only
# one option (a job interview is business formal), the question was skipped, so that option is used.
def dress_code_for(details):
    codes = word_lists.occasion_dress_codes.get(details['occasion'], [])
    dress_code = details.get('dress_code')
    if dress_code is None and len(codes) == 1:
        dress_code = codes[0]
    return dress_code


# Used by continue_outfit() and confirm_state(): builds the sentence that repeats every detail back for a yes or no
# (explicit confirmation, Lecture 11), e.g. "So that's a business casual outfit for work in cold weather (menswear),
# is that right?". It's built piece by piece from templates (Lab 3).
def confirmation_for(details, saved_preference):
    occasion = details['occasion']
    # Fixed occasions have no dress code or weather, so those parts are left out.
    fixed = occasion not in word_lists.occasion_dress_codes
    dress_code = dress_code_for(details)
    if dress_code and not fixed:
        outfit_words = f"{dress_code} outfit"
    else:
        outfit_words = "outfit"
    # "an" before a vowel ("an outfit"), otherwise "a" (realisation, Lab 3).
    if outfit_words[0] in 'aeiou':
        article = 'an'
    else:
        article = 'a'
    text = f"{article} {outfit_words} for {occasion_phrases[occasion]}"
    if 'weather' in details and not fixed:
        text = text + f" in {details['weather']} weather"
    # A fixed outfit shows the version chosen; otherwise this task's clothing, or the saved preference.
    if fixed and 'fixed_version' in details:
        clothing = details['fixed_version']
    else:
        clothing = details.get('clothing', saved_preference)
    if clothing:
        text = text + f" ({clothing_phrases[clothing]})"
    return f"Bot: So that's {text}, is that right?"


# ---------------------------------------------------------------------------
# Finding the details and the next question
# ---------------------------------------------------------------------------
# Used by route(), the outfit states and matching_outfits(): finds every outfit detail in the input and returns
# them as a dictionary, e.g. {'occasion': 'gym', 'weather': 'cold'}, so the user can give any number of details
# in one go and the bot only asks for the missing ones (slot filling, Lecture 13).
def find_details(user_input):
    tokens = preprocessing.preprocess_intent(user_input)
    # The tokens joined back into one string, with a space at each end, so ' ' + key + ' ' only matches whole
    # words ("date" isn't found in "update") and two-word keys like "job interview" can still match.
    text = ' ' + ' '.join(tokens) + ' '
    details = {}
    for detail, words in detail_lists:
        # Longest first, so "job interview" is tried before "work" in "a job interview at work".
        keys = sorted(words.keys(), key=len, reverse=True)
        for key in keys:
            if ' ' + key + ' ' in text:
                details[detail] = words[key]
                # The first match fills the slot, then the search moves on to the next detail.
                break
    return details

# Used by continue_outfit(): returns the first detail that still needs asking, in the order from decision 31
# (clothing, occasion, dress code, weather), or None when nothing is missing. Details the bot already knows or
# doesn't need are skipped, so the user is never asked for them.
def next_missing(details,saved_preference):
    # The clothing given in this task, otherwise the one saved from an earlier session.
    preference = details.get('clothing',saved_preference)
    if 'clothing' not in details and saved_preference is None:
        return 'clothing'
    elif 'occasion' not in details:
        return 'occasion'
    # Fixed outfits only come in a menswear and a womenswear version, so a "mix" user is asked which one.
    elif details['occasion'] not in word_lists.occasion_dress_codes and preference == 'mix' and 'fixed_version' not in details:
        return 'fixed_version'
    # Fixed outfits don't need a dress code or the weather.
    elif details['occasion'] not in word_lists.occasion_dress_codes:
        return None
    # The dress code is only asked if the occasion has more than one option.
    elif details.get('dress_code') is None and len(word_lists.occasion_dress_codes[details['occasion']])>1:
        return 'dress_code'
    elif 'weather' not in details:
        return 'weather'
    else:
        return None


# ---------------------------------------------------------------------------
# Listing the options
# ---------------------------------------------------------------------------
# Used by collecting_state(): lists every answer the bot understands for the current question, shown when the
# user asks for help or misses twice in a row (escalating reprompts, decision 31 and Lecture 11).
def all_options(detail, details):
    if detail == 'dress_code':
        options = word_lists.occasion_dress_codes[details['occasion']]
    else:
        # fixed_version also uses clothing_words, as its answers are menswear or womenswear too.
        option_words = {
            'occasion': word_lists.occasion_words,
            'weather': word_lists.weather_words,
            'clothing': word_lists.clothing_words,
            'fixed_version': word_lists.clothing_words
        }
        # Many words map to the same value ("workout" and "exercise" both mean "gym"), so each value is only
        # added once.
        options = []
        for value in option_words[detail].values():
            if value not in options:
                options.append(value)
        # The fixed outfits only come in menswear and womenswear, so "mix" isn't offered.
        if detail == 'fixed_version':
            options = [value for value in options if value != 'mix']
    return join_or(options)


# Used by all_options(): joins a list like a sentence, "a, b or c" (aggregation, Lab 3).
def join_or(options):
    if len(options) == 1:
        return options[0]
    else:
        return ', '.join(options[:-1]) + ' or ' + options[-1]


# ---------------------------------------------------------------------------
# Suggesting an outfit
# ---------------------------------------------------------------------------
# The catalogue items each clothing preference may use (decision 29): menswear only gets unisex items, womenswear
# and mix get unisex and womenswear items.
preference_items = {
    'menswear': ['unisex'],
    'womenswear': ['unisex', 'womenswear'],
    'mix': ['unisex', 'womenswear']
}
# The order the outfit is shown in, from the top down to the shoes (document structuring, Lab 3).
slot_order = ['top', 'dress', 'mid', 'outer', 'bottom', 'legwear', 'shoes']
happy_question = "Bot: Happy with this, or want to swap something?"


# Used by candidates(): checks if one item fits the slot, the allowed clothing, the dress codes and the weather.
# None means "don't check this", so candidates() can switch a filter off.
def fits(item, slot, allowed, dress_codes, weather):
    if word_lists.type_slots.get(item['type']) != slot:
        return False
    elif item['clothing'] not in allowed:
        return False
    # The item only needs one of the dress codes, as an item can suit several (e.g. smart casual and casual).
    elif dress_codes is not None and not any(code in item['dress_codes'] for code in dress_codes):
        return False
    elif weather is not None and weather not in item['weathers']:
        return False
    else:
        return True


# Used by build_outfit() and alternatives(): returns the items that fit a slot, and which filter had to be dropped
# (None, 'weather' or 'dress code'). If nothing fits exactly, the filters are relaxed step by step, so the user still
# gets an outfit and is told what changed (decision 32).
def candidates(slot, details, preference, items):
    allowed = preference_items[preference]
    dress_code = dress_code_for(details)
    weather = details.get('weather')
    # Each try is (dress codes, weather, what was dropped), from the strictest to the loosest.
    tries = [
        ([dress_code], weather, None),
        ([dress_code], None, 'weather')
    ]
    # Then the dress codes 1 step away in dress_code_order, then 2 steps away, and so on.
    order = word_lists.dress_code_order
    if dress_code in order:
        position = order.index(dress_code)
        for step in range(1, len(order)):
            nearby = []
            for i in [position - step, position + step]:
                if i >= 0 and i < len(order):
                    nearby.append(order[i])
            if nearby:
                tries.append((nearby, None, 'dress code'))
    # The first try that finds anything is used. The clothing preference is never dropped.
    for codes, try_weather, dropped in tries:
        found = [item for item in items if fits(item, slot, allowed, codes, try_weather)]
        if found:
            return found, dropped
    return [], None


# Used by build_outfit() and pick_best(): returns the highest score, by sorting the scores high to low (Lab 1).
def best_score(found, scores):
    item_scores = [scores[item['type']] for item in found]
    item_scores.sort(reverse=True)
    return item_scores[0]


# Used by build_outfit(): picks a random item among those with the highest score, so outfits vary (decision 32).
def pick_best(found, scores):
    top = best_score(found, scores)
    best = [item for item in found if scores[item['type']] == top]
    return random.choice(best)


# Used by build_outfit(): the extra layers the weather needs (outer when cold, mid and outer when very cold).
def weather_layers(weather):
    layers = []
    if weather == 'very cold':
        layers.append('mid')
    if weather in ['cold', 'very cold']:
        layers.append('outer')
    return layers


# Used by suggest_outfit(): builds an outfit from the catalogue for the user's details (content determination with
# rules and user preferences, Lab 3). Returns {slot: item name} and the notes about anything that had to change.
def build_outfit(details, preference, items, scores):
    weather = details.get('weather')
    dresses, dress_dropped = candidates('dress', details, preference, items)
    tops, top_dropped = candidates('top', details, preference, items)
    bottoms, bottom_dropped = candidates('bottom', details, preference, items)
    # A dress or a top and bottom: a dress is only considered if one fits exactly. If a top and a bottom fit exactly
    # too, the higher score wins (the dress against the average of the top and bottom), and a tie is random.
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
    # The slots to fill, e.g. top, mid, outer, bottom, legwear and shoes for a very cold outfit.
    if use_dress:
        slots = ['dress']
    else:
        slots = ['top']
    slots = slots + weather_layers(weather)
    if not use_dress:
        slots.append('bottom')
    slots = slots + ['legwear', 'shoes']
    chosen = {}
    notes = []
    for slot in slots:
        found, dropped = candidates(slot, details, preference, items)
        name = word_lists.slot_names[slot]
        # Tights are only added under a dress or skirt when it isn't warm, and only if they fit exactly;
        # otherwise the slot is left out without a note.
        if slot == 'legwear':
            has_skirt = 'bottom' in chosen and chosen['bottom']['type'] == 'skirt'
            under_dress_or_skirt = 'dress' in chosen or has_skirt
            cold_enough = weather in ['mild', 'cold', 'very cold']
            if not under_dress_or_skirt or not cold_enough or dropped is not None or not found:
                continue
        if not found:
            notes.append(f"I couldn't find any {name} for this outfit, so I've left it out.")
            continue
        item = pick_best(found, scores)
        chosen[slot] = item
        # If a filter was dropped, the user is told, instead of getting something that quietly doesn't match
        # what they asked for (error handling, Lecture 11).
        if dropped == 'weather':
            notes.append(f"I couldn't find a {name} for {weather} weather, so I've picked the {item['name']}.")
        elif dropped == 'dress code':
            notes.append(f"I couldn't find a {dress_code_for(details)} {name}, so I've picked the {item['name']}.")
    # Only the item names are kept, e.g. {'top': 'white t-shirt', 'bottom': 'blue jeans', ...}.
    outfit = {}
    for slot in chosen:
        outfit[slot] = chosen[slot]['name']
    return outfit, notes


# Used by happy_state(): up to 5 other items that fit the same slot and details, highest score first.
def alternatives(slot, current, details, preference, items, scores):
    found, dropped = candidates(slot, details, preference, items)
    others = [item for item in found if item['name'] != current]
    others.sort(key=lambda item: scores[item['type']], reverse=True)
    return [item['name'] for item in others[:5]]


# Used by suggest_outfit() and the swap: shows the outfit one slot per line, then the notes and the happy question.
def show_outfit(outfit, notes):
    lines = ["Bot: Here's your outfit:"]
    for slot in slot_order:
        if slot in outfit:
            lines.append(f"  {word_lists.slot_names[slot].capitalize()}: {outfit[slot]}")
    for note in notes:
        lines.append("Bot: " + note)
    lines.append(happy_question)
    return '\n'.join(lines)


# ---------------------------------------------------------------------------
# Swapping
# ---------------------------------------------------------------------------
# Used by happy_state() and choose_swap_state(): finds the part of the outfit the user names, from a slot word
# ("shoes", "jacket") or an item type ("jeans" is a bottom), or returns None.
def find_slot(user_input):
    tokens = preprocessing.preprocess_intent(user_input)
    # Spaces at both ends, so only whole words match (as in find_details()).
    text = ' ' + ' '.join(tokens) + ' '
    pairs = list(word_lists.slot_words.items()) + list(word_lists.type_slots.items())
    # Longest first, so "outer layer" is tried before "layer" (the mid layer).
    pairs.sort(key=lambda pair: len(pair[0]), reverse=True)
    for word, slot in pairs:
        # Each word is preprocessed like the input, so both are lemmatised the same way.
        word_text = ' '.join(preprocessing.preprocess_intent(word))
        if ' ' + word_text + ' ' in text:
            return slot
    return None


# Used by happy_state(): asks which part to swap, listing only the parts this outfit has (aggregation, Lab 3).
def which_slot_question(outfit):
    names = [word_lists.slot_names[slot] for slot in slot_order if slot in outfit]
    return f"Bot: Which part would you like to swap: {join_or(names)}?"


# Used by happy_state() and choose_swap_state(): shows the other options numbered from 1, and how to keep the item.
def swap_list(slot, current, options):
    lines = [f"Bot: Here are some other options for the {word_lists.slot_names[slot]}:"]
    for number, option in enumerate(options, start=1):
        lines.append(f"  {number}. {option}")
    lines.append(f"Bot: Which one would you like? Or say none to keep the {current}.")
    return '\n'.join(lines)


# ---------------------------------------------------------------------------
# Saved outfits
# ---------------------------------------------------------------------------
# Used by saved_description(): joins a list like a sentence, "a, b and c" (aggregation, Lab 3).
def join_and(words):
    if len(words) == 1:
        return words[0]
    else:
        return ', '.join(words[:-1]) + ' and ' + words[-1]


# Used by saved_line() and ask_delete(): describes a saved outfit, e.g. "for work in cold weather: a, b and c".
def saved_description(saved):
    text = f"for {occasion_phrases[saved['occasion']]}"
    # Fixed outfits are saved with weather 'any', so the weather is left out for them.
    if saved['weather'] != 'any':
        text = text + f" in {saved['weather']} weather"
    items = [saved['items'][slot] for slot in slot_order if slot in saved['items']]
    return text + ": " + join_and(items)


# Used by outfit_list(): one numbered line of the saved-outfit list.
def saved_line(number, saved):
    return f"  {number}. {saved_description(saved).capitalize()}."


# Used by matching_outfits(): finds an item name or type in the input ("show my outfits with jeans"), or None.
def find_item_filter(user_input, catalogue):
    text = ' ' + user_input.lower().strip(' ?!.') + ' '
    filters = []
    for item in catalogue:
        filters.append(('name', item['name']))
        filters.append(('type', item['type']))
    # Longest first, so the name "blue jeans" is found before the type "jeans"; only whole words match.
    filters.sort(key=lambda pair: len(pair[1]), reverse=True)
    for kind, value in filters:
        if ' ' + value + ' ' in text:
            return (kind, value)
    return None


# Used by matching_outfits(): keeps the saved outfits that match the occasion and the item filter, as
# (number, outfit) pairs (decision 32, "Step 6").
def filter_outfits(saved_outfits, occasion, item_filter, catalogue):
    types = {}
    for item in catalogue:
        types[item['name']] = item['type']
    matches = []
    # Numbered over the full list, so an outfit keeps the same number in every view.
    for number, saved in enumerate(saved_outfits, start=1):
        if occasion is not None and saved['occasion'] != occasion:
            continue
        if item_filter is not None:
            kind, value = item_filter
            names = list(saved['items'].values())
            if kind == 'name' and value not in names:
                continue
            elif kind == 'type' and value not in [types.get(name) for name in names]:
                continue
        matches.append((number, saved))
    return matches


# Used by matching_outfits(): the filter words for the replies, e.g. "work", "jeans" or "work jeans".
def filter_label(occasion, item_filter):
    words = []
    if occasion is not None:
        words.append(occasion)
    if item_filter is not None:
        words.append(item_filter[1])
    return ' '.join(words)


# Used by delete_outfit_handler() and choose_delete_state(): the first number in the input that's in the allowed
# list ("delete outfit 2"), or None.
def find_number(user_input, allowed):
    for word in user_input.lower().strip(' ?!.').split():
        number = word_lists.number_words.get(word)
        # number_words only goes up to 5, so larger numbers are compared with the allowed list as text.
        if number is None:
            for candidate in allowed:
                if word == str(candidate):
                    number = candidate
        if number in allowed:
            return number
    return None


# ---------------------------------------------------------------------------
# Swapping: picking an option
# ---------------------------------------------------------------------------
# Used by choose_swap_state(): returns the option the user picked, by name or by number ("2", "second"), or None.
def pick_option(user_input, options):
    answer = user_input.lower().strip(' ?!.')
    # Names are tried longest first, so a short name isn't found inside a longer one.
    for option in sorted(options, key=len, reverse=True):
        if option in answer:
            return option
    # A number only counts if it's on the list (with 2 options, "3" is a miss).
    for word in answer.split():
        if word in word_lists.number_words and word_lists.number_words[word] <= len(options):
            return options[word_lists.number_words[word] - 1]
    return None
