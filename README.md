# COMP3074 Human-AI Interaction

Lab work and the coursework chatbot for COMP3074 (University of Nottingham).

## Layout

| Folder | Contents |
|---|---|
| `chatbot/` | The coursework chatbot (QA dataset goes in `chatbot/data/`, not included) |
| `labs/lab0/` | Lab 0: text preprocessing and a name-remembering chatbot |
| `labs/lab1/` | Lab 1: TF-IDF search engine with cosine similarity |
| `docs/` | Planning notes, including the checkpoint plan |

## Setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Some scripts also need NLTK data (`punkt`, `stopwords`, `wordnet`, `averaged_perceptron_tagger_eng`, `universal_tagset`), downloaded with `nltk.download(...)`.

Course datasets come from Moodle and are not included in this repository.
