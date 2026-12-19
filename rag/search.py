"""Basit vektör arama: karakter n-gram TF-IDF (Türkçe ekler için). Model indirmesi gerektirmez."""
import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer

chunks = json.loads((Path(__file__).parent/"chunks.json").read_text(encoding="utf-8"))
def norm(x): return x.replace("İ", "i").replace("I", "ı").lower()
vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), preprocessor=norm, sublinear_tf=True)
matrix = vec.fit_transform(f"{c['title']} {c['section']} {c['text']}" for c in chunks)

def search(query, k=4):
    scores = (matrix @ vec.transform([query]).T).toarray().ravel()
    return [dict(chunks[i], score=round(float(scores[i]), 3)) for i in scores.argsort()[::-1][:k] if scores[i] > 0]

if __name__ == "__main__":
    import sys
    for r in search(" ".join(sys.argv[1:]) or "sessiz prizli kafe"): print(r["score"], r["id"], r["title"], "-", r["section"])
