# Coursework plan: ideas so far

These are the ideas you've decided on or floated for the final coursework, collected in one place. It's **not the final design**. Before we design the final chatbot, we read every lecture (including any still missing, like Lecture 10) and update this file.

**Deadline:** 9 December 2026, on Moodle.
**Order of work:** the checkpoint first (16 November), then Lab 2 onwards, then this.

---

## The three deliverables

| Deliverable | Weight | What it is |
|---|---|---|
| Chatbot | 30% | A Python chatbot that helps the user complete a transaction |
| Report | 50% | Up to 2,000 words, ACM single-column template |
| Video | 20% | A narrated demo, up to 5 minutes |

- The coursework is **70% of the module**. Late penalty: 5% per working day.
- Each deliverable gets the mark of its **weakest criterion**, so robustness beats cleverness.

**From the brief (checked 17 Nov):**
- **Expected features:** intent matching, identity management, **transactions** (the main functionality), information retrieval / QA, small talk. Anything a library does for you earns no credit.
- **Conversational design principles to implement and discuss:** prompt design, discoverability, error handling, personalisation, confirmation, context.
- **Report structure:** title, AI statement, introduction, chatbot architecture (functionality, implementation, justification, with diagrams), conversational design, evaluation (usability testing **and** performance testing), discussion. Architecture + conversational design ≈ 2/3 of the words. 2,000 words ±10%, single-column ACM template, one PDF.
- **Video:** up to 5 minutes ±10%, narrated, showing the system **in use** (not code or slides), covering every feature and every design principle.
- **Marking criteria:** report (architecture description, design principles description, evaluation, discussion, writing quality); system (core architecture: runs without errors, data files and paths, **comments**, robust features; design principles: coverage, quality, robustness); video (time and clarity, features, design principles).
- **Submit:** project as a zip, report as a PDF, video in a common format.
- **AI policy:** allowed for code completion, bug finding, and understanding topics. **Not allowed** to write the code (even if reshaped later) or the report (even if rephrased later). Cite inspiration and reference code you use in comments.
- **Allowed libraries:** the Python standard library, numpy, scipy, scikit-learn and nltk (not `nltk.chat`).
- **AI rule:** AI must not write your code or report (confirmed in the brief). It can explain, plan and help debug. Keep a log for the report's AI statement.
- **Your rule:** only use tools that appear in the course materials.

---

## Domain: personal wardrobe curation

> It's on the spec's official list of domains, so no approval is needed.

The user can do **two tasks**. Each one ends in something concrete, which is what makes it a transaction and not just advice.

### Task 1: an outfit for an occasion
1. The user asks for an outfit, e.g. for a wedding, an interview or a night out.
2. The bot gathers the details: occasion, weather, style, budget and colours.
3. The bot suggests an outfit from the catalogue.
4. The user confirms it or swaps items.
5. The bot **saves the outfit**.

### Task 2: what to add to my wardrobe
1. The user asks what they should add to their wardrobe.
2. The bot needs to know what the user already owns: the user tells it, or it remembers from last time.
3. The bot suggests the gaps.
4. The user picks some.
5. They're **added to a shopping list or order**.

---

## Architecture ideas

### Storage: SQLite
- `sqlite3` is in the standard library and in Lab 0 (section 4.1.3).
- It stores the **clothing catalogue** (with structured fields like category, colour, price and occasion), plus each **user's wardrobe and saved outfits**.
- SQL can't do similarity. On startup, read the item IDs and descriptions into a Python list, then fit TF-IDF on that list. When the catalogue changes, re-read it and re-fit.
- SQL can **filter first** (e.g. only shoes, or under £50), and then TF-IDF ranks what's left by description.

### Search: your Lab 1 engine
- `CountVectorizer(analyzer=preprocess)` + `TfidfTransformer` + cosine (scipy or numpy) + ranking with tuples.
- It's used for catalogue search, QA and small talk.

### Intent matching
- **First:** similarity-based (as for the checkpoint), comparing the input with example utterances for each intent.
- **Later (after Lab 2):** train a classifier as the "machine learning-based" option the spec mentions.
- **For the report:** keep both, test them on the same inputs, and compare their accuracy (Lab 4 covers how to evaluate intent routing). That covers "rigorous performance testing".
- A classifier needs many labelled examples per intent, so plan time to write them.

### Identity management
- Upgrade your Lab 0 Ex 11: spot "my name is X" / "call me X" at any point in the chat, answer "what is my name?", don't save empty names, and keep the name in one variable.

### Question answering
- Use the same engine on question–answer pairs: match the closest question and reply with its answer.
- You could add a wardrobe FAQ (sizes, care, returns) alongside the general QA dataset.

### Small talk
- Write pairs of example phrases and replies for topics like how are you, thanks, who are you, the weather, a joke and goodbye. Match them with cosine.
- Give each topic 2 or 3 replies chosen at random, so it doesn't repeat itself.
- Sometimes use the user's name, and steer back to the task ("Want help picking an outfit?").
- Optional: multi-turn follow-ups.
- Watch out for negation: "not good" must not get "Great to hear!" (Lecture 13).

---

## The six conversational design principles

Each one is marked **twice**: in the code, and in the report with example dialogues. Sources are Lectures 11 and 13.

| Principle | Ideas for the wardrobe bot |
|---|---|
| **Prompt design** | Conversational markers: timelines ("First…", "Almost done…"), acknowledgements ("Got it"), positive feedback. Ask one thing at a time with constrained prompts, e.g. "What's the occasion? For example, a wedding or an interview." |
| **Discoverability** | Answer "what can you do". Make "help" a universal command. Give contextual hints about what the user can do next. |
| **Error handling** | A threshold fallback. Escalating reprompts that say what's expected. Never blame the user. Never crash. |
| **Personalisation** | The user's name, a "welcome back" message, time-of-day greetings, and remembering the user's wardrobe, style and sizes in SQLite. |
| **Confirmation** | Explicit confirmation before saving or ordering. Implicit confirmation elsewhere ("OK, a formal outfit for a wedding…"). Three-tiered confidence from the similarity score: act, ask "did you mean…?", or reprompt. |
| **Context** | Track which stage of the transaction the user is at. Let the user say "make it cheaper" or "swap the shoes" without repeating everything. Fill several details at once if the user gives them (Lecture 13's pizza example). |

---

## Report and video (to plan later)

- **Evaluation:** use Lab 4 (performance testing and usability testing, e.g. the Chatbot Usability Questionnaire) and Lab 1 Task 8's threshold table.
- **Ethics:** Lecture 12 (ethics by design) may be useful for the discussion section.
- The video needs to show every feature and principle in under 5 minutes.

---

## Still to do before the final design

- [ ] Get the checkpoint done (16 November).
- [ ] Do Labs 2, 3 and 4.
- [ ] Get any missing lectures (Lecture 10) and read **all** lectures.
- [ ] Turn these ideas into a final design: intents, dialogue flow, database tables and sample dialogues (Lecture 11 suggests writing sample dialogues and a flow diagram first).
