"""
Topic Categorizer

Organizes and categorizes video topics by type, funnel stage,
priority, and other dimensions.
"""

from typing import Dict, List, Optional
from collections import defaultdict
from dataclasses import dataclass
import json


@dataclass
class CategoryDistribution:
    """Target distribution for topic categories"""
    educational: float = 0.40
    problem_solving: float = 0.30
    seasonal: float = 0.20
    promotional: float = 0.10


class TopicCategorizer:
    """
    Organizes topics into categories and validates distribution.
    """

    def __init__(self):
        """Initialize the categorizer"""
        self.target_distribution = CategoryDistribution()

    def categorize_by_type(self, topics: List) -> Dict[str, List]:
        """
        Categorize topics by their type.

        Args:
            topics: List of TopicIdea objects

        Returns:
            Dictionary mapping category names to lists of topics
        """
        categories = defaultdict(list)

        for topic in topics:
            category = self._normalize_category(topic.category)
            categories[category].append(topic)

        return dict(categories)

    def categorize_by_funnel_stage(self, topics: List) -> Dict[str, List]:
        """
        Categorize topics by customer funnel stage.

        Args:
            topics: List of TopicIdea objects

        Returns:
            Dictionary mapping funnel stages to lists of topics
        """
        stages = defaultdict(list)

        for topic in topics:
            stage = getattr(topic, 'funnel_stage', 'awareness') or 'awareness'
            stages[stage].append(topic)

        return dict(stages)

    def categorize_by_priority(self, topics: List) -> Dict[str, List]:
        """
        Categorize topics by priority level.

        Args:
            topics: List of TopicIdea objects

        Returns:
            Dictionary mapping priority levels to lists of topics
        """
        priorities = defaultdict(list)

        for topic in topics:
            priority = topic.priority.lower()
            priorities[priority].append(topic)

        return dict(priorities)

    def _normalize_category(self, category: str) -> str:
        """Normalize category names to standard values"""
        category = category.lower().strip()

        # Handle variations
        if category in ['educational', 'education', 'learn']:
            return 'educational'
        elif category in ['how-to', 'howto', 'how_to', 'tutorial']:
            return 'how-to'
        elif category in ['problem-solving', 'problem_solving', 'troubleshooting', 'fix']:
            return 'problem-solving'
        elif category in ['seasonal', 'timely', 'holiday']:
            return 'seasonal'
        elif category in ['promotional', 'promo', 'marketing', 'sales']:
            return 'promotional'
        else:
            return category

    def validate_distribution(self, topics: List) -> Dict:
        """
        Validate that topic distribution matches target percentages.

        Args:
            topics: List of TopicIdea objects

        Returns:
            Dictionary with distribution analysis
        """
        if not topics:
            return {
                'valid': False,
                'total_topics': 0,
                'message': 'No topics provided'
            }

        categorized = self.categorize_by_type(topics)
        total = len(topics)

        actual_distribution = {}
        for category, items in categorized.items():
            actual_distribution[category] = len(items) / total

        # Calculate target vs actual
        target_dict = {
            'educational': self.target_distribution.educational,
            'problem-solving': self.target_distribution.problem_solving,
            'seasonal': self.target_distribution.seasonal,
            'promotional': self.target_distribution.promotional
        }

        deviations = {}
        within_tolerance = True
        tolerance = 0.10  # 10% tolerance

        for category, target in target_dict.items():
            actual = actual_distribution.get(category, 0)
            deviation = abs(actual - target)
            deviations[category] = {
                'target': target,
                'actual': actual,
                'deviation': deviation,
                'within_tolerance': deviation <= tolerance
            }

            if deviation > tolerance:
                within_tolerance = False

        return {
            'valid': within_tolerance,
            'total_topics': total,
            'distribution': deviations,
            'categorized_topics': {k: len(v) for k, v in categorized.items()}
        }

    def get_category_summary(self, topics: List) -> Dict:
        """
        Get a comprehensive summary of topic categorization.

        Args:
            topics: List of TopicIdea objects

        Returns:
            Dictionary with categorization summary
        """
        by_type = self.categorize_by_type(topics)
        by_funnel = self.categorize_by_funnel_stage(topics)
        by_priority = self.categorize_by_priority(topics)

        return {
            'total_topics': len(topics),
            'by_type': {k: len(v) for k, v in by_type.items()},
            'by_funnel_stage': {k: len(v) for k, v in by_funnel.items()},
            'by_priority': {k: len(v) for k, v in by_priority.items()},
            'validation': self.validate_distribution(topics)
        }

    def balance_categories(
        self,
        topics: List,
        target_total: int = 100
    ) -> List:
        """
        Balance topic distribution to match target percentages.

        Args:
            topics: List of TopicIdea objects
            target_total: Target total number of topics

        Returns:
            Balanced list of topics
        """
        categorized = self.categorize_by_type(topics)

        target_counts = {
            'educational': int(target_total * self.target_distribution.educational),
            'problem-solving': int(target_total * self.target_distribution.problem_solving),
            'seasonal': int(target_total * self.target_distribution.seasonal),
            'promotional': int(target_total * self.target_distribution.promotional)
        }

        # Adjust for rounding
        diff = target_total - sum(target_counts.values())
        if diff > 0:
            target_counts['educational'] += diff

        balanced = []

        for category, target_count in target_counts.items():
            category_topics = categorized.get(category, [])

            if len(category_topics) >= target_count:
                # Have enough, take the highest priority ones
                sorted_topics = sorted(
                    category_topics,
                    key=lambda t: {'high': 0, 'medium': 1, 'low': 2}.get(t.priority, 3)
                )
                balanced.extend(sorted_topics[:target_count])
            else:
                # Don't have enough, take all available
                balanced.extend(category_topics)

        return balanced

    def sort_by_priority(
        self,
        topics: List,
        secondary_sort: str = 'category'
    ) -> List:
        """
        Sort topics by priority with optional secondary sort.

        Args:
            topics: List of TopicIdea objects
            secondary_sort: Secondary sort key ('category', 'funnel_stage', or None)

        Returns:
            Sorted list of topics
        """
        priority_order = {'high': 0, 'medium': 1, 'low': 2}

        if secondary_sort == 'category':
            return sorted(
                topics,
                key=lambda t: (
                    priority_order.get(t.priority.lower(), 3),
                    t.category
                )
            )
        elif secondary_sort == 'funnel_stage':
            funnel_order = {'awareness': 0, 'consideration': 1, 'decision': 2, 'retention': 3}
            return sorted(
                topics,
                key=lambda t: (
                    priority_order.get(t.priority.lower(), 3),
                    funnel_order.get(getattr(t, 'funnel_stage', 'awareness'), 4)
                )
            )
        else:
            return sorted(
                topics,
                key=lambda t: priority_order.get(t.priority.lower(), 3)
            )

    def filter_topics(
        self,
        topics: List,
        category: Optional[str] = None,
        priority: Optional[str] = None,
        funnel_stage: Optional[str] = None,
        keywords: Optional[List[str]] = None
    ) -> List:
        """
        Filter topics by various criteria.

        Args:
            topics: List of TopicIdea objects
            category: Filter by category
            priority: Filter by priority
            funnel_stage: Filter by funnel stage
            keywords: Filter by keywords (must contain at least one)

        Returns:
            Filtered list of topics
        """
        filtered = topics

        if category:
            category = self._normalize_category(category)
            filtered = [t for t in filtered if self._normalize_category(t.category) == category]

        if priority:
            priority = priority.lower()
            filtered = [t for t in filtered if t.priority.lower() == priority]

        if funnel_stage:
            funnel_stage = funnel_stage.lower()
            filtered = [
                t for t in filtered
                if getattr(t, 'funnel_stage', '').lower() == funnel_stage
            ]

        if keywords:
            keywords = [k.lower() for k in keywords]
            filtered = [
                t for t in filtered
                if any(k.lower() in [tk.lower() for tk in t.keywords] for k in keywords)
            ]

        return filtered

    def get_diversity_score(self, topics: List) -> Dict:
        """
        Calculate a diversity score for the topic list.

        Args:
            topics: List of TopicIdea objects

        Returns:
            Dictionary with diversity metrics
        """
        if not topics:
            return {'score': 0, 'details': 'No topics provided'}

        # Count unique values in different dimensions
        categories = len(set(self._normalize_category(t.category) for t in topics))
        priorities = len(set(t.priority.lower() for t in topics))
        funnel_stages = len(set(getattr(t, 'funnel_stage', 'awareness').lower() for t in topics))

        # Count unique keywords
        all_keywords = set()
        for topic in topics:
            all_keywords.update(k.lower() for k in topic.keywords)

        # Calculate diversity score (0-100)
        # Based on: category diversity, priority diversity, keyword diversity
        category_score = min(categories / 4 * 100, 100)  # Max 4 main categories
        priority_score = min(priorities / 3 * 100, 100)  # Max 3 priority levels
        funnel_score = min(funnel_stages / 4 * 100, 100)  # Max 4 funnel stages
        keyword_score = min(len(all_keywords) / len(topics) * 50, 100)  # Keywords per topic

        overall_score = (
            category_score * 0.3 +
            priority_score * 0.2 +
            funnel_score * 0.2 +
            keyword_score * 0.3
        )

        return {
            'score': round(overall_score, 2),
            'details': {
                'unique_categories': categories,
                'unique_priorities': priorities,
                'unique_funnel_stages': funnel_stages,
                'unique_keywords': len(all_keywords),
                'avg_keywords_per_topic': round(len(all_keywords) / len(topics), 2)
            }
        }


def main():
    """Example usage"""
    from topic_generator import TopicIdea

    # Create sample topics
    sample_topics = [
        TopicIdea(
            title="5 Signs Your AC Needs Repair",
            category="problem-solving",
            hook="Is your AC making strange noises?",
            keywords=["AC repair", "HVAC problems", "troubleshooting"],
            priority="high",
            target_audience="homeowners",
            funnel_stage="awareness"
        ),
        TopicIdea(
            title="How HVAC Systems Work",
            category="educational",
            hook="Ever wondered how your AC keeps you cool?",
            keywords=["HVAC basics", "air conditioning", "education"],
            priority="medium",
            target_audience="homeowners",
            funnel_stage="awareness"
        ),
        TopicIdea(
            title="Preparing Your AC for Summer",
            category="seasonal",
            hook="Summer is coming - is your AC ready?",
            keywords=["summer prep", "AC maintenance", "seasonal"],
            priority="high",
            target_audience="homeowners",
            funnel_stage="consideration"
        ),
        TopicIdea(
            title="Why Choose ABC Heating",
            category="promotional",
            hook="Not all HVAC companies are created equal.",
            keywords=["HVAC company", "professional service", "choose us"],
            priority="low",
            target_audience="potential customers",
            funnel_stage="decision"
        ),
    ]

    categorizer = TopicCategorizer()

    print("Topic Categorization Demo\n")
    print("=" * 50)

    # Get summary
    summary = categorizer.get_category_summary(sample_topics)
    print("\nCategory Summary:")
    print(json.dumps(summary, indent=2))

    # Get diversity score
    diversity = categorizer.get_diversity_score(sample_topics)
    print(f"\nDiversity Score: {diversity['score']}/100")
    print(f"Details: {json.dumps(diversity['details'], indent=2)}")

    # Filter examples
    print("\n" + "=" * 50)
    print("High Priority Topics:")
    high_priority = categorizer.filter_topics(sample_topics, priority="high")
    for topic in high_priority:
        print(f"- {topic.title}")


if __name__ == "__main__":
    main()
