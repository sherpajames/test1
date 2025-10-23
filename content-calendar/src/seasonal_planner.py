"""
Seasonal Planning Engine

Analyzes seasonal events, holidays, and industry-specific timing
to generate timely content recommendations.
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class SeasonalEvent:
    """Represents a seasonal event or opportunity"""
    event: str
    timing: str
    urgency: str
    description: str
    season: str
    industry: str
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class SeasonalPlanner:
    """
    Manages seasonal content planning based on location, industry, and timing.
    """

    def __init__(self, data_path: Optional[str] = None):
        """
        Initialize the seasonal planner.

        Args:
            data_path: Path to seasonal events data directory
        """
        if data_path is None:
            data_path = Path(__file__).parent.parent / "data" / "seasonal_events"
        else:
            data_path = Path(data_path)

        self.data_path = data_path
        self.seasonal_data = self._load_seasonal_data()

    def _load_seasonal_data(self) -> Dict:
        """Load seasonal events from JSON file"""
        seasons_file = self.data_path / "us_seasons.json"

        if not seasons_file.exists():
            raise FileNotFoundError(f"Seasonal data not found at {seasons_file}")

        with open(seasons_file, 'r') as f:
            return json.load(f)

    def _get_season_from_date(self, date: datetime) -> str:
        """
        Determine the season from a given date.

        Args:
            date: The date to check

        Returns:
            Season name (spring, summer, fall, winter)
        """
        month = date.month

        if month in [3, 4, 5]:
            return "spring"
        elif month in [6, 7, 8]:
            return "summer"
        elif month in [9, 10, 11]:
            return "fall"
        else:  # 12, 1, 2
            return "winter"

    def _parse_timing(self, timing: str, year: int) -> tuple:
        """
        Parse timing string (e.g., "March-April") into date range.

        Args:
            timing: Timing string like "March-April" or "June-August"
            year: Year to use for dates

        Returns:
            Tuple of (start_date, end_date)
        """
        month_map = {
            "january": 1, "february": 2, "march": 3, "april": 4,
            "may": 5, "june": 6, "july": 7, "august": 8,
            "september": 9, "october": 10, "november": 11, "december": 12
        }

        parts = timing.lower().split('-')

        if len(parts) == 2:
            start_month = month_map.get(parts[0].strip())
            end_month = month_map.get(parts[1].strip())

            if start_month and end_month:
                start_date = datetime(year, start_month, 1)
                # Last day of end month
                if end_month == 12:
                    end_date = datetime(year, 12, 31)
                else:
                    end_date = datetime(year, end_month + 1, 1) - timedelta(days=1)

                return start_date, end_date

        # Single month
        single_month = month_map.get(parts[0].strip().lower())
        if single_month:
            start_date = datetime(year, single_month, 1)
            if single_month == 12:
                end_date = datetime(year, 12, 31)
            else:
                end_date = datetime(year, single_month + 1, 1) - timedelta(days=1)
            return start_date, end_date

        return None, None

    def get_seasonal_topics(
        self,
        industry: str,
        start_date: datetime,
        duration_days: int = 90,
        location: Optional[str] = None
    ) -> List[SeasonalEvent]:
        """
        Get relevant seasonal topics for a given industry and timeframe.

        Args:
            industry: Industry type (hvac, plumbing, electrical, medspa)
            start_date: Starting date for content planning
            duration_days: Number of days to plan for
            location: Geographic location (for future enhancement)

        Returns:
            List of SeasonalEvent objects relevant to the timeframe
        """
        if industry not in self.seasonal_data:
            raise ValueError(f"Industry '{industry}' not found in seasonal data")

        industry_data = self.seasonal_data[industry]
        end_date = start_date + timedelta(days=duration_days)

        seasonal_events = []

        # Get current and upcoming seasons
        current_date = start_date
        covered_seasons = set()

        while current_date <= end_date:
            season = self._get_season_from_date(current_date)
            covered_seasons.add(season)
            current_date += timedelta(days=30)  # Check monthly

        # Collect events from all relevant seasons
        for season in covered_seasons:
            if season in industry_data:
                for event_data in industry_data[season]:
                    event_start, event_end = self._parse_timing(
                        event_data['timing'],
                        start_date.year
                    )

                    # Check if event overlaps with our planning window
                    if event_start and event_end:
                        # Add lead time (2-4 weeks before event)
                        content_date = event_start - timedelta(days=21)

                        if start_date <= content_date <= end_date or \
                           (event_start <= end_date and event_end >= start_date):

                            event = SeasonalEvent(
                                event=event_data['event'],
                                timing=event_data['timing'],
                                urgency=event_data['urgency'],
                                description=event_data['description'],
                                season=season,
                                industry=industry,
                                start_date=event_start,
                                end_date=event_end
                            )
                            seasonal_events.append(event)

        # Sort by urgency and timing
        urgency_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
        seasonal_events.sort(
            key=lambda x: (
                urgency_order.get(x.urgency, 4),
                x.start_date if x.start_date else datetime.max
            )
        )

        return seasonal_events

    def get_upcoming_holidays(
        self,
        start_date: datetime,
        duration_days: int = 90
    ) -> List[Dict]:
        """
        Get holidays within the planning timeframe.

        Args:
            start_date: Starting date
            duration_days: Number of days to plan for

        Returns:
            List of holiday dictionaries
        """
        if "holidays" not in self.seasonal_data:
            return []

        holidays_data = self.seasonal_data["holidays"]
        end_date = start_date + timedelta(days=duration_days)

        relevant_holidays = []

        current_date = start_date
        while current_date <= end_date:
            month_name = current_date.strftime("%B").lower()

            if month_name in holidays_data:
                for holiday in holidays_data[month_name]:
                    relevant_holidays.append({
                        "holiday": holiday,
                        "month": month_name,
                        "year": current_date.year
                    })

            # Move to next month
            if current_date.month == 12:
                current_date = datetime(current_date.year + 1, 1, 1)
            else:
                current_date = datetime(current_date.year, current_date.month + 1, 1)

        return relevant_holidays

    def get_priority_score(self, event: SeasonalEvent, current_date: datetime) -> int:
        """
        Calculate priority score for a seasonal event based on timing and urgency.

        Args:
            event: SeasonalEvent to score
            current_date: Current date for comparison

        Returns:
            Priority score (0-100, higher is more urgent)
        """
        score = 0

        # Urgency scoring (0-40 points)
        urgency_scores = {
            'critical': 40,
            'high': 30,
            'medium': 20,
            'low': 10
        }
        score += urgency_scores.get(event.urgency, 0)

        # Timing scoring (0-40 points)
        if event.start_date:
            days_until = (event.start_date - current_date).days

            # Ideal content timing is 2-4 weeks before event
            if 14 <= days_until <= 28:
                score += 40
            elif 7 <= days_until <= 14 or 28 <= days_until <= 45:
                score += 30
            elif days_until < 7:
                score += 20  # Urgent but maybe too late
            elif days_until < 60:
                score += 15

        # Seasonal relevance (0-20 points)
        current_season = self._get_season_from_date(current_date)
        if event.season == current_season:
            score += 20
        elif self._is_adjacent_season(current_season, event.season):
            score += 10

        return min(score, 100)

    def _is_adjacent_season(self, season1: str, season2: str) -> bool:
        """Check if two seasons are adjacent"""
        seasons_order = ['winter', 'spring', 'summer', 'fall']

        try:
            idx1 = seasons_order.index(season1)
            idx2 = seasons_order.index(season2)
            return abs(idx1 - idx2) == 1 or abs(idx1 - idx2) == 3  # Adjacent or wrap-around
        except ValueError:
            return False

    def get_seasonal_recommendations(
        self,
        industry: str,
        start_date: datetime,
        duration_days: int = 90,
        max_topics: int = 20
    ) -> List[Dict]:
        """
        Get prioritized seasonal content recommendations.

        Args:
            industry: Industry type
            start_date: Starting date
            duration_days: Planning duration
            max_topics: Maximum number of recommendations

        Returns:
            List of seasonal topic recommendations with scores
        """
        events = self.get_seasonal_topics(industry, start_date, duration_days)
        holidays = self.get_upcoming_holidays(start_date, duration_days)

        recommendations = []

        for event in events:
            score = self.get_priority_score(event, start_date)

            # Calculate ideal publish date (2-3 weeks before event)
            if event.start_date:
                ideal_publish = event.start_date - timedelta(days=21)
            else:
                ideal_publish = start_date

            recommendations.append({
                'event': event.event,
                'description': event.description,
                'urgency': event.urgency,
                'season': event.season,
                'timing': event.timing,
                'priority_score': score,
                'ideal_publish_date': ideal_publish,
                'event_start': event.start_date,
                'suggested_topics': self._generate_topic_ideas(event)
            })

        # Sort by priority score
        recommendations.sort(key=lambda x: x['priority_score'], reverse=True)

        return recommendations[:max_topics]

    def _generate_topic_ideas(self, event: SeasonalEvent) -> List[str]:
        """
        Generate topic ideas for a seasonal event.

        Args:
            event: SeasonalEvent to generate ideas for

        Returns:
            List of topic suggestions
        """
        # Template-based topic generation
        templates = [
            f"Preparing for {event.event}: What you need to know",
            f"{event.event} checklist for homeowners",
            f"Don't wait for {event.event}: Act now",
            f"Common mistakes during {event.event}",
            f"Expert tips for {event.event}",
            f"{event.event}: DIY vs professional service",
            f"How to save money during {event.event}",
            f"Emergency guide: {event.event}"
        ]

        return templates[:3]  # Return top 3 suggestions


def main():
    """Example usage"""
    planner = SeasonalPlanner()

    # Example: Get seasonal topics for HVAC in fall
    start = datetime(2025, 10, 23)
    events = planner.get_seasonal_topics("hvac", start, duration_days=90)

    print(f"Seasonal Events for HVAC (next 90 days from {start.date()}):\n")
    for event in events[:5]:
        print(f"- {event.event}")
        print(f"  Timing: {event.timing}")
        print(f"  Urgency: {event.urgency}")
        print(f"  {event.description}\n")

    # Get recommendations
    print("\nPrioritized Recommendations:")
    recommendations = planner.get_seasonal_recommendations("hvac", start, max_topics=5)

    for i, rec in enumerate(recommendations, 1):
        print(f"\n{i}. {rec['event']} (Score: {rec['priority_score']})")
        print(f"   Publish by: {rec['ideal_publish_date'].date()}")
        print(f"   Topics:")
        for topic in rec['suggested_topics']:
            print(f"   - {topic}")


if __name__ == "__main__":
    main()
