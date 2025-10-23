# AI Content Calendar Generator

Automatically generate comprehensive 90-day video content calendars for trades and med spa businesses. This system eliminates the "what content should we create?" bottleneck by generating 50-100 targeted topic ideas based on industry, services, and seasonal opportunities.

## Features

- **AI-Powered Topic Generation**: Uses Claude AI to generate 100+ relevant video topics
- **Seasonal Intelligence**: Automatically schedules seasonal content at optimal times
- **Smart Categorization**: Balances educational (40%), problem-solving (30%), seasonal (20%), and promotional (10%) content
- **Priority Scoring**: Ranks topics by urgency, search volume, and business impact
- **Multi-Format Export**: CSV, JSON, Excel, and Airtable-compatible formats
- **Competitor Gap Analysis**: Identifies content opportunities competitors are missing
- **Industry-Specific**: Tailored templates for HVAC, plumbing, electrical, and med spa businesses

## Quick Start

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### Basic Usage

```python
from src.calendar_generator import ContentCalendarGenerator
from datetime import datetime

# Configure your client
client_config = {
    "business_name": "ABC Heating & Cooling",
    "industry": "hvac",
    "services": [
        "AC repair",
        "heating installation",
        "HVAC maintenance",
        "duct cleaning"
    ],
    "location": "Raleigh, NC",
    "brand_positioning": "family-owned, 20+ years experience, same-day service",
    "target_audience": "homeowners 30-65 years old"
}

# Generate calendar
generator = ContentCalendarGenerator()

calendar = generator.generate_calendar(
    client_config=client_config,
    start_date=datetime(2025, 10, 23),
    duration_days=90,
    topics_count=100,
    videos_per_week=3
)

# Export to multiple formats
exports = generator.export_calendar(
    calendar,
    "abc-heating-calendar",
    formats=['csv', 'json', 'excel', 'airtable']
)

print(f"Calendar generated with {calendar['total_topics']} topics")
print(f"Exported to: {exports}")
```

### Command Line Usage

```bash
# Generate a calendar
python -m src.calendar_generator

# The main() function demonstrates usage with sample data
```

## Project Structure

```
content-calendar/
├── src/
│   ├── calendar_generator.py      # Main orchestrator
│   ├── topic_generator.py         # AI topic generation
│   ├── seasonal_planner.py        # Seasonal content logic
│   ├── categorizer.py             # Topic organization
│   ├── exporter.py                # Multi-format export
│   └── competitor_analyzer.py     # Gap analysis
├── data/
│   ├── industry_topics/           # Industry-specific topic templates
│   │   ├── hvac_topics.json
│   │   ├── plumbing_topics.json
│   │   ├── electrical_topics.json
│   │   └── medspa_topics.json
│   └── seasonal_events/
│       └── us_seasons.json        # Seasonal planning data
├── output/
│   ├── calendars/                 # Generated calendars
│   └── reports/                   # Analysis reports
└── requirements.txt
```

## Key Components

### 1. Seasonal Planner (`seasonal_planner.py`)

Analyzes seasonal opportunities and timing:

```python
from src.seasonal_planner import SeasonalPlanner

planner = SeasonalPlanner()

# Get seasonal recommendations
recommendations = planner.get_seasonal_recommendations(
    industry="hvac",
    start_date=datetime.now(),
    duration_days=90
)

for rec in recommendations:
    print(f"{rec['event']}: {rec['priority_score']} priority")
```

### 2. Topic Generator (`topic_generator.py`)

AI-powered topic generation:

```python
from src.topic_generator import TopicGenerator

generator = TopicGenerator()

topics = generator.generate_topics(
    industry="hvac",
    services=["AC repair", "heating installation"],
    brand_info={
        "business_name": "ABC Heating",
        "positioning": "family-owned, expert service",
        "target_audience": "homeowners"
    },
    count=50
)

for topic in topics[:5]:
    print(f"{topic.title} - {topic.category}")
```

### 3. Topic Categorizer (`categorizer.py`)

Organizes and balances topic distribution:

```python
from src.categorizer import TopicCategorizer

categorizer = TopicCategorizer()

# Validate distribution
validation = categorizer.validate_distribution(topics)
print(f"Distribution valid: {validation['valid']}")

# Get summary
summary = categorizer.get_category_summary(topics)
print(f"By category: {summary['by_type']}")
```

### 4. Exporter (`exporter.py`)

Export to multiple formats:

```python
from src.exporter import CalendarExporter

exporter = CalendarExporter()

# Export to CSV
csv_path = exporter.export_to_csv(calendar_data, "my-calendar")

# Export to Excel
excel_path = exporter.export_to_excel(calendar_data, "my-calendar")

# Export all formats
exports = exporter.export_all_formats(calendar_data, "my-calendar")
```

### 5. Competitor Analyzer (`competitor_analyzer.py`)

Identify content gaps:

```python
from src.competitor_analyzer import CompetitorAnalyzer

analyzer = CompetitorAnalyzer()

analysis = analyzer.analyze_content_gaps(
    client_topics=your_topics,
    competitor_urls=["competitor1.com", "competitor2.com"],
    industry="hvac"
)

print(f"Missing topics: {analysis['content_gaps']['missing_from_client']}")
```

## Output Formats

### CSV Export

```csv
Date,Title,Category,Priority,Hook,Keywords,Status
2025-10-23,"5 Signs You Need AC Repair",problem-solving,high,"Is your AC making strange noises?","AC repair, HVAC problems",Pending
```

### JSON Export

```json
{
  "calendar_id": "abc-heating-20251023",
  "client_name": "ABC Heating & Cooling",
  "total_topics": 100,
  "topics": [
    {
      "scheduled_date": "2025-10-23",
      "title": "5 Signs Your Need AC Repair",
      "category": "problem-solving",
      "priority": "high",
      "hook": "Is your AC making strange noises?",
      "keywords": ["AC repair", "HVAC problems"],
      "funnel_stage": "awareness"
    }
  ]
}
```

### Excel Export

Multi-sheet workbook with:
- Metadata sheet
- Content calendar
- Category summary
- Priority summary

## Configuration Options

### Client Configuration

```python
client_config = {
    "business_name": str,          # Required: Business name
    "industry": str,               # Required: hvac|plumbing|electrical|medspa
    "services": List[str],         # Required: List of services
    "location": str,               # Optional: Geographic location
    "brand_positioning": str,      # Optional: Brand positioning statement
    "target_audience": str         # Optional: Target audience description
}
```

### Generation Options

```python
generator.generate_calendar(
    client_config=config,
    start_date=datetime.now(),     # Starting date for calendar
    duration_days=90,              # Calendar duration (default: 90)
    topics_count=100,              # Number of topics to generate (default: 100)
    videos_per_week=3              # Publishing frequency (default: 3)
)
```

## Industry Templates

The system includes pre-built topic templates for:

- **HVAC**: AC repair, heating, maintenance, air quality, seasonal prep
- **Plumbing**: Repairs, installations, emergency service, water quality
- **Electrical**: Safety, installations, upgrades, smart home
- **Med Spa**: Injectables, skin treatments, body contouring, seasonal prep

## Seasonal Events

Automatically schedules content around:

- **HVAC**: Summer cooling prep, winter heating season, spring maintenance
- **Plumbing**: Winterization, spring outdoor prep, emergency preparedness
- **Electrical**: Holiday lighting, storm prep, energy efficiency
- **Med Spa**: Wedding season, summer body prep, holiday glam

## Best Practices

1. **Start Early**: Generate calendars 2-4 weeks before the period starts
2. **Seasonal Timing**: Publish seasonal content 2-3 weeks before the event/season
3. **Content Mix**: Maintain 40% educational, 30% problem-solving, 20% seasonal, 10% promotional
4. **Frequency**: 3-5 videos per week works best for most businesses
5. **Review**: Always review AI-generated topics for brand alignment

## Troubleshooting

### API Key Issues

```bash
# Set your API key
export ANTHROPIC_API_KEY='your-key-here'

# Or create .env file
echo "ANTHROPIC_API_KEY=your-key-here" > .env
```

### Topic Quality

If topics seem generic:
- Add more specific services to `services` list
- Provide detailed `brand_positioning` statement
- Include `target_audience` description
- Use industry-specific keywords

### Distribution Issues

If category distribution is off:
```python
# Manually balance categories
balanced_topics = categorizer.balance_categories(topics, target_total=100)
```

## Examples

See `src/calendar_generator.py` main() function for complete working example.

## API Reference

See individual module docstrings for detailed API documentation:

```python
help(ContentCalendarGenerator)
help(TopicGenerator)
help(SeasonalPlanner)
```

## License

Proprietary - Internal Use Only

## Support

For issues or questions, contact the development team.
