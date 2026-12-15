
from research.relevance_scorer import calculate_relevance
import re
import math
from collections import Counter
from functools import lru_cache

from sentence_transformers import SentenceTransformer
import numpy as np


# --------------------------------------------------
# 1. TEXT TOKENIZATION
# --------------------------------------------------

def tokenize(text):
    """Convert text into lowercase tokens."""
    return re.findall(r"\b[a-z0-9]+\b", str(text).lower())


# --------------------------------------------------
# 2. EVIDENCE IDENTIFICATION
# --------------------------------------------------

def get_bm25_document_key(evidence):
    """
    Create a consistent identity for a BM25 evidence record.
    Prefer database ID; otherwise use content identity.
    """
    if evidence.get("id") is not None:
        return ("id", str(evidence["id"]))

    return (
        "content",
        evidence.get("company_id"),
        evidence.get("company_domain"),
        evidence.get("evidence_type"),
        evidence.get("evidence_text")
    )


def get_evidence_key(evidence):
    """
    Create a consistent identity for an evidence record.
    Retained for compatibility with other project modules.
    """
    if evidence.get("id") is not None:
        return evidence["id"]

    return (
        evidence.get("company_id"),
        evidence.get("company_domain"),
        evidence.get("evidence_type"),
        evidence.get("evidence_text")
    )


# --------------------------------------------------
# 3. BM25 SCORING
# --------------------------------------------------

def calculate_bm25_scores(
    evidence_records,
    icp,
    bm25_corpus=None
):
    """
    Positive-IDF BM25 scoring.

    Corpus statistics are calculated from the shared corpus.
    Scores are calculated only for candidate evidence.

    Every candidate must belong to the shared corpus.
    """

    if not evidence_records:
        return []

    # If no shared corpus is supplied, use candidate evidence.
    if bm25_corpus is None:
        bm25_corpus = evidence_records

    # Handle an empty corpus.
    if not bm25_corpus:
        return [
            {
                "index": i,
                "bm25_raw_score": 0.0,
                "bm25_score": 0.0
            }
            for i in range(len(evidence_records))
        ]

    # Validate that all candidates belong to the shared corpus.
    corpus_keys = {
        get_bm25_document_key(document)
        for document in bm25_corpus
    }

    for candidate in evidence_records:
        candidate_key = get_bm25_document_key(candidate)

        if candidate_key not in corpus_keys:
            raise ValueError(
                "Candidate evidence is missing from the shared "
                f"BM25 corpus: {candidate_key}"
            )

    # Extract ICP criteria.
    criteria = icp.get("criteria", {})

    keywords = criteria.get("keywords", [])
    target_signals = criteria.get("target_signals", [])

    query_text = " ".join(
        str(item)
        for item in keywords + target_signals
    )

    query_tokens = sorted(set(tokenize(query_text)))

    # No query terms means no keyword relevance.
    if not query_tokens:
        return [
            {
                "index": i,
                "bm25_raw_score": 0.0,
                "bm25_score": 0.0
            }
            for i in range(len(evidence_records))
        ]

    # Tokenize the shared corpus.
    corpus_tokens = [
        tokenize(
            f"{item.get('evidence_type', '')} "
            f"{item.get('evidence_text', '')}"
        )
        for item in bm25_corpus
    ]

    total_documents = len(corpus_tokens)

    document_lengths = [
        len(document)
        for document in corpus_tokens
    ]

    average_length = (
        sum(document_lengths) / total_documents
        if total_documents > 0
        else 0
    )

    if average_length == 0:
        return [
            {
                "index": i,
                "bm25_raw_score": 0.0,
                "bm25_score": 0.0
            }
            for i in range(len(evidence_records))
        ]

    # Calculate document frequency.
    document_frequency = Counter()

    for document in corpus_tokens:
        document_frequency.update(set(document))

    # Calculate positive, smoothed IDF.
    idf = {}

    for term in query_tokens:
        frequency = document_frequency.get(term, 0)

        idf[term] = math.log(
            1 + (
                total_documents - frequency + 0.5
            ) / (
                frequency + 0.5
            )
        )

    # BM25 parameters.
    k1 = 1.5
    b = 0.75

    def calculate_raw_score(document_tokens):
        """Calculate the raw BM25 score for one document."""

        term_frequency = Counter(document_tokens)
        document_length = len(document_tokens)

        score = 0.0

        for term in query_tokens:
            frequency = term_frequency.get(term, 0)

            if frequency == 0:
                continue

            denominator = frequency + k1 * (
                1 - b + b * document_length / average_length
            )

            score += idf[term] * (
                frequency * (k1 + 1)
            ) / denominator

        return score

    # Calculate the maximum reference score using the full corpus.
    corpus_scores = [
        calculate_raw_score(document)
        for document in corpus_tokens
    ]

    maximum = max(corpus_scores, default=0.0)

    # Score only candidate evidence.
    results = []

    for index, evidence in enumerate(evidence_records):
        document_tokens = tokenize(
            f"{evidence.get('evidence_type', '')} "
            f"{evidence.get('evidence_text', '')}"
        )

        raw_score = calculate_raw_score(document_tokens)

        normalized_score = (
            (raw_score / maximum) * 100
            if maximum > 0
            else 0.0
        )

        results.append({
            "index": index,
            "bm25_raw_score": round(raw_score, 4),
            "bm25_score": round(normalized_score, 2)
        })

    return results


# --------------------------------------------------
# 4. SEMANTIC MODEL
# --------------------------------------------------

@lru_cache(maxsize=1)
def load_embedding_model():
    """
    Load the embedding model once and reuse it.
    """
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )


# --------------------------------------------------
# 5. SEMANTIC SCORING
# --------------------------------------------------

def calculate_semantic_scores(evidence_records, icp):
    """
    Calculate semantic similarity between ICP requirements
    and evidence records.

    Returns scores between 0 and 100.
    """

    if not evidence_records:
        return []

    criteria = icp.get("criteria", {})

    keywords = criteria.get("keywords", [])
    target_signals = criteria.get("target_signals", [])

    query_text = " ".join(
        str(item)
        for item in keywords + target_signals
    )

    if not query_text.strip():
        return [
            {
                "index": i,
                "semantic_score": 0.0
            }
            for i in range(len(evidence_records))
        ]

    documents = []

    for evidence in evidence_records:
        evidence_type = evidence.get("evidence_type", "")
        evidence_text = evidence.get("evidence_text", "")

        documents.append(
            f"{evidence_type}. {evidence_text}"
        )

    model = load_embedding_model()

    # Generate normalized embeddings.
    query_embedding = model.encode(
        query_text,
        normalize_embeddings=True
    )

    document_embeddings = model.encode(
        documents,
        normalize_embeddings=True
    )

    # Dot product of normalized embeddings = cosine similarity.
    similarities = np.dot(
        document_embeddings,
        query_embedding
    )

    results = []

    for index, similarity in enumerate(similarities):
        score = max(
            0.0,
            min(float(similarity), 1.0)
        ) * 100

        results.append({
            "index": index,
            "semantic_score": round(score, 2)
        })

    return results


# --------------------------------------------------
# 6. HYBRID SIGNAL SCORING
# --------------------------------------------------

def calculate_hybrid_signal_scores(
    evidence_records,
    icp,
    bm25_corpus=None
):
    """
    Combine BM25, semantic similarity and ICP relevance.

    evidence_records:
        Evidence belonging to current candidate companies.

    bm25_corpus:
        Shared evidence corpus used for BM25 statistics.
    """

    if not evidence_records:
        return []

    # 1. BM25 keyword relevance.
    bm25_results = calculate_bm25_scores(
        evidence_records,
        icp,
        bm25_corpus=bm25_corpus
    )

    # 2. Semantic similarity.
    semantic_results = calculate_semantic_scores(
        evidence_records,
        icp
    )

    results = []

    for index, evidence in enumerate(evidence_records):

        bm25_score = bm25_results[index]["bm25_score"]

        semantic_score = semantic_results[index]["semantic_score"]

        relevance_input = {
            "signal_type": evidence.get("evidence_type", ""),
            "evidence_text": evidence.get("evidence_text", "")
        }

        relevance_result = calculate_relevance(
            relevance_input,
            icp
        )

        icp_relevance = relevance_result["relevance_score"]

        # 3. Combine the three scoring components.
        hybrid_score = (
            bm25_score * 0.35
            + semantic_score * 0.45
            + icp_relevance * 0.20
        )

        results.append({
            "index": index,
            "bm25_score": bm25_score,
            "semantic_score": semantic_score,
            "icp_relevance": icp_relevance,
            "matched_keywords": relevance_result["matched_keywords"],
            "hybrid_signal_score": round(hybrid_score, 2)
        })

    return results
