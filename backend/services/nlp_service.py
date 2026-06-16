"""
NLP analysis of startup pitches using VADER sentiment (lightweight).
Custom keyword extraction and innovation scoring.
Fully offline — no large model downloads needed.
"""

import re
import math
from collections import Counter
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

# Try VADER, fall back to simple rule-based sentiment
try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    VADER_AVAILABLE = True
except ImportError:
    VADER_AVAILABLE = False
    logger.warning("vaderSentiment not installed, using basic sentiment analysis")


# Common English stopwords
STOPWORDS = {
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your",
    "yours", "yourself", "yourselves", "he", "him", "his", "himself", "she", "her",
    "hers", "herself", "it", "its", "itself", "they", "them", "their", "theirs",
    "themselves", "what", "which", "who", "whom", "this", "that", "these", "those",
    "am", "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
    "having", "do", "does", "did", "doing", "a", "an", "the", "and", "but", "if",
    "or", "because", "as", "until", "while", "of", "at", "by", "for", "with",
    "about", "against", "between", "through", "during", "before", "after", "above",
    "below", "to", "from", "up", "down", "in", "out", "on", "off", "over", "under",
    "again", "further", "then", "once", "here", "there", "when", "where", "why",
    "how", "all", "both", "each", "few", "more", "most", "other", "some", "such",
    "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very", "s",
    "t", "can", "will", "just", "don", "should", "now", "d", "ll", "m", "o", "re",
    "ve", "y", "ain", "aren", "couldn", "didn", "doesn", "hadn", "hasn", "haven",
    "isn", "ma", "mightn", "mustn", "needn", "shan", "shouldn", "wasn", "weren",
    "won", "wouldn", "also", "would", "could", "may", "shall", "might", "must",
    "like", "use", "using", "used", "new", "way", "one", "make", "well", "get",
}

# Innovation vocabulary with weights
INNOVATION_VOCAB = {
    "ai": 3, "artificial intelligence": 3, "machine learning": 3, "deep learning": 3,
    "neural": 2, "blockchain": 2, "disruption": 2, "disruptive": 2,
    "scalable": 2, "platform": 2, "autonomous": 3, "automation": 2,
    "predictive": 2, "real-time": 2, "api": 1, "cloud": 1,
    "optimization": 2, "algorithm": 2, "data-driven": 2, "quantum": 3,
    "iot": 2, "internet of things": 2, "robotics": 3, "drone": 2,
    "augmented reality": 3, "virtual reality": 3, "ar": 2, "vr": 2,
    "saas": 1, "paas": 1, "iaas": 1, "microservice": 2,
    "edge computing": 2, "5g": 2, "cybersecurity": 2, "zero-trust": 2,
    "nlp": 2, "computer vision": 3, "generative": 2, "llm": 3,
    "transformer": 2, "embedding": 2, "vector": 1, "gpu": 1,
    "sustainable": 2, "green": 1, "carbon": 1, "renewable": 2,
    "biotech": 2, "genomics": 3, "crispr": 3, "synthetic biology": 3,
    "fintech": 1, "defi": 2, "crypto": 1, "nft": 1,
    "personalized": 1, "intelligent": 2, "smart": 1, "adaptive": 2,
    "revolutionary": 1, "innovative": 1, "breakthrough": 2, "novel": 1,
    "patent": 2, "proprietary": 1, "unique": 1, "first-mover": 2,
}


class NLPService:
    """NLP analysis service using VADER sentiment and custom keyword extraction."""

    def __init__(self):
        """Initialize NLP service with VADER sentiment analyzer."""
        if VADER_AVAILABLE:
            self.sentiment_analyzer = SentimentIntensityAnalyzer()
            logger.info("NLP Service initialized with VADER sentiment analyzer")
        else:
            self.sentiment_analyzer = None
            logger.info("NLP Service initialized with basic sentiment (VADER not available)")

    def analyze_pitch(self, text: str) -> Dict:
        """
        Analyze a startup pitch text.

        Args:
            text: The pitch text to analyze

        Returns:
            Dict with sentiment, keywords, innovation_score, etc.
        """
        if not text or len(text.strip()) < 10:
            return {
                "sentiment": "Neutral",
                "sentiment_score": 0.0,
                "keywords": [],
                "innovation_score": 0,
                "explanation": "Text is too short for meaningful analysis.",
                "word_count": 0,
                "readability": "Simple",
            }

        text = text.strip()

        # 1. Sentiment analysis
        sentiment_label, sentiment_score = self._analyze_sentiment(text)

        # 2. Keyword extraction
        keywords = self._extract_keywords(text, top_n=8)

        # 3. Innovation score
        innovation_score = self._compute_innovation_score(text, sentiment_score)

        # 4. Word count
        words = text.split()
        word_count = len(words)

        # 5. Readability
        readability = self._compute_readability(text)

        # 6. Explanation
        explanation = self._generate_explanation(
            sentiment_label, sentiment_score, innovation_score, keywords, readability
        )

        return {
            "sentiment": sentiment_label,
            "sentiment_score": round(sentiment_score, 3),
            "keywords": keywords,
            "innovation_score": innovation_score,
            "explanation": explanation,
            "word_count": word_count,
            "readability": readability,
        }

    def _analyze_sentiment(self, text: str) -> tuple:
        """Analyze sentiment using VADER or basic approach."""
        if self.sentiment_analyzer:
            scores = self.sentiment_analyzer.polarity_scores(text)
            compound = scores["compound"]
            if compound >= 0.05:
                label = "Positive"
            elif compound <= -0.05:
                label = "Negative"
            else:
                label = "Neutral"
            # Convert compound (-1 to 1) to confidence (0 to 1)
            confidence = abs(compound)
            return label, confidence
        else:
            # Basic sentiment: count positive vs negative words
            positive_words = {
                "good", "great", "excellent", "amazing", "innovative", "revolutionary",
                "disruptive", "scalable", "growing", "successful", "profitable", "efficient",
                "leading", "breakthrough", "opportunity", "growth", "potential", "strong",
                "best", "top", "unique", "powerful", "advanced", "superior",
            }
            negative_words = {
                "bad", "poor", "failing", "struggling", "loss", "decline", "risk",
                "weak", "slow", "expensive", "difficult", "challenge", "problem",
                "limited", "uncertain", "volatile", "threat", "competition",
            }
            words = set(text.lower().split())
            pos_count = len(words & positive_words)
            neg_count = len(words & negative_words)
            total = pos_count + neg_count
            if total == 0:
                return "Neutral", 0.5
            score = pos_count / total
            if score > 0.6:
                return "Positive", score
            elif score < 0.4:
                return "Negative", 1 - score
            else:
                return "Neutral", 0.5

    def _extract_keywords(self, text: str, top_n: int = 8) -> List[str]:
        """
        Extract top keywords using TF-IDF-style scoring.
        Removes stopwords and scores by frequency * inverse document density.
        """
        # Tokenize and clean
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())

        # Remove stopwords
        filtered = [w for w in words if w not in STOPWORDS]

        if not filtered:
            return []

        # Count frequencies (TF)
        word_counts = Counter(filtered)
        total_words = len(filtered)

        # IDF-style scoring: penalize very common words, boost rare ones
        # Using a simple formula: score = tf * log(total_unique / df)
        unique_count = len(set(filtered))

        scored_words = {}
        for word, count in word_counts.items():
            tf = count / total_words
            # Boost innovation and tech vocabulary
            boost = 1.0
            for vocab_term, weight in INNOVATION_VOCAB.items():
                if word in vocab_term.lower().split() or vocab_term.lower() in word:
                    boost = 1.0 + (weight * 0.3)
                    break

            # IDF proxy: rarer words in the document get higher scores
            idf = math.log(1 + unique_count / (1 + count))
            score = tf * idf * boost

            # Minimum word length bonus
            if len(word) > 6:
                score *= 1.1

            scored_words[word] = score

        # Sort by score and return top N
        sorted_words = sorted(scored_words.items(), key=lambda x: x[1], reverse=True)
        return [word for word, score in sorted_words[:top_n]]

    def _compute_innovation_score(self, text: str, sentiment_score: float) -> int:
        """
        Compute innovation score (0-100) based on:
        - 40% vocab density (presence of tech/innovation terms)
        - 20% sentence complexity
        - 20% unique word ratio
        - 20% sentiment confidence
        """
        text_lower = text.lower()
        words = text_lower.split()
        total_words = len(words) if words else 1

        # 1. Vocab density (40%)
        vocab_hits = 0
        vocab_max = 0
        for term, weight in INNOVATION_VOCAB.items():
            vocab_max += weight
            if term in text_lower:
                vocab_hits += weight

        # Normalize: cap at reasonable maximum
        vocab_density = min(1.0, vocab_hits / 15.0)  # 15 weighted hits = max
        vocab_component = vocab_density * 40

        # 2. Sentence complexity (20%)
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        num_sentences = len(sentences) if sentences else 1
        avg_words_per_sentence = total_words / num_sentences

        # Optimal complexity: 15-25 words per sentence
        if 15 <= avg_words_per_sentence <= 25:
            complexity_score = 1.0
        elif 10 <= avg_words_per_sentence < 15 or 25 < avg_words_per_sentence <= 35:
            complexity_score = 0.7
        else:
            complexity_score = 0.4
        complexity_component = complexity_score * 20

        # 3. Unique word ratio (20%)
        unique_words = set(w for w in words if w not in STOPWORDS and len(w) > 2)
        unique_ratio = len(unique_words) / total_words if total_words > 0 else 0
        unique_component = min(1.0, unique_ratio / 0.6) * 20  # 60% unique = max

        # 4. Sentiment (20%)
        sentiment_component = sentiment_score * 20

        # Total
        total = vocab_component + complexity_component + unique_component + sentiment_component
        return max(0, min(100, int(round(total))))

    def _compute_readability(self, text: str) -> str:
        """Compute readability level based on average words per sentence and word length."""
        words = text.split()
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]

        if not sentences or not words:
            return "Simple"

        avg_words = len(words) / len(sentences)
        avg_word_length = sum(len(w) for w in words) / len(words)

        if avg_words > 20 and avg_word_length > 5.5:
            return "Complex"
        elif avg_words > 12 or avg_word_length > 4.5:
            return "Moderate"
        else:
            return "Simple"

    def _generate_explanation(
        self, sentiment: str, score: float, innovation: int,
        keywords: List[str], readability: str
    ) -> str:
        """Generate a 2-sentence explanation of the analysis results."""
        # Sentence 1: Overall assessment
        if innovation >= 70:
            s1 = (
                f"This pitch demonstrates strong innovation potential with an innovation score of {innovation}/100, "
                f"featuring {sentiment.lower()} sentiment (confidence: {score:.0%})."
            )
        elif innovation >= 40:
            s1 = (
                f"This pitch shows moderate innovation characteristics (score: {innovation}/100) with "
                f"{sentiment.lower()} sentiment (confidence: {score:.0%})."
            )
        else:
            s1 = (
                f"This pitch has limited innovation indicators (score: {innovation}/100) with "
                f"{sentiment.lower()} sentiment (confidence: {score:.0%})."
            )

        # Sentence 2: Key takeaways
        if keywords:
            top_kw = ", ".join(keywords[:3])
            s2 = (
                f"Key themes include {top_kw}. The text has {readability.lower()} readability, "
                f"which {'is well-suited for investor communications' if readability in ('Moderate', 'Complex') else 'could benefit from more technical depth'}."
            )
        else:
            s2 = "Consider adding more specific technology and market terminology to strengthen the pitch."

        return f"{s1} {s2}"
