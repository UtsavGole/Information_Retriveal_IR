import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize

# Download necessary NLTK data if not present
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)

class TextPreprocessor:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.stemmer = PorterStemmer()
        # Add common academic stop words if necessary
        self.stop_words.update(['et', 'al', 'doi', 'abstract'])

    def preprocess(self, text, stem=True):
        """
        Full preprocessing pipeline:
        1. Lowercasing
        2. Tokenization
        3. Punctuation removal
        4. Stopword removal
        5. (Optional) Stemming
        """
        if not text:
            return ""

        # 1. Lowercasing
        text = text.lower()

        # 2. Tokenization
        tokens = word_tokenize(text)

        processed_tokens = []
        for token in tokens:
            # 3. Remove punctuation/special chars
            # We keep alphanumeric tokens only
            if token.isalnum(): 
                # 4. Remove stop words
                if token not in self.stop_words:
                    if stem:
                        # 5. Stemming
                        processed_tokens.append(self.stemmer.stem(token))
                    else:
                        processed_tokens.append(token)
        
        return " ".join(processed_tokens)

    def tokenize_only(self, text):
        """Used if we want just tokens without stemming for some checks."""
        if not text:
            return []
        text = text.lower()
        tokens = word_tokenize(text)
        return [t for t in tokens if t.isalnum()]
