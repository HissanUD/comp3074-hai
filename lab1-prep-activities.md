# Lab 1 prep: activities to do before the tasks

Work through these in order. Altogether they take about 3 to 4 hours, and it's fine to split them over a few sittings. The answers are in a separate file, [lab1-prep-answers.md](lab1-prep-answers.md). Only check them after you've written your own.

You'll need: paper and a pen, a calculator, and Python with `numpy`, `scipy`, `scikit-learn` and `nltk` installed.

---

## Part A: Hand calculations (about 2 to 4 hours the first time)

Do all of Part A on paper, without code. The point is to feel what the code does.

**The mini corpus.** Use these three documents:

- **d1:** "The cat sat on the mat."
- **d2:** "The dog chased the cat, and the cat ran."
- **d3:** "Dogs and cats are friends."

**Preprocessing rules.** Lowercase everything, remove punctuation, and remove these stop words: *the, on, and, are, a*. Then stem with these rules: dogs → dog, cats → cat, chased/chasing → chase, friends → friend. Leave every other word as it is.

**Logs.** Use the natural log, `ln` (this is what scikit-learn uses).

### A1. Tokens and vocabulary (lab section 3.1)

> **Why:** every search engine starts by turning text into terms. The vocabulary *is* the list of dimensions every document and query vector will live in, so if this step is wrong, every number after it is wrong. The token vs term difference is also what makes counting (A2) mean anything.

1. Write the list of tokens for each document after preprocessing.
2. Write the vocabulary in alphabetical order. How many terms are there? That's the number of dimensions of your vector space.
3. How many tokens are there in d2? How many terms? Why are these different?

### A2. The document-term matrix with raw counts (sections 3.1 and 5.1)

> **Why:** this matrix is what `CountVectorizer.fit_transform` returns. Drawing it yourself means that when you print the sklearn output later, you'll know exactly what each row, column and number is. The transpose question matters because the inverted index (A4) is built from the term-document view.

4. Draw the document-term matrix: one row per document, one column per term, with raw counts.
5. Now draw the same information as a **term-document** matrix. What operation turns one into the other? (Section 5.3 names it.)

### A3. Term weighting (section 3.2)

> **Why:** raw counts make common words and long documents dominate. Each weighting fixes a different problem, and TF-IDF is the one your chatbot's QA matching will use. Doing it by hand shows you *why* a word like "cat" that's in every document stops counting, which you'll need to explain in your report.

6. Redo the matrix with **binary** weights.
7. Redo it with **log-frequency** weights, log(1 + f). Which cell changes the most compared to raw counts, and why?
8. Work out the **document frequency** *n* of every term, then its **IDF**, ln(N / n), with N = 3.
9. Which term gets an IDF of exactly 0? Explain in one sentence why that makes sense for a search engine.
10. Redo the matrix with **TF-IDF** weights: log(1 + f) × ln(N / n).

### A4. Build an inverted index (section 5.3)

> **Why:** a real search engine never stores the full matrix, because almost every cell is 0. The inverted index is how it stores only what matters and finds matching documents fast. Seeing that your table *already is* an index once you drop the 0s is the key idea of section 5.3.

11. Write the inverted index as a list of postings with term frequencies, in the style of the lab's code, for example `cat: {d1: 1, d2: 2, d3: 1}`.
12. Using only the index (don't look at the documents), which documents match the Boolean query **dog AND cat**? Which match **sat AND dog**?
13. Why is an inverted index more efficient than a full matrix for a big corpus? Answer in your own words, without copying the lab's numbers.

### A5. The query and cosine similarity (sections 5.2 and 6.1)

> **Why:** this is the actual search step: the query becomes a vector and gets compared with every document. It's exactly what your chatbot does when a user asks a question and you pick the best answer from your QA dataset. Comparing raw counts with TF-IDF shows you why weighting changes which answer wins.

The query is: **"dog chasing cats"**.

14. Preprocess the query and turn it into a vector in the same vector space as A1.
15. Compute the cosine similarity between the query and each document using **raw counts**. Show your working: dot product, the two norms, and the division.
16. Repeat with **TF-IDF** weights. Weight the query the same way as the documents.
17. Write the ranking (best first) under each weighting. What happened to d1's score under TF-IDF, and why? Is that better or worse behaviour?
18. Now take the query **"dog chasing a mouse"**. What happens to "mouse" when you turn it into a vector, and why? (Look for the sentence about this in section 6.1.) What should a good search engine tell the user if *every* query word is unknown? (Section 7.4.)

### A6. Evaluation (section 9)

> **Why:** you can't say a search engine is "good" without measuring it. Precision, recall and nDCG are how Task 7 and your coursework report will judge your QA matching, so you need to be able to compute them and say what each one rewards.

Suppose a human judged relevance for the query "dog chasing cats" as follows: **d2 = 2** (very relevant), **d3 = 1** (somewhat relevant), **d1 = 0** (not relevant).

19. For **binary** relevance, treat a grade of 1 or more as relevant. Using your TF-IDF ranking, compute **Precision@1**, **Precision@2**, **Recall@1** and **Recall@2**.
20. Compute **nDCG@3** for your TF-IDF ranking. Use DCG = Σ relᵢ / log₂(i + 1), where i is the rank (this is the version Task 7 asks for).
21. Now imagine a bad search engine that ranked them d1, d3, d2. Compute its nDCG@3. Explain why it's lower even though it returned the same three documents.

### A7. Task 1 prediction

> **Why:** predicting before running tests whether you actually understand cosine similarity, rather than just reading the output. If your prediction is wrong, that's the bit to go back and re-read.

22. Look at Task 1 in the lab (q = [1, 2, 0, 0, 0, 0] and d1 to d4). **Without running anything**, predict the four cosine similarities and write one sentence explaining your prediction. Don't run it until Part B (stage B4).

---

## Part B: Build a mini search engine yourself (about 1.5–2 hours)

Instead of running the lab's snippets one by one, you **write the search engine yourself**, in stages. Use the same 3 documents and preprocessing rules as Part A, so you can check every number against your hand calculations. Look things up in the lab when you need them, then close it and write the code yourself.

Keep it all in one file, e.g. `mini_search.py`. After each stage, run it and check it before moving on. Don't build everything first and test at the end.

### B1. Preprocess (lab 3.1, 4.4; your Lab 0 code)

> **Why:** the same preprocessing must run on documents *and* queries, or they won't share terms. This function becomes the front end of your chatbot, so building and testing it now saves you time later.

Write a function `preprocess(text)` that returns a list of clean tokens: tokenise, lowercase, remove stop words, then stem or lemmatise. You can reuse your Lab 0 `process()` function.

- **Check:** your three documents give the same tokens as your A1 answer. They might not match exactly if NLTK's stemmer or lemmatiser treats a word differently from the Part A rules. Note any difference and why.

### B2. Vocabulary and count matrix in plain Python (lab 3.1, 5.1)

> **Why:** building it without scikit-learn means you know what `CountVectorizer` is doing for you. When sklearn gives an odd result later, you'll be able to tell what went wrong.

Without scikit-learn, using only lists, dicts and loops:

1. Build the **vocabulary**: a sorted list of every distinct token across all documents.
2. Build the **document-term matrix**: one list of counts per document, in vocabulary order.

- **Check:** print it. It should match your A2 table.

### B3. Term weighting (lab 3.2)

> **Why:** this turns your A3 formulas into code, and checks your hand answers at the same time. If the code and your paper disagree, one of them has a mistake, and finding it is where the learning happens.

Write a function that takes the count matrix and a weighting name (`'binary'`, `'log'` or `'tfidf'`) and returns the weighted matrix. Use the lab's formulas: `log(1 + f)` and `log(1 + f) × log(N / n)`. Use `math.log` or `numpy.log` (both are natural log).

- **Check:** compare all three against your A3 answers. "cat" should have IDF exactly 0.

### B4. Cosine similarity (lab 6.1)

> **Why:** cosine is the scoring function of your whole search engine. The zero-vector check matters because a user query with no known words produces exactly that, and a chatbot that crashes or prints `nan` fails the error-handling criterion.

Write your own `cosine(a, b)` with numpy (`dot` and `norm`).

- **Check 1:** run **Lab 1 Task 1's** vectors through it and compare with your A22 prediction.
- **Check 2:** what happens if one vector is all zeros? Make your function return 0 instead of crashing or giving `nan`.

### B5. Search (lab 5.2, 7.1, 7.3)

> **Why:** this joins everything into a working search loop, which is the core of your chatbot's question answering. Reusing the documents' vocabulary and IDF is the rule most people get wrong, and getting it right here means you won't get it wrong in the coursework.

Put it together:

1. Ask for a query with `input()` in a loop that stops when you type `exit`.
2. Preprocess the query with the **same** `preprocess` function.
3. Turn it into a vector using the **documents' vocabulary**, not a new one. Words not in the vocabulary are ignored.
4. Weight it the same way as the documents (for TF-IDF, use the documents' IDF values).
5. Compute the cosine with every document and print them ranked, with document ID and score.

- **Check:** "dog chasing cats" gives the same scores and ranking as your A5 answers.

### B6. Redo it with scikit-learn (lab 4.1–4.3)

> **Why:** the lab tasks and your chatbot will use scikit-learn, not your hand-built version. Comparing the two shows you what sklearn changes (smoothed IDF, normalisation) so its numbers don't surprise you. The fit vs transform experiment shows the most common bug in student chatbots.

Now rebuild B2–B5 with `CountVectorizer` and `TfidfTransformer` (or `TfidfVectorizer`, which does both). Pass your `preprocess` function as the `analyzer` (lab 4.4).

- **Compare** scikit-learn's TF-IDF numbers with yours. They'll differ slightly. Print `.idf_` and find out why. (Hint: scikit-learn adds 1 to the IDF, uses `1 + log(f)` for `sublinear_tf`, and normalises each row.) Do the rankings still agree?
- **The one experiment you must do, because it breaks most chatbots:** fit on your 3 documents, then `transform(["dog chasing a mouse"])`. Then try `fit_transform(["dog chasing a mouse"])` on a fresh vectorizer instead. Compare the shapes. Which one can you compare with your documents, and why?

### B7. Confidence threshold and fallback (lab 7.4)

> **Why:** cosine always picks *some* best document, even for nonsense. Without a threshold your chatbot confidently gives wrong answers. The fallback message is part of the error-handling design principle the coursework marks.

If the best score is below a threshold (try 0.1), print a helpful message such as *"Sorry, I couldn't find anything relevant. Try different words."* instead of a ranking. Then test it with a query like "pizza recipe".

- **Think:** how did you choose the threshold? What goes wrong if it's too high, or too low? You'll have to justify a threshold like this in your coursework report.

### Optional extras

> **Why:** these aren't required, but each one links to something later: B8 to lab 5.3, B9 to making your chatbot start fast, and B10 to seeing how the engine behaves on real-sized text.

- **B8. Inverted index (lab 5.3):** build `{term: {doc_id: count}}` from your tokens and check it against A11. Then answer A12's Boolean queries with code.
- **B9. Save and load (lab 2.2):** save your fitted vectorizer with `pickle` or `joblib`, then load it in a new run and search without re-fitting.
- **B10. Real data:** point your engine at the Gutenberg books from lab section 4 and search them.

When B1–B7 work, you've done most of Lab 1 Tasks 1, 3 and 4, and built the core of your chatbot's question-answering matching.

---

## Part C: Explain the pipeline in your own words (about 30 minutes)

> **Why:** you've now done each piece separately. Writing the two algorithms from memory and drawing them as one diagram shows you can see the whole system, and that's what you'll need to describe in the report and the video.

Write these on paper, without the lab open.

23. **The indexing algorithm (3 steps).** Write each step in your own words. Next to each step, write which lab section explains it and which scikit-learn function does it.
24. **The search algorithm (6 steps).** Do the same.
25. Draw one diagram that joins both algorithms: documents go in on the left, a ranked list comes out on the right. Mark where `fit` happens and where `transform` happens.
26. Add a box for the **confidence threshold** (section 7.4). Show both fallbacks: a warning message, and query expansion.

---

## Part D: Concept questions (about 30 minutes)

> **Why:** the calculations show you *how*; these questions check *why*. Your report is marked on justifying design choices (why TF-IDF, why this threshold, why remove stop words), and these are the same arguments in short form.

Answer each in two or three sentences, out loud or on paper. If you can't, re-read the section in brackets.

27. Why do long documents cause a problem for raw counts, and how do binary and log weighting each help? (3.2)
28. Cosine similarity already ignores document length. So why do we still need TF-IDF? (end of 4.2)
29. What's the difference between `fit`, `transform` and `fit_transform`? Why must a query only ever be `transform`ed? (4.3)
30. What's the difference between `analyzer='char'` and `analyzer='char_wb'`? Give the character bigrams of "red cat" for both. (4.4)
31. What extra information can a posting store besides the document ID, and what is each piece used for? (5.3)
32. Why is "a query is just another document" a useful idea? (5.2)
33. Why is showing "nothing relevant, try rephrasing" better than showing no results? Which HAI idea from the lectures does this connect to? (7.4.1)
34. In query expansion, why should added terms get less weight than the user's own words? Give an example with synonyms. (7.4.2)
35. Define synonym, meronym and hyponym/hypernym, with one example each. (footnote 6)
36. Give one QA situation where removing stop words would hurt and one where it would help. (8)
37. When would you care more about recall than precision? Give two examples. (9.3)
38. Why does nDCG need an "ideal" DCG? What would go wrong without it? (9.4)

---

## Part E: Get ready for the tasks

> **Why:** so nothing blocks you once you start the tasks. A missing dataset or a broken install halfway through Task 2 wastes a sitting.

- [ ] Download the **IMDB movie review dataset** from Moodle (Tasks 2, 3 and 5 need it). It isn't in the project files yet.
- [ ] Check that `import numpy, scipy, sklearn, nltk` all work, and that `nltk.download('stopwords')` and `nltk.download('wordnet')` have been run.
- [ ] Set up one folder for Lab 1 with your `mini_search.py` and a `data/` folder.
- [ ] Read Task 8 again. It's the same idea as the question-answering part of your checkpoint, so plan to spend real time on it.
- [ ] Skip section 10 (BERT and spaCy) for now. It isn't allowed in the coursework. Task 7 uses it, so leave Task 7 until last.

When you're done with Parts A to D, check [lab1-prep-answers.md](lab1-prep-answers.md) and send me anything that didn't match. Then start Task 1.
