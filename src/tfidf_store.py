from typing import List, Tuple
from .domain import IVectorStore, Doc
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class TfidfStore(IVectorStore):
    def __init__(self):
        self.vectorizer = TfidfVectorizer(ngram_range=(1,2), min_df=1)
        self.docs: List[Doc] = []
        self.X = None

    def index(self, docs: List[Doc]) -> None:
        self.docs = docs
        self.X = self.vectorizer.fit_transform([d.text for d in docs])

    def search(self, query: str, k: int = 3) -> List[Tuple[Doc, float]]:
        if self.X is None or not self.docs:
            return []
        qv = self.vectorizer.transform([query])
        sims = cosine_similarity(qv, self.X).ravel()
        idx = sims.argsort()[::-1][:k]
        return [(self.docs[i], float(sims[i])) for i in idx]
