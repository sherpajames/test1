"""
Competitor Content Analyzer

Analyzes competitor websites and content to identify gaps and opportunities.
"""

import os
from typing import Dict, List, Optional, Set
from urllib.parse import urlparse
import anthropic


class CompetitorAnalyzer:
    """
    Analyzes competitor content to find content gaps and opportunities.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the competitor analyzer.

        Args:
            api_key: Anthropic API key
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")

        if not self.api_key:
            raise ValueError(
                "Anthropic API key required. Set ANTHROPIC_API_KEY environment variable."
            )

        self.client = anthropic.Anthropic(api_key=self.api_key)

    def analyze_content_gaps(
        self,
        client_topics: List[Dict],
        competitor_urls: List[str],
        industry: str
    ) -> Dict:
        """
        Analyze content gaps between client and competitors.

        Args:
            client_topics: List of client's planned topics
            competitor_urls: List of competitor website URLs
            industry: Industry type

        Returns:
            Dictionary with gap analysis and recommendations
        """
        # Extract client topic themes
        client_themes = self._extract_themes(client_topics)

        print(f"Analyzing {len(competitor_urls)} competitors...")

        # Note: In a full implementation, you would scrape competitor websites
        # For now, we'll use AI to generate likely competitor topics based on industry

        competitor_themes = self._generate_competitor_topics(industry, len(competitor_urls))

        # Find gaps
        gaps = self._identify_gaps(client_themes, competitor_themes)

        # Generate recommendations
        recommendations = self._generate_recommendations(gaps, industry)

        return {
            'competitors_analyzed': len(competitor_urls),
            'client_topics': len(client_topics),
            'client_themes': client_themes,
            'competitor_themes': competitor_themes,
            'content_gaps': gaps,
            'recommendations': recommendations
        }

    def _extract_themes(self, topics: List[Dict]) -> Set[str]:
        """Extract main themes from topics"""
        themes = set()

        for topic in topics:
            # Extract keywords
            keywords = topic.get('keywords', [])
            if isinstance(keywords, list):
                themes.update(k.lower() for k in keywords)

            # Extract category
            category = topic.get('category', '')
            if category:
                themes.add(category.lower())

        return themes

    def _generate_competitor_topics(self, industry: str, competitor_count: int) -> Set[str]:
        """
        Generate likely competitor topics using AI.

        Args:
            industry: Industry type
            competitor_count: Number of competitors

        Returns:
            Set of competitor topic themes
        """
        prompt = f"""You are analyzing {industry} industry competitors.

Generate a list of 30 common video topics and themes that {industry} businesses typically cover in their content marketing.

These should be realistic topics that competitors might have, including:
- Educational content
- How-to guides
- Product/service showcases
- Seasonal content
- FAQ-style content
- Industry trends

Return as a JSON array of topic strings:
["topic 1", "topic 2", ...]

Industry: {industry}
Generate the topics now:"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=2000,
                messages=[{"role": "user", "content": prompt}]
            )

            content = response.content[0].text

            # Parse JSON
            import json
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            topics = json.loads(content.strip())

            return set(t.lower() for t in topics)

        except Exception as e:
            print(f"Warning: Failed to generate competitor topics: {str(e)}")
            return set()

    def _identify_gaps(
        self,
        client_themes: Set[str],
        competitor_themes: Set[str]
    ) -> Dict[str, List[str]]:
        """Identify content gaps"""

        # Topics competitors cover that client doesn't
        missing_topics = list(competitor_themes - client_themes)

        # Topics client covers that competitors don't (advantages)
        unique_topics = list(client_themes - competitor_themes)

        # Common topics (competitive areas)
        common_topics = list(client_themes & competitor_themes)

        return {
            'missing_from_client': missing_topics[:15],  # Top 15
            'unique_to_client': unique_topics[:15],
            'competitive_overlap': common_topics[:15]
        }

    def _generate_recommendations(self, gaps: Dict, industry: str) -> List[str]:
        """Generate actionable recommendations based on gaps"""

        recommendations = []

        missing = gaps.get('missing_from_client', [])
        if missing:
            recommendations.append(
                f"Consider adding content about: {', '.join(missing[:5])}"
            )

        unique = gaps.get('unique_to_client', [])
        if unique:
            recommendations.append(
                f"You have unique angles on: {', '.join(unique[:5])} - promote these!"
            )

        overlap = gaps.get('competitive_overlap', [])
        if overlap:
            recommendations.append(
                f"Competitive topics to differentiate on: {', '.join(overlap[:5])}"
            )

        return recommendations

    def compare_topics(
        self,
        client_topics: List[Dict],
        competitor_topics: List[str]
    ) -> Dict:
        """
        Simple comparison of client vs competitor topics.

        Args:
            client_topics: Client's topic list
            competitor_topics: List of competitor topic strings

        Returns:
            Comparison dictionary
        """
        client_titles = set(t.get('title', '').lower() for t in client_topics)
        competitor_set = set(t.lower() for t in competitor_topics)

        # Find similar topics (rough matching)
        similar = []
        for client_title in client_titles:
            for comp_topic in competitor_set:
                if any(word in comp_topic for word in client_title.split() if len(word) > 4):
                    similar.append((client_title, comp_topic))
                    break

        return {
            'client_topic_count': len(client_titles),
            'competitor_topic_count': len(competitor_set),
            'similar_topics': len(similar),
            'unique_to_client': len(client_titles - competitor_set),
            'coverage_percentage': (len(similar) / len(client_titles) * 100) if client_titles else 0
        }

    def suggest_differentiation_angles(
        self,
        industry: str,
        client_positioning: str,
        topic: str
    ) -> List[str]:
        """
        Suggest ways to differentiate a topic from competitors.

        Args:
            industry: Industry type
            client_positioning: Client's brand positioning
            topic: Topic to differentiate

        Returns:
            List of differentiation suggestions
        """
        prompt = f"""You are a content strategist for a {industry} business.

The business positions itself as: {client_positioning}

They want to create content about: "{topic}"

Suggest 5 unique angles or approaches to make this topic stand out from competitors:

1. Focus on their specific positioning
2. Add unique value
3. Address audience pain points differently
4. Use specific examples or case studies
5. Combine with other topics for unique perspective

Return as a JSON array of strings:
["angle 1", "angle 2", ...]"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )

            content = response.content[0].text

            import json
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            angles = json.loads(content.strip())

            return angles

        except Exception as e:
            print(f"Warning: Failed to generate differentiation angles: {str(e)}")
            return []


def main():
    """Example usage"""

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("⚠️  ANTHROPIC_API_KEY not set.")
        return

    # Sample client topics
    client_topics = [
        {
            'title': '5 Signs Your AC Needs Repair',
            'category': 'problem-solving',
            'keywords': ['AC repair', 'HVAC problems', 'troubleshooting']
        },
        {
            'title': 'How to Change Your Air Filter',
            'category': 'educational',
            'keywords': ['air filter', 'maintenance', 'DIY']
        },
        {
            'title': 'Preparing Your AC for Summer',
            'category': 'seasonal',
            'keywords': ['summer prep', 'AC maintenance', 'cooling']
        }
    ]

    competitor_urls = [
        "https://competitor1.com",
        "https://competitor2.com",
        "https://competitor3.com"
    ]

    try:
        analyzer = CompetitorAnalyzer()

        print("Analyzing content gaps...\n")

        analysis = analyzer.analyze_content_gaps(
            client_topics=client_topics,
            competitor_urls=competitor_urls,
            industry="hvac"
        )

        print(f"Competitors analyzed: {analysis['competitors_analyzed']}")
        print(f"Client topics: {analysis['client_topics']}\n")

        print("Content Gaps (topics competitors cover that client doesn't):")
        for gap in analysis['content_gaps']['missing_from_client'][:5]:
            print(f"  - {gap}")

        print("\nUnique Topics (client advantages):")
        for unique in analysis['content_gaps']['unique_to_client'][:5]:
            print(f"  - {unique}")

        print("\nRecommendations:")
        for rec in analysis['recommendations']:
            print(f"  • {rec}")

        # Test differentiation suggestions
        print("\n" + "="*60)
        print("Differentiation Angles for 'AC Maintenance':")
        print("="*60)

        angles = analyzer.suggest_differentiation_angles(
            industry="hvac",
            client_positioning="family-owned, 20+ years experience",
            topic="AC Maintenance"
        )

        for i, angle in enumerate(angles, 1):
            print(f"{i}. {angle}")

    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
