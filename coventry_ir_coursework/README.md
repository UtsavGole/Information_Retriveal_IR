# Coventry Search Engine & Document Classifier

A complete Information Retrieval system implemented in Python with a Flask web interface. This project features a custom BFS web crawler for Google Scholar, a Vector Space Model search engine using TF-IDF and Cosine Similarity, and a Naive Bayes document classifier.

## Project Structure

```
coventry_ir_coursework/
├── crawler/            # BFS Crawler implementation
├── index/              # and Inverted Indexing logic
├── search/             # Ranking (TF-IDF) and Query Processing
├── classification/     # Naive Bayes Model training and prediction
├── webapp/             # Flask Web Application
├── requirements.txt    # Dependencies
└── report_support.md   # Viva defense notes and design justification
```

## Prerequisites

- Python 3.10+
- Internet connection (for crawling)

## Installation

1. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Mac/Linux
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage Instructions

### 1. Crawling Data
The crawler starts from a seed profile and collects publication metadata.

```bash
python -m crawler.scholar_crawler
```
*Note: This will save JSON files to `crawled_data/`. The crawler honors `robots.txt` politeness.*

### 2. Building the Index
After crawling, build/update the inverted index:

```bash
python -m index.index_updater
```
*This generates `index/index.pkl` containing the inverted index and document metadata.*

### 3. Training the Classifier
Train the Naive Bayes model on the provided dataset:

```bash
python -m classification.train_nb
```
*This generates `classification/model.pkl`.*

### 4. Running the Web Application
Start the search engine interface:

```bash
python -m webapp.app
```
Access the app at **http://127.0.0.1:5000**.

## Features

- **Search**: Enter keywords to find publications. Results are ranked by relevance (Cosine Similarity).
- **Grouping**: Group results by Author or Year using the dropdown.
- **Classification**: Switch to the "Document Classifier" tab to predict the category of any text (Business, Entertainment, Health).

## Troubleshooting

- **No Results?** Ensure you have run the crawler and the index updater.
- **Model Error?** Ensure you have run the training script.
- **Missing NLTK data?** The scripts attempt to download them automatically, but you may need to run `import nltk; nltk.download('punkt'); nltk.download('stopwords')` manually if firewalls block it.
