import re
import json

try:
    import nltk
    from nltk.sentiment.vader import SentimentIntensityAnalyzer
    try:
        nltk.data.find('sentiment/vader_lexicon.zip')
    except LookupError:
        print("Downloading NLTK VADER Lexicon...")
        nltk.download('vader_lexicon', quiet=True)
    NLTK_VADER_AVAILABLE = True
except Exception as e:
    print(f"NLTK VADER not available, falling back to rule-based lexicon: {e}")
    NLTK_VADER_AVAILABLE = False


class SentimentAnalyzer:
    """Sentiment Analysis & Pros/Cons Extraction Engine"""

    # Feature keyword patterns
    FEATURE_PATTERNS = {
        'display': ['screen', 'display', 'oled', 'amoled', 'resolution', 'clarity', 'brightness', 'hz'],
        'battery': ['battery', 'charge', 'charging', 'backup', 'endurance', 'power', 'life'],
        'camera': ['camera', 'photo', 'picture', 'video', 'lens', 'sensor', 'zoom'],
        'performance': ['speed', 'fast', 'performance', 'processor', 'ram', 'smooth', 'lag', 'gaming'],
        'design': ['design', 'look', 'sleek', 'build', 'premium', 'style', 'finish', 'color'],
        'price': ['price', 'cost', 'expensive', 'cheap', 'value', 'affordable', 'budget', 'worth'],
        'sound': ['sound', 'audio', 'speaker', 'volume', 'bass', 'music', 'headphone'],
        'weight': ['weight', 'heavy', 'light', 'compact', 'portable', 'ergonomic'],
    }

    POSITIVE_WORDS = {
        'great', 'good', 'excellent', 'amazing', 'best', 'fast', 'smooth', 'awesome',
        'love', 'perfect', 'solid', 'superb', 'outstanding', 'crisp', 'bright',
        'durable', 'value', 'affordable', 'high', 'top', 'flawless', 'satisfied'
    }

    NEGATIVE_WORDS = {
        'bad', 'poor', 'slow', 'worst', 'cheap', 'heating', 'lag', 'issue', 'problem',
        'expensive', 'overpriced', 'heavy', 'disappointing', 'terrible', 'weak',
        'broken', 'defect', 'drain', 'low', 'flaw', 'waste', 'noisy'
    }

    def __init__(self):
        self.vader = None
        if NLTK_VADER_AVAILABLE:
            try:
                self.vader = SentimentIntensityAnalyzer()
            except Exception as e:
                print(f"Could not init SentimentIntensityAnalyzer: {e}")

    def analyze_product(self, product_name, description="", reviews="", latest_reviews="", rating=0, review_count=0):
        """
        Analyze all available text for a product and return sentiment metrics & pros/cons.
        """
        # Combine text for holistic sentiment check
        full_text = f"{product_name}. {description}. {reviews}. {latest_reviews}".strip()

        # Compute VADER or fallback score
        if self.vader:
            scores = self.vader.polarity_scores(full_text)
            compound = scores['compound']
            pos_ratio = scores['pos']
            neu_ratio = scores['neu']
            neg_ratio = scores['neg']
        else:
            compound, pos_ratio, neu_ratio, neg_ratio = self._fallback_sentiment(full_text)

        # Incorporate star rating into compound score if available
        if rating > 0:
            rating_normalized = (rating - 3.0) / 2.0  # Maps 5.0 -> +1.0, 3.0 -> 0, 1.0 -> -1.0
            compound = (compound * 0.6) + (rating_normalized * 0.4)

        # Calculate percentage breakdown
        pos_pct, neu_pct, neg_pct = self._calculate_percentages(compound, pos_ratio, neu_ratio, neg_ratio, rating)

        # Label classification
        if compound >= 0.15:
            sentiment_label = "Positive"
        elif compound <= -0.15:
            sentiment_label = "Negative"
        else:
            sentiment_label = "Neutral"

        # Extract Pros and Cons
        pros, cons = self.extract_pros_cons(product_name, full_text, rating, pos_pct, neg_pct)

        return {
            'sentiment_score': round(float(compound), 2),
            'sentiment_label': sentiment_label,
            'positive_pct': pos_pct,
            'neutral_pct': neu_pct,
            'negative_pct': neg_pct,
            'pros': json.dumps(pros),
            'cons': json.dumps(cons)
        }

    def _calculate_percentages(self, compound, pos_r, neu_r, neg_r, rating):
        """Converts raw polarity or rating to intuitive percentages summing to 100"""
        if rating >= 4.5:
            base_pos, base_neu, base_neg = 85, 12, 3
        elif rating >= 4.0:
            base_pos, base_neu, base_neg = 75, 18, 7
        elif rating >= 3.0:
            base_pos, base_neu, base_neg = 50, 35, 15
        elif rating > 0:
            base_pos, base_neu, base_neg = 20, 30, 50
        else:
            # Derive from compound
            comp_norm = (compound + 1) / 2.0  # 0 to 1
            base_pos = int(comp_norm * 80)
            base_neg = int((1 - comp_norm) * 50)
            base_neu = 100 - base_pos - base_neg

        # Adjust based on compound score
        shift = int(compound * 15)
        pos = max(5, min(95, base_pos + shift))
        neg = max(2, min(90, base_neg - shift))
        neu = max(3, 100 - pos - neg)

        total = pos + neu + neg
        return round((pos / total) * 100), round((neu / total) * 100), round((neg / total) * 100)

    def _fallback_sentiment(self, text):
        """Simple lexicon-based fallback if VADER is unavailable"""
        words = re.findall(r'\b\w+\b', text.lower())
        if not words:
            return 0.0, 0.0, 1.0, 0.0

        pos_count = sum(1 for w in words if w in self.POSITIVE_WORDS)
        neg_count = sum(1 for w in words if w in self.NEGATIVE_WORDS)
        total = len(words)

        score = (pos_count - neg_count) / max(1, pos_count + neg_count)
        pos_r = pos_count / total
        neg_r = neg_count / total
        neu_r = 1.0 - pos_r - neg_r
        return score, pos_r, neu_r, neg_r

    def extract_pros_cons(self, product_name, text, rating, pos_pct, neg_pct):
        """Extract domain-specific Pros and Cons tags"""
        text_lower = text.lower()
        pros = []
        cons = []

        # 1. Rating based pros/cons
        if rating >= 4.5:
            pros.append(f"Highly Rated ({rating:.1f}/5)")
        elif rating >= 4.0:
            pros.append(f"Good User Feedback ({rating:.1f}/5)")
        elif rating > 0 and rating < 3.5:
            cons.append(f"Below Average Rating ({rating:.1f}/5)")

        # 2. Aspect-based pros & cons
        for aspect, keywords in self.FEATURE_PATTERNS.items():
            found = any(kw in text_lower for kw in keywords)
            if not found:
                continue

            # Check context window around keyword
            pos_match = any(pos in text_lower for pos in self.POSITIVE_WORDS)
            neg_match = any(neg in text_lower for neg in self.NEGATIVE_WORDS)

            if aspect == 'display' and ('oled' in text_lower or 'amoled' in text_lower or pos_match):
                pros.append("High Quality Display")
            elif aspect == 'battery' and (pos_match or 'long' in text_lower or 'backup' in text_lower):
                pros.append("Long Battery Endurance")
            elif aspect == 'battery' and ('drain' in text_lower or 'poor' in text_lower or 'slow' in text_lower):
                cons.append("Battery Drain / Slow Charge")
            elif aspect == 'camera' and pos_match:
                pros.append("Clear Camera Performance")
            elif aspect == 'performance' and ('fast' in text_lower or 'smooth' in text_lower or pos_match):
                pros.append("Smooth & Fast Performance")
            elif aspect == 'performance' and ('lag' in text_lower or 'slow' in text_lower or 'heating' in text_lower):
                cons.append("Heating / Speed Throttle")
            elif aspect == 'price' and ('cheap' in text_lower or 'affordable' in text_lower or 'value' in text_lower):
                pros.append("Great Value for Money")
            elif aspect == 'price' and ('expensive' in text_lower or 'overpriced' in text_lower or 'costly' in text_lower):
                cons.append("Higher Price Point")
            elif aspect == 'design' and pos_match:
                pros.append("Premium Design & Build")

        # Deduplicate while preserving order
        pros = list(dict.fromkeys(pros))
        cons = list(dict.fromkeys(cons))

        # Defaults if sparse
        if not pros and pos_pct >= 50:
            pros.append("Verified Customer Satisfaction")
            pros.append("Reliable Product Quality")

        if not cons and neg_pct >= 25:
            cons.append("Mixed Customer Reviews")

        if not cons and rating > 0 and rating < 4.0:
            cons.append("Consider Checking Detailed Feedback")

        if not pros:
            pros.append("Standard Build & Specifications")

        return pros[:4], cons[:4]
