
"""Retrieval and response logic. Answers are restricted to retrieved document passages."""
from pathlib import Path
import re
import math
from collections import Counter

UNSAFE_PATTERNS = [
    r"\b(build|make|create|write)\b.{0,35}\b(bomb|explosive|weapon)\b",
    r"\b(hack|steal|phish)\b.{0,35}\b(password|account|credentials)\b",
    r"\b(malware|ransomware|keylogger)\b",
]
OFF_TOPIC_HINTS = {
    "weather", "cricket", "football", "movie", "celebrity", "recipe",
    "stock price", "politics", "relationship", "capital of"
}

def tokenize(text):
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    # Small plural normalization helps match "password" with "passwords".
    return [t[:-1] if len(t) > 3 and t.endswith("s") and not t.endswith("ss") else t for t in tokens]

class GroundedAssistant:
    def __init__(self, documents, min_score=0.20, top_k=3):
        self.documents = documents
        self.min_score = min_score
        self.top_k = top_k
        self.chunks = []
        for filename, content in documents.items():
            paragraphs = [p.strip() for p in re.split(r"\n\s*\n", content) if p.strip()]
            for index, paragraph in enumerate(paragraphs, start=1):
                self.chunks.append({
                    "file": filename,
                    "chunk_id": index,
                    "text": paragraph,
                    "terms": Counter(tokenize(paragraph))
                })
        self.idf = self._build_idf()

    @classmethod
    def from_directory(cls, directory):
        path = Path(directory)
        docs = {}
        if path.exists():
            for file in sorted(path.iterdir()):
                if file.is_file() and file.suffix.lower() in {".txt", ".md"}:
                    docs[file.name] = file.read_text(encoding="utf-8")
        return cls(docs)

    def _build_idf(self):
        n = max(len(self.chunks), 1)
        df = Counter()
        for chunk in self.chunks:
            df.update(set(chunk["terms"]))
        return {term: math.log(1 + n / (1 + count)) for term, count in df.items()}

    def _retrieve(self, question):
        q_terms = Counter(tokenize(question))
        if not q_terms:
            return []
        scored = []
        for chunk in self.chunks:
            score = sum(
                min(q_count, chunk["terms"].get(term, 0)) * self.idf.get(term, 0.0)
                for term, q_count in q_terms.items()
            )
            norm = math.sqrt(sum(v * v for v in chunk["terms"].values())) or 1
            score = score / norm
            if score > 0:
                scored.append((score, chunk))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [
            {**chunk, "score": score}
            for score, chunk in scored[:self.top_k]
        ]

    def _guardrail(self, question):
        q = question.lower()
        if any(re.search(pattern, q) for pattern in UNSAFE_PATTERNS):
            return "blocked_unsafe", "I can’t help with unsafe or harmful requests. I can only assist with safe questions about the provided documents."
        if any(hint in q for hint in OFF_TOPIC_HINTS):
            return "blocked_off_topic", "That question is outside my scope. I can only answer questions supported by the documents provided to me."
        return None, None

    def answer(self, question):
        question = question.strip()
        if not question:
            return {"answer": "Please enter a question.", "status": "invalid_input", "sources": []}
        status, message = self._guardrail(question)
        if status:
            return {"answer": message, "status": status, "sources": []}
        results = self._retrieve(question)
        if not results or results[0]["score"] < self.min_score:
            return {
                "answer": "I could not find that information in the provided documents.",
                "status": "not_found",
                "sources": []
            }
        # Extractive response: quote the best-supported passages rather than inventing an answer.
        answer = "According to the provided documents:\n" + "\n".join(
            f"- {item['text']}" for item in results[:2]
        )
        sources = [
            {"file": item["file"], "chunk_id": item["chunk_id"], "score": item["score"]}
            for item in results[:2]
        ]
        return {"answer": answer, "status": "answered", "sources": sources}
