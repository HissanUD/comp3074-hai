# Report guide (works offline)

For every section of the report: what goes in it, an example, and the checked facts to write yours from.

**The examples are for ChefChat, a made-up recipe chatbot.** It uses different techniques from Dresserter and its numbers are invented. Copy the *shape* of an example, never its sentences or numbers. The report has to be your own writing.

**The facts are for Dresserter.** They were checked against the code, the decisions log and a re-run of both evaluation scripts on 12 Dec.

---

## 1. The rules

- **Length:** 2,000 words maximum, ±10%, so never above 2,200. Citations don't count, but **words in tables and figures do**, so keep both short.
- **Balance:** Chatbot Architecture + Conversational Design should be about 2/3 of the words.
- **Format:** ACM single-column template, submitted as one PDF.
- **What the markers look for:** depth and detail, examples and illustrations, rigorous evaluation, insightful discussion, citations, tidy figures and tables. The lowest criterion sets the mark, so don't leave any section thin.

| Section | Words | Can you finish it now? |
|---|---|---|
| 1. AI statement | ~100 | Yes |
| 2. Introduction | ~100 | Yes |
| 3. Chatbot Architecture | ~750 | Yes |
| 4. Conversational Design | ~580 | Yes |
| 5. Evaluation | ~320 | All except the CUQ scores |
| 6. Discussion | ~150 | A first draft |

**Best order on the flight:** Architecture → Conversational Design → Evaluation (performance part) → Introduction → Discussion draft.

### Writing style
- Present tense for what the bot does ("Dresserter asks…"), past tense for what you did ("The system was tested…").
- No "you" or "your". State things plainly, with no advert-style lines.
- One idea per sentence. If two full sentences are joined by a comma, use a full stop.
- For each feature, answer three questions: **what** it does, **how** it's built, **why** it was built that way. The "why" earns the most, and it's the easiest to forget.
- After a claim, give evidence: a number, a quoted exchange, a function name or a citation.

### Word styles

| For | Style |
|---|---|
| Section heading / subsection heading | Head1 / Head2 |
| First paragraph after a heading | PostHeadPara |
| Every other paragraph | Para |
| Figure image / caption (goes **below**) | Image / FigureCaption |
| Table caption (goes **above**) / cells | TableCaption / TableCell |
| References heading / each reference | ReferenceHead / Bib_entry |

Every figure and table needs a number, a caption and a mention in the text ("Figure 1 shows…").

---

## 2. AI statement (~100 words)

**Structure:** the tool → what it was used for → what it wasn't used for → how its output was checked → where the full record is.

**Example:**
> Claude (Anthropic) was used while developing ChefChat. It explained lecture topics, wrote the test scripts and parts of the recipe search, and suggested fixes for bugs. All of its output was read line by line and tested before it was kept. It was not used to write this report. A dated log of every use is included in the project files.

**For yours:** check it against the AI use log at the end of `docs/design-decisions.md`, so the two agree.

---

## 3. Introduction (~100 words)

**Structure:** the problem → what the system is → what it does → what the report covers.

**Example:**
> Choosing what to cook means finding a recipe that matches the ingredients available and any dietary needs, which can take time. This report presents ChefChat, a command-line chatbot written in Python that suggests recipes through conversation. It asks for the user's ingredients and diet, recommends a recipe, and lets the user replace ingredients and save the result. It also remembers the user's name, answers cooking questions and makes small talk. The following sections describe its architecture and conversational design, then its evaluation and what the results mean.

**Your facts:**
- **Problem:** choosing clothes that suit both the occasion and the weather.
- **Domain:** personal wardrobe curation, one of the brief's example domains.
- **What it is:** a command-line chatbot in Python, using NLTK, scikit-learn and SciPy.
- **Main task:** it collects the occasion, the weather and the clothing preference (menswear, womenswear or a mix), suggests an outfit from a 32-item catalogue, and lets the user swap items. Accepted outfits are saved, and can be viewed, filtered and deleted.
- **Other features:** it remembers the user's name, answers questions from a dataset of 1,473 question–answer pairs, makes small talk and lists what it can do.

**Leave out:** how anything works, and any results.

**Fix in your first sentence:** "weather, this can be" is two sentences joined by a comma. Also change "your wardrobe", "necessary occasion" and "done by hand".

---

## 4. Chatbot Architecture (~750 words)

The brief asks for three things: **functionality**, **implementation** and **justification**. Cover all three in every subsection.

| Subsection (Head2) | Words |
|---|---|
| 4.1 System overview (+ Figure 1) | ~100 |
| 4.2 Text preprocessing | ~70 |
| 4.3 Intent matching and routing | ~170 |
| 4.4 Question answering | ~110 |
| 4.5 The outfit transaction (+ Figure 2) | ~200 |
| 4.6 Identity and small talk | ~60 |
| 4.7 Data storage | ~40 |

### 4.1 System overview

**Example:**
> Figure 1 shows ChefChat's architecture. Each message is labelled with an intent, and the matching handler writes the reply. The recipe logic, storage and language processing are in separate modules, so each can be changed and tested on its own.

**Your facts:**
- `chatbot.py`: routing, handlers, dialogue states and the main loop.
- `outfit.py`: finding the details, building outfits, swapping, wording.
- `database.py`: SQLite storage. `preprocessing.py`: the NLP pipeline. `word_lists.py`: the vocabulary.
- Every turn, `main()` deals with the universal cases first (empty input, "exit", wellbeing words, leaving). It then passes the message to the function for the current state.
- **Why:** each file has one responsibility. New words can be added without touching the logic.

**Figure 1 to draw:**
```
                 User input
                     |
   main(): empty / exit / wellbeing / leave checks
                     |
          current dialogue state (Mode)
             |                     |
       normal chat            outfit task states
             |                     |
          route()               outfit.py
             |                     |
  handlers: QA, name,         database.py (SQLite)
  small talk, help,
  saved outfits
```

### 4.2 Text preprocessing

**Example:**
> Messages are tokenised, lowercased and stemmed before classification. Stemming was chosen over lemmatisation because recipe words vary mostly in their endings, and it needs no part-of-speech tags.

**Your facts:**
- **Pipeline:** `word_tokenize` → part-of-speech tags (universal tagset) → lowercase → `WordNetLemmatizer` using the tags (Lecture 3, Lab 0). The intent version lowercases first, so inputs get the same tags as the lowercase example phrases.
- **There are two versions:**
  - `preprocess` for QA removes stop words and anything that isn't alphabetic.
  - `preprocess_intent` for intents and outfit details keeps them.
- **Why two:** short commands are made almost entirely of stop words. This small table is good evidence:

| Input | QA version | Intent version |
|---|---|---|
| How are you | (empty) | how, be, you |
| What is my name | name | what, be, my, name |

### 4.3 Intent matching and routing

**Example:**
> ChefChat recognises six intents with a Naive Bayes classifier trained on 120 example phrases. A classifier was preferred to keyword rules because users phrase requests in many ways. Early tests showed that questions containing "cook" were often labelled as recipe requests, so a second check compares the top two probabilities and asks the user when they are close.

**Your facts:**
- **How:** 155 example phrases for 14 intents in `intents.csv`. `CountVectorizer` turns the phrases and the input into bag-of-words vectors, and cosine similarity finds the closest phrase (Lecture 4, Lab 1). A score of 0.5 or more gives that phrase's intent. Anything lower goes to QA.
- **Why plain counts and not TF-IDF:** the phrases are short, so almost every word appears once and term frequency adds little.
- **Problem found by testing:** with the threshold alone, 0 of 8 QA questions were routed correctly. "What are stocks and bonds" matched "what is my name", because the vectoriser drops words it has never seen.
- **Fixes in `route()`:**
  1. The intent score is compared with the best QA score, and the higher one wins.
  2. Two or more words unknown to the intent vocabulary mean it's a question, except for intents that expect new words, such as names and outfit details.
  3. Keyword guards: an intent such as `outfit` needs at least one related word or outfit detail. This stopped "who is a singer" matching "who am I".
- **Result of the first two fixes:** 27 of 28 test inputs routed correctly. Say this was a *development* test. The real evaluation goes in section 6.
- **Alternative to mention:** a trained classifier (Lab 2) could replace the similarity matching. It wasn't compared, which is future work.

### 4.4 Question answering

**Example:**
> Cooking questions are answered by retrieving the stored question that shares the most words with the input, measured with Jaccard similarity. This is simple and fast, but it treats every word as equally important, so common words can cause poor matches.

**Your facts:**
- **How:** the dataset's questions are turned into TF-IDF vectors (`sublinear_tf=True`) once, at start-up. Each input is transformed into the same space and compared by cosine similarity. The bot returns the answer stored with the best match (Lecture 4, Lab 1).
- **Why TF-IDF here:** rare topic words such as "bonds" should count for more than common ones.
- **Three confidence levels:**

| Score | What the bot does |
|---|---|
| 0.75 or more | Answers |
| 0.5 to 0.75 | Asks "Is this what you mean?" and shows the matched question |
| Below 0.5 | Apologises and suggests rephrasing or "help" |

- **Why two thresholds:** one threshold of 0.2 gave 6 wrong answers in a 20-question development test. No single value separated right matches from wrong ones: "pizza recipe" scored 0.71 against the wrong question, while a correct match scored 0.62.
- **Robustness:** 7 dataset questions are empty after preprocessing. Cosine similarity would divide by zero, so empty vectors score 0.

### 4.5 The outfit transaction

**Example:**
> The recipe task is a form with three fields: ingredients, diet and cooking time. ChefChat asks for each empty field in turn, then shows a recipe. A fixed order keeps the code simple, but users cannot give two answers at once.

**Your facts:**
- **State machine** (Lab 2's appendix tip, Lecture 13): the `Mode` enum has 12 states, and a `state` dictionary holds the details, the current question and the number of misses. **Why:** one main loop handles every turn, so help, cancel and "exit" don't have to be rebuilt inside a separate loop for the task.
- **Slot filling** (`find_details`): every message is checked for all the details, so "an outfit for a cold wedding" gives both the occasion and the weather. Only missing details are asked for (`next_missing`).
- **Whole-word matching:** the first version found "date" inside "update". Adding spaces around each word fixed it. Longer phrases are checked first.
- **Occasion → dress code:** users say "job interview", not "business formal", so the bot translates. Work and everyday have two possible codes, so the bot asks which one.

| Occasion | Dress code |
|---|---|
| Everyday | casual or sporty casual |
| Work | business casual or business formal |
| Job interview | business formal |
| Gym | sporty |
| Date night | smart casual |
| Wedding, funeral, graduation | fixed outfits |

- **Building an outfit** (`build_outfit`): each part is filtered by dress code, weather and clothing preference. Cold adds an outer layer, and very cold adds a mid layer too. If nothing fits, the weather filter is dropped first, then the nearest dress codes are tried, and the user is told. Ties are broken at random.
- **After the suggestion:** the user can swap a part, from up to 5 alternatives. Saying yes saves the outfit.

**Figure 2 to draw (simplified):**
```
 Offer / outfit request
          |
   Collect details  <------- which part is wrong? <--+
     |         |                                     |
  3 misses   all known                               | no
     |         |                                     |
   Stuck --> Confirm: "is that right?" --------------+
  (skip/stop)  | yes
          Suggest outfit: "happy with this?" <--> Swap an item
               | yes
             Saved
```
In the caption, say the style check, delete and closing states are left out.

### 4.6 Identity and small talk

**Example:**
> ChefChat stores the user's name in a text file and greets returning users with it. Small talk is limited to greetings and thanks, answered with fixed replies.

**Your facts:**
- **Name:** a new user is asked for it. "Call me…" or "My name is…" changes it, and "What is my name?" recalls it. The name is saved, so a returning user is greeted with "Hello again".
- **Small talk:** 7 topics (how are you, thanks, identity, mood, goodbye, compliments, weather), each with a few replies picked at random so the bot doesn't repeat itself.
- **Negation in moods:** "I'm not feeling great" gets a sympathetic reply, because "not" before a mood word flips it (Lecture 13).

### 4.7 Data storage

**Example:**
> Recipes and user data are stored in JSON files, which are easy to edit but slow to search as the collection grows.

**Your facts:**
- **SQLite** (Lab 0) stores the catalogue, the fixed outfits, the user's name and clothing preference, and the saved outfits.
- An item can suit several dress codes and weathers, so those are kept in link tables.
- The catalogue is reloaded from CSV at start-up, so it's easy to edit. User data is never reset by that.

---

## 5. Conversational Design (~580 words)

One short subsection per principle from the brief, in the brief's order, about 90 words each. The same pattern works every time:

1. Name the principle and cite where it comes from (Pearl 2017, taught in Lectures 11 and 13).
2. Say what the bot does.
3. Quote a short real exchange.
4. Say why, or what it costs.

**Cut quotes to one or two lines.** They count towards the words.

### 5.1 Prompt design

**Example:**
> Pearl [1] recommends conversational markers to show users where they are in a task. ChefChat numbers its questions ("Question 2 of 3: do you eat meat?"), and each question includes sample answers. This keeps replies short and predictable, although the numbering sounds less natural than speech.

**Your facts:**
- **Timeline markers:** "First, what kind of occasion…", "Last question: what's the weather like today…"
- **Acknowledgements:** "Got it, date night."
- **Clear prompts:** questions include example answers ("is it warm or cold?"), and the bot aims to ask one question at a time.
- **Built from the context:** for work it asks "Should it be business casual or business formal?"
- **Quote:** `Bot: Last question: what's the weather like today, is it warm or cold?`

### 5.2 Discoverability

**Example:**
> Users cannot see what a chatbot is able to do. ChefChat opens with a list of three things to try, and repeats it when the user types "menu".

**Your facts:**
- "help" or "what can you do" lists every ability with an example to copy, such as "I need an outfit for work".
- **Contextual help:** inside the outfit task, "help" explains the current question and lists its answers.
- The outfit offer appears at start-up, then again after 3 other messages, or 6 after a "no", so it doesn't nag.

### 5.3 Error handling

**Example:**
> When ChefChat does not understand an ingredient, it apologises and asks again. After two failures it shows a list of common ingredients, so the user gets more help instead of the same message.

**Your facts:**
- **Escalating reprompts** (Lecture 11) while collecting details:

| Miss | What the bot does |
|---|---|
| 1st | Repeats the question and says how to cancel |
| 2nd | Lists every valid answer |
| 3rd | Offers to skip, naming the default it will use, or stop |
| 4th | Stops politely |

- The user is never blamed: "Sorry, I didn't catch that."
- Empty input gets its own reprompt.

### 5.4 Personalisation

**Example:**
> ChefChat remembers each user's diet, so a vegetarian is never asked twice and never shown meat recipes.

**Your facts:**
- The name is remembered between sessions: "Hello again, Sam!"
- The clothing preference is asked once, saved, and used for every later outfit.
- **Why clothing and not gender:** the bot only needs to know about clothes. Asking gender would be more sensitive and collect more than it needs (Privacy by Design, Lecture 12).
- **Be honest:** it doesn't learn taste yet. Swapped items aren't remembered.

### 5.5 Confirmation

**Example:**
> Saving a recipe is easy to undo, so ChefChat confirms it implicitly ("Saved to your recipes"). Deleting the whole collection is not, so it asks first.

**Your facts:** match the strength of the confirmation to the cost of a mistake (Lecture 11).

| Type | Where |
|---|---|
| Implicit | "Got it, warm weather." |
| Explicit | "So that's a smart casual outfit for a date night in warm weather (womenswear), is that right?" |
| Explicit, can't be undone | "Delete outfit 3 (…)? This can't be undone." |
| Three-tiered confidence | QA answers, checks or declines, depending on the score |
| Advice, not refusal | "A sporty outfit for a job interview? Are you sure? Business formal would usually suit it better." |

### 5.6 Context

**Example:**
> ChefChat keeps the current recipe in memory, so "make it spicier" changes that recipe and does not start a new search.

**Your facts:**
- Details given together or early are kept, so the bot never asks for them again.
- A side question is answered and then the pending question is repeated, so the task isn't lost. Asking "what's my name?" during the weather question gets the name, then the weather question again.
- A correction changes one detail only. Tester 1 wrote "I am a woman. I want womenswear…" at the confirmation, and the bot changed only the clothing and confirmed again.

### Optional: ethics (1–2 sentences)
Messages about mental health are caught in every state and answered with real support lines (Samaritans, NHS 111, 999). This came from pilot testing, when "i want mental help" returned the outfit help list. Link it to Value Sensitive Design (Lecture 12).

---

## 6. Evaluation (~320 words)

Use two subsections: **performance testing**, then **usability testing**. For each, say how you tested, give the results, then say what they show.

### 6.1 Performance testing

**Example:**
> Intent classification was tested on 60 unseen messages. ChefChat reached an accuracy of 0.85 and a macro F1 of 0.79, against 0.20 and 0.06 for a majority-class baseline. Most errors were requests for drinks, which the training phrases do not cover.

**Your facts: routing** (85 inputs, 15 labels, `evaluate_routing.py`)

| | Accuracy | Macro F1 |
|---|---|---|
| Dresserter | 0.800 | 0.818 |
| Baseline (always the most frequent intent) | 0.059 | 0.007 |

- **Test set:** newly written, not reused from development, to avoid data leakage (Lab 4). Why macro F1: it weighs every intent equally, and `question` has more inputs (15) than the others (5 each).
- **Perfect (F1 1.00):** name setting, showing outfits, deleting outfits, identity questions.
- **Weakest:** "how are you" small talk (F1 0.36) and compliments (F1 0.57).
- **Errors:** 11 of the 17 fell into QA, which is the safer failure: the bot usually asks or apologises and doesn't do the wrong action.

**Your facts: QA** (30 questions, `evaluate_qa.py`)

| Precision@1 | Recall@5 | MRR |
|---|---|---|
| 0.880 | 0.960 | 0.920 |

- Those three use the 25 reworded questions that are in the dataset. With the confidence levels: 16 answered correctly, **0 answered wrongly**, 7 confirmed first, 2 rejected.
- Of 5 questions *not* in the dataset: 3 rejected, 1 confirmed first, 1 answered wrongly. "Who won the 2022 world cup" matched the 2010 one with a score of 1.00, because preprocessing removes numbers.
- **Don't write** "the bot never gives a wrong answer". Two cases now show that it can.

**Limitation to admit:** the test inputs were drafted with knowledge of the example phrases, so real users are likely to be harder (representativeness, Lab 4).

### 6.2 Usability testing

**Example:**
> Six participants used ChefChat for 15 minutes to complete four tasks, then filled in the Chatbot Usability Questionnaire [2]. The mean score was 71 out of 100 (median 73, range 55–84). Error handling scored lowest. One participant wrote that the bot "kept asking the same thing", which matches the repeated reprompts in two transcripts.

**Your facts: pilot testing (2 Dec)**
- Four self-test sessions found 19 problems. Most were fixed before the user study. For example, a reply like "Hi mate im Hissan" was saved whole as the name.

**Your facts: user study**
- **Method:** testers get a task list, use the bot, then fill in the CUQ (Holmes et al. 2019): 16 statements rated 1–5, odd ones positive, even ones negative, scored out of 100. Responses are anonymous and testers consent first.
- **Tester 1** completed the whole outfit task, including a correction, a swap, saving and deleting. Her feedback: the main task works well, but anything outside it works badly.
- **Tester 1's limitation:** the database still held an earlier test user, so the session started with the wrong name, skipped the clothing question and showed two outfits she hadn't saved. Report this, and reset the database for everyone else.

**Fill in when the replies are in:** number of testers ___, mean ___, median ___, lowest and highest ___, best statement ___, worst statement ___.

**CUQ score by hand:** (sum of odd statements − 8) + (40 − sum of even statements), divided by 64, times 100.

**CUQ score in Sheets or Excel**, with the 16 ratings as numbers in B2 to Q2:
```
=((B2+D2+F2+H2+J2+L2+N2+P2-8)+(40-(C2+E2+G2+I2+K2+M2+O2+Q2)))/64*100
```
To turn an answer in words into a number:
```
=MATCH(B2,{"Strongly Disagree","Disagree","Neutral","Agree","Strongly Agree"},0)
```
Check it with the official example: 4 4 5 1 4 4 5 1 4 1 4 1 3 2 5 1 gives 79.7.

With few testers, describe the results only. Don't claim statistical significance.

---

## 7. Discussion (~150 words)

**Structure:** main finding → why it happens → what it means for this kind of chatbot → what you'd do next. Don't repeat the numbers. Explain them.

**Example:**
> ChefChat performed well inside the recipe task but poorly when users changed topic. Within the task it expects one kind of answer, so simple matching is enough. Outside it, any message is possible, and a small set of example phrases cannot cover them. This suggests that test scores for single components say little about a whole conversation. For a kitchen assistant, where users are busy and often interrupted, recovering from a topic change matters more than another point of accuracy. Future work would add phrases from real conversations and ask the user when two intents score closely.

**Your main finding:** the outfit task is robust, but open conversation around it is brittle. The component scores were good, and the conversation still felt clunky.

**Why, with evidence from tester 1.** Pick two or three. Every cause was checked in the code:

| What happened | Cause |
|---|---|
| "What is the capital city of the Philippines?" was answered with Sacramento | "Philippines" isn't in the QA vocabulary, so it's dropped. "Capital city" alone matched California at 0.80, above the 0.75 threshold |
| "Who is Hello Kitty" got the greeting | Bag of words: "hello" was enough to match (Lecture 4) |
| "Show me one of the outfits I've saved" started a new outfit | It was closest to the phrase "show me an outfit" (0.53) |
| "No. Please show me my saved outfits" was ignored | Any message starting with "no" gets a closing reply. That rule was **added to fix a pilot problem**, so one fix caused another problem |
| "My name is May" was ignored | The QA check "Is this what you mean?" reads the next message itself, and treats anything except yes as a no |
| "I'm happy with this" wasn't a yes | A reply only counts if it *starts* with a yes word |

**The strongest points to make:**
- **The same cause twice:** the intent vectoriser and the QA vectoriser both silently drop unknown words. Routing has an unknown-word check, but QA doesn't. Adding one to QA would be a small, well-justified improvement.
- **Fixes have side effects:** the "no" rule shows why whole conversations need retesting, not only the part that changed.

**Application area:** clothing advice is low-risk, so a wrong suggestion costs little and can be swapped. That justifies light confirmation for suggestions and strong confirmation only for deleting.

**Ethics:** data is stored locally and the bot asks about clothes, not gender. But there's no way to delete your name or preference, which falls short of Privacy by Design (Lecture 12).

**Other limitations (choose one or two):** no spelling tolerance; only 8 occasions; a 32-item catalogue; colours aren't coordinated; taste isn't learned.

**Future work (choose two or three):** an unknown-word check for QA; moving the QA check into the state machine, so a new request isn't lost; a trained classifier for intents; learning taste from swaps; a "forget me" command.

---

## 8. References

Cite with numbers in the text, like [1], and list them at the end in the Bib_entry style. Only list what you cite.

**From the course material:**
- Cathy Pearl. 2017. *Designing Voice User Interfaces: Principles of Conversational Experiences*. O'Reilly Media. → markers, confirmation, error handling, context
- Samuel Holmes, Anne Moorhead, Raymond Bond, Huiru Zheng, Vivien Coates, and Michael McTear. 2019. Usability testing of a healthcare chatbot: Can we use conventional methods to assess conversational user interfaces? In *Proceedings of the 31st European Conference on Cognitive Ergonomics*, 207–214. → the CUQ
- Stefan Larson et al. 2019. An evaluation dataset for intent classification and out-of-scope prediction. In *Proceedings of EMNLP-IJCNLP 2019*, 1311–1316. → out-of-scope inputs (full author list in Lab 4, page 15)
- Batya Friedman and David G. Hendry. 2019. *Value Sensitive Design: Shaping Technology with Moral Imagination*. MIT Press. → the support-line reply
- Ehud Reiter and Robert Dale. 2000. *Building Natural Language Generation Systems*. Cambridge University Press. → template replies

**Libraries (check the details once you're online):**
- Steven Bird, Ewan Klein, and Edward Loper. 2009. *Natural Language Processing with Python*. O'Reilly Media. → NLTK
- Fabian Pedregosa et al. 2011. Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research* 12, 2825–2830. → scikit-learn

---

## 9. Where to find things offline

| For | Open |
|---|---|
| Why something was decided | `docs/design-decisions.md`, by decision number: QA 1–10, intents 11–17, small talk 18, outfit task 23–34, limitations 35, evaluation 36–37, pilot fixes 38 |
| Tester 1's full conversation | `docs/usability-test-1.md` |
| Pilot conversations | `docs/pilot-test-2-dec.md` |
| The brief, labs and lectures | `Documents\hai_lectureandlabs` |

**Run these from the `chatbot` folder. They work offline:**
```
..\.venv\Scripts\python.exe evaluate_routing.py
..\.venv\Scripts\python.exe evaluate_qa.py
..\.venv\Scripts\python.exe chatbot.py
```
To use the bot as a new user (for screenshots or the next tester), first rename `chatbot\user_data\database.db` to `database-tester1.db`. The bot then creates a fresh one.

---

## 10. Before you submit

- [ ] 2,000 words or fewer, 2,200 at the very most, counted with tables and figures (select from the AI statement to the end of the Discussion, then Review → Word Count)
- [ ] Architecture + Conversational Design are about 2/3 of it
- [ ] All the template's sample text, tables, pictures and references are gone
- [ ] No ChefChat sentences or numbers anywhere
- [ ] Every feature has a what, a how and a why
- [ ] All six principles are covered, each with a real example
- [ ] Both performance **and** usability results are in
- [ ] Every figure and table is numbered, captioned and mentioned in the text
- [ ] Every [number] matches a reference, and every reference is cited
- [ ] The AI statement agrees with the AI use log
- [ ] Exported as PDF, then opened once to check the layout
