import re
import math
from typing import List, Dict, Tuple, Optional
from collections import Counter
from .document_loader import DocumentUnit

class BM25Retriever:
    """A lightweight in-memory BM25-style retriever optimized for slides and pages."""
    def __init__(self, units: List[DocumentUnit]):
        self.units = units
        self.corpus_size = len(units)
        self.doc_tokens: List[List[str]] = []
        self.doc_lens: List[int] = []
        self.avg_doc_len = 0.0
        self.df: Counter = Counter()

        if self.corpus_size > 0:
            for unit in units:
                tokens = self._tokenize(unit.title + " " + unit.text_content)
                self.doc_tokens.append(tokens)
                self.doc_lens.append(len(tokens))
                unique_tokens = set(tokens)
                for t in unique_tokens:
                    self.df[t] += 1
            self.avg_doc_len = sum(self.doc_lens) / float(self.corpus_size)

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        # Lowercase, alphanumeric words
        return re.findall(r"\w+", text.lower())

    def retrieve(self, query: str, top_k: int = 5) -> List[Tuple[DocumentUnit, float]]:
        if not self.units or not query.strip():
            return []

        query_tokens = self._tokenize(query)
        if not query_tokens:
            return [(u, 0.0) for u in self.units[:top_k]]

        k1 = 1.5
        b = 0.75
        scores = []

        for idx, unit in enumerate(self.units):
            doc_len = self.doc_lens[idx]
            tokens = self.doc_tokens[idx]
            token_counts = Counter(tokens)
            score = 0.0

            for q_term in query_tokens:
                if q_term in token_counts:
                    freq = token_counts[q_term]
                    doc_freq = self.df.get(q_term, 0)
                    # Standard BM25 IDF
                    idf = math.log(1 + (self.corpus_size - doc_freq + 0.5) / (doc_freq + 0.5))
                    term_score = idf * ((freq * (k1 + 1)) / (freq + k1 * (1 - b + b * (doc_len / (self.avg_doc_len or 1.0)))))
                    
                    # Extra boost if term appears in title
                    if q_term in self._tokenize(unit.title):
                        term_score *= 1.5
                    
                    score += term_score

            scores.append((unit, score))

        # Sort descending by score
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]


class CourseKnowledgeBase:
    """Manages course lecture documents and provides grounded RAG context."""
    def __init__(self):
        self.units: List[DocumentUnit] = []
        self.retriever: Optional[BM25Retriever] = None

    def add_units(self, new_units: List[DocumentUnit]):
        self.units.extend(new_units)
        self.retriever = BM25Retriever(self.units)

    def clear(self):
        self.units = []
        self.retriever = None

    def get_context_for_query(self, query: str, top_k: int = 6) -> Tuple[str, List[DocumentUnit]]:
        """Retrieves top relevant units and formats them as grounded context."""
        if not self.retriever or not self.units:
            return "No lecture material uploaded yet.", []

        results = self.retriever.retrieve(query, top_k=top_k)
        retrieved_units = [unit for unit, score in results if score > 0]

        # If keyword search didn't find specific matches, fallback to sample units
        if not retrieved_units:
            retrieved_units = self.units[:top_k]

        context_blocks = []
        for unit in retrieved_units:
            context_blocks.append(
                f"--- SOURCE: {unit.identifier} | Title: {unit.title} ---\n"
                f"{unit.text_content}\n"
            )

        return "\n".join(context_blocks), retrieved_units

    def get_full_curriculum_text(self, max_units: int = 50) -> str:
        """Returns consolidated content for exam paper or MCQ generation across all slides."""
        blocks = []
        for unit in self.units[:max_units]:
            if unit.text_content.strip():
                blocks.append(f"[{unit.identifier}]: {unit.text_content}")
        return "\n\n".join(blocks)

    def get_all_images(self) -> List[DocumentUnit]:
        """Returns all image units (diagrams, screenshots)."""
        return [u for u in self.units if u.image is not None]
