"""
Content Calendar Generator

Main orchestrator that generates a comprehensive 90-day content calendar
with scheduled video topics.
"""

import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
import random

from seasonal_planner import SeasonalPlanner
from topic_generator import TopicGenerator, TopicIdea
from categorizer import TopicCategorizer
from exporter import CalendarExporter


@dataclass
class ScheduledTopic:
    """Topic with scheduled date"""
    scheduled_date: str
    title: str
    category: str
    priority: str
    hook: str
    keywords: List[str]
    target_audience: str
    description: str
    funnel_stage: str
    status: str = "Pending"
    estimated_length: int = 60
    seasonal_event: Optional[str] = None


class ContentCalendarGenerator:
    """
    Generates comprehensive content calendars with smart scheduling.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the calendar generator.

        Args:
            api_key: Anthropic API key for topic generation
        """
        self.topic_generator = TopicGenerator(api_key)
        self.seasonal_planner = SeasonalPlanner()
        self.categorizer = TopicCategorizer()
        self.exporter = CalendarExporter()

    def generate_calendar(
        self,
        client_config: Dict,
        start_date: Optional[datetime] = None,
        duration_days: int = 90,
        topics_count: int = 100,
        videos_per_week: int = 3
    ) -> Dict:
        """
        Generate a complete content calendar.

        Args:
            client_config: Dictionary with business_name, industry, services, etc.
            start_date: Starting date (defaults to today)
            duration_days: Number of days to plan for
            topics_count: Number of topics to generate
            videos_per_week: How many videos to publish per week

        Returns:
            Dictionary with calendar data and scheduled topics
        """
        if start_date is None:
            start_date = datetime.now()

        industry = client_config.get('industry', 'hvac')
        services = client_config.get('services', [])
        brand_info = {
            'business_name': client_config.get('business_name', ''),
            'positioning': client_config.get('brand_positioning', 'professional and reliable'),
            'target_audience': client_config.get('target_audience', 'homeowners'),
            'location': client_config.get('location', 'United States')
        }

        print(f"Generating calendar for {brand_info['business_name']}...")

        # Step 1: Get seasonal recommendations
        print("  Analyzing seasonal opportunities...")
        seasonal_events = self.seasonal_planner.get_seasonal_recommendations(
            industry=industry,
            start_date=start_date,
            duration_days=duration_days,
            max_topics=20
        )

        # Step 2: Generate topics using AI
        print(f"  Generating {topics_count} topic ideas...")
        topics = self.topic_generator.generate_topics(
            industry=industry,
            services=services,
            brand_info=brand_info,
            count=topics_count,
            seasonal_context=seasonal_events
        )

        # Step 3: Balance categories
        print("  Balancing topic categories...")
        balanced_topics = self.categorizer.balance_categories(topics, topics_count)

        # If we need more topics, generate more
        if len(balanced_topics) < topics_count:
            print(f"  Generating {topics_count - len(balanced_topics)} additional topics...")
            additional = self.topic_generator.generate_topics(
                industry=industry,
                services=services,
                brand_info=brand_info,
                count=topics_count - len(balanced_topics),
                seasonal_context=seasonal_events
            )
            balanced_topics.extend(additional)

        # Step 4: Schedule topics across the calendar
        print("  Scheduling topics across 90 days...")
        scheduled_topics = self._schedule_topics(
            topics=balanced_topics[:topics_count],
            start_date=start_date,
            duration_days=duration_days,
            videos_per_week=videos_per_week,
            seasonal_events=seasonal_events
        )

        # Step 5: Build calendar data structure
        calendar_data = {
            'calendar_id': self._generate_calendar_id(brand_info['business_name']),
            'client_name': brand_info['business_name'],
            'industry': industry,
            'generated_date': datetime.now().isoformat(),
            'start_date': start_date.date().isoformat(),
            'duration_days': duration_days,
            'videos_per_week': videos_per_week,
            'total_topics': len(scheduled_topics),
            'topics': scheduled_topics,
            'metadata': {
                'services': services,
                'brand_positioning': brand_info['positioning'],
                'target_audience': brand_info['target_audience'],
                'location': brand_info['location']
            }
        }

        # Step 6: Calculate statistics
        calendar_data['statistics'] = self._calculate_statistics(scheduled_topics)

        print(f"✓ Calendar generated with {len(scheduled_topics)} scheduled topics")

        return calendar_data

    def _schedule_topics(
        self,
        topics: List[TopicIdea],
        start_date: datetime,
        duration_days: int,
        videos_per_week: int,
        seasonal_events: List[Dict]
    ) -> List[Dict]:
        """
        Schedule topics across the calendar period.

        Args:
            topics: List of TopicIdea objects to schedule
            start_date: Starting date
            duration_days: Duration in days
            videos_per_week: Videos per week
            seasonal_events: Seasonal event data

        Returns:
            List of scheduled topic dictionaries
        """
        # Define publishing days (e.g., Monday, Wednesday, Friday for 3/week)
        publish_days_map = {
            3: [0, 2, 4],  # Mon, Wed, Fri
            4: [0, 1, 3, 4],  # Mon, Tue, Thu, Fri
            5: [0, 1, 2, 3, 4],  # Mon-Fri
            7: [0, 1, 2, 3, 4, 5, 6]  # Every day
        }

        publish_days = publish_days_map.get(videos_per_week, [0, 2, 4])

        # Generate list of publish dates
        publish_dates = []
        current_date = start_date
        end_date = start_date + timedelta(days=duration_days)

        while current_date <= end_date:
            if current_date.weekday() in publish_days:
                publish_dates.append(current_date)
            current_date += timedelta(days=1)

        # Sort topics by priority (high first)
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        sorted_topics = sorted(
            topics,
            key=lambda t: (
                priority_order.get(t.priority.lower(), 3),
                0 if t.category == 'seasonal' else 1  # Seasonal topics get slight boost
            )
        )

        # Schedule seasonal topics first (at appropriate times)
        scheduled_topics = []
        seasonal_topic_indices = set()

        # Map seasonal events to topics
        seasonal_map = self._map_seasonal_topics(sorted_topics, seasonal_events)

        for event_date, event_topics in seasonal_map.items():
            for topic in event_topics:
                # Find nearest publish date before the event
                ideal_date = event_date - timedelta(days=21)  # 3 weeks before
                actual_date = self._find_nearest_publish_date(ideal_date, publish_dates, scheduled_topics)

                if actual_date:
                    scheduled_topics.append(self._create_scheduled_topic(topic, actual_date, event_topics[0] if event_topics else None))
                    seasonal_topic_indices.add(id(topic))

        # Schedule remaining topics
        remaining_topics = [t for t in sorted_topics if id(t) not in seasonal_topic_indices]

        # Mix categories for variety
        mixed_topics = self._mix_topic_categories(remaining_topics)

        for topic in mixed_topics:
            # Find next available date
            available_date = self._find_next_available_date(publish_dates, scheduled_topics)

            if available_date:
                scheduled_topics.append(self._create_scheduled_topic(topic, available_date))

            if len(scheduled_topics) >= len(publish_dates):
                break  # Calendar is full

        # Sort by date
        scheduled_topics.sort(key=lambda x: x['scheduled_date'])

        return scheduled_topics

    def _map_seasonal_topics(
        self,
        topics: List[TopicIdea],
        seasonal_events: List[Dict]
    ) -> Dict[datetime, List[TopicIdea]]:
        """Map seasonal events to matching topics"""
        seasonal_map = {}

        for event in seasonal_events:
            if 'ideal_publish_date' in event:
                event_date = event['ideal_publish_date']
                if not isinstance(event_date, datetime):
                    continue

                # Find topics that match this seasonal event
                matching_topics = [
                    t for t in topics
                    if t.category == 'seasonal' or
                    any(keyword.lower() in event['event'].lower() for keyword in t.keywords)
                ]

                if matching_topics:
                    if event_date not in seasonal_map:
                        seasonal_map[event_date] = []
                    seasonal_map[event_date].extend(matching_topics[:2])  # Max 2 per event

        return seasonal_map

    def _find_nearest_publish_date(
        self,
        target_date: datetime,
        available_dates: List[datetime],
        already_scheduled: List[Dict]
    ) -> Optional[datetime]:
        """Find the nearest available publish date to target"""
        scheduled_dates = set(t['scheduled_date'] for t in already_scheduled)

        # Filter to dates not already used
        available = [d for d in available_dates if d.date().isoformat() not in scheduled_dates]

        if not available:
            return None

        # Find closest to target
        closest = min(available, key=lambda d: abs((d - target_date).days))

        return closest

    def _find_next_available_date(
        self,
        available_dates: List[datetime],
        already_scheduled: List[Dict]
    ) -> Optional[datetime]:
        """Find next available date that's not already scheduled"""
        scheduled_dates = set(t['scheduled_date'] for t in already_scheduled)

        for date in available_dates:
            if date.date().isoformat() not in scheduled_dates:
                return date

        return None

    def _mix_topic_categories(self, topics: List[TopicIdea]) -> List[TopicIdea]:
        """Mix topic categories for variety"""
        categorized = self.categorizer.categorize_by_type(topics)

        mixed = []
        max_length = max(len(topics_list) for topics_list in categorized.values()) if categorized else 0

        # Interleave categories
        for i in range(max_length):
            for category in ['educational', 'problem-solving', 'how-to', 'seasonal', 'promotional']:
                if category in categorized and i < len(categorized[category]):
                    mixed.append(categorized[category][i])

        return mixed

    def _create_scheduled_topic(
        self,
        topic: TopicIdea,
        scheduled_date: datetime,
        seasonal_event: Optional[str] = None
    ) -> Dict:
        """Create a scheduled topic dictionary"""
        return {
            'scheduled_date': scheduled_date.date().isoformat(),
            'title': topic.title,
            'category': topic.category,
            'priority': topic.priority,
            'hook': topic.hook,
            'keywords': topic.keywords if isinstance(topic.keywords, list) else [topic.keywords],
            'target_audience': topic.target_audience,
            'description': topic.description or '',
            'funnel_stage': topic.funnel_stage or 'awareness',
            'status': 'Pending',
            'estimated_length': getattr(topic, 'estimated_length', 60),
            'seasonal_event': seasonal_event
        }

    def _calculate_statistics(self, scheduled_topics: List[Dict]) -> Dict:
        """Calculate calendar statistics"""
        total = len(scheduled_topics)

        categories = {}
        priorities = {}
        funnel_stages = {}

        for topic in scheduled_topics:
            # Count categories
            cat = topic.get('category', 'unknown')
            categories[cat] = categories.get(cat, 0) + 1

            # Count priorities
            pri = topic.get('priority', 'unknown')
            priorities[pri] = priorities.get(pri, 0) + 1

            # Count funnel stages
            stage = topic.get('funnel_stage', 'unknown')
            funnel_stages[stage] = funnel_stages.get(stage, 0) + 1

        return {
            'total_topics': total,
            'by_category': categories,
            'by_priority': priorities,
            'by_funnel_stage': funnel_stages,
            'seasonal_count': sum(1 for t in scheduled_topics if t.get('category') == 'seasonal'),
            'high_priority_count': priorities.get('high', 0)
        }

    def _generate_calendar_id(self, business_name: str) -> str:
        """Generate a unique calendar ID"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        name_slug = business_name.lower().replace(' ', '-').replace('&', 'and')[:20]
        return f"{name_slug}-{timestamp}"

    def export_calendar(
        self,
        calendar_data: Dict,
        filename: str,
        formats: Optional[List[str]] = None
    ) -> Dict[str, str]:
        """
        Export calendar to specified formats.

        Args:
            calendar_data: Calendar dictionary
            filename: Base filename
            formats: List of formats ['csv', 'json', 'excel', 'airtable'] or None for all

        Returns:
            Dictionary mapping format names to file paths
        """
        if formats is None or 'all' in formats:
            return self.exporter.export_all_formats(calendar_data, filename)

        exports = {}

        if 'csv' in formats:
            exports['csv'] = self.exporter.export_to_csv(calendar_data, filename)

        if 'json' in formats:
            exports['json'] = self.exporter.export_to_json(calendar_data, filename)

        if 'excel' in formats:
            exports['excel'] = self.exporter.export_to_excel(calendar_data, filename)

        if 'airtable' in formats:
            exports['airtable'] = self.exporter.export_to_airtable_json(calendar_data, filename)

        return exports


def main():
    """Example usage"""

    # Example client configuration
    client_config = {
        "business_name": "ABC Heating & Cooling",
        "industry": "hvac",
        "services": [
            "AC repair",
            "heating installation",
            "HVAC maintenance",
            "duct cleaning",
            "thermostat upgrades"
        ],
        "location": "Raleigh, NC",
        "brand_positioning": "family-owned, 20+ years experience, same-day service",
        "target_audience": "homeowners 30-65 years old"
    }

    # Check for API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("⚠️  ANTHROPIC_API_KEY not set.")
        print("Set it to generate a real calendar with AI-powered topics.")
        print("\nExample: export ANTHROPIC_API_KEY='your-key-here'\n")
        return

    try:
        # Initialize generator
        generator = ContentCalendarGenerator()

        # Generate calendar
        calendar = generator.generate_calendar(
            client_config=client_config,
            start_date=datetime(2025, 10, 23),
            duration_days=90,
            topics_count=100,
            videos_per_week=3
        )

        # Print summary
        print(f"\n{'='*60}")
        print(f"CALENDAR SUMMARY")
        print(f"{'='*60}")
        print(f"Client: {calendar['client_name']}")
        print(f"Topics: {calendar['total_topics']}")
        print(f"Duration: {calendar['duration_days']} days")
        print(f"Start: {calendar['start_date']}")
        print(f"\nStatistics:")
        stats = calendar['statistics']
        print(f"  Seasonal: {stats['seasonal_count']}")
        print(f"  High Priority: {stats['high_priority_count']}")
        print(f"\nCategory Distribution:")
        for cat, count in stats['by_category'].items():
            print(f"  {cat}: {count}")

        # Export calendar
        print(f"\n{'='*60}")
        print("EXPORTING CALENDAR...")
        print(f"{'='*60}")

        exports = generator.export_calendar(
            calendar,
            "abc-heating-calendar",
            formats=['csv', 'json', 'excel']
        )

        print("\nExported files:")
        for fmt, path in exports.items():
            print(f"  {fmt.upper()}: {path}")

        print("\n✓ Calendar generation complete!")

    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
