from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class JDRetriever:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.jd_texts = []
        self.vectors = None

    def build_index(self, jd_list):
        self.jd_texts = jd_list
        self.vectors = self.vectorizer.fit_transform(jd_list)

    def retrieve(self, resume_text, top_k=1):
        resume_vec = self.vectorizer.transform([resume_text])
        scores = cosine_similarity(resume_vec, self.vectors)[0]

        top_idx = scores.argsort()[::-1][:top_k]
        return [self.jd_texts[i] for i in top_idx]