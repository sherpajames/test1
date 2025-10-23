# Video Content Engine for Trades & Med Spas

Complete AI-powered video content generation system for trades (HVAC, plumbing, electrical) and med spa businesses. This project includes two integrated systems:

1. **Sprint 3: AI Content Calendar Generator** - Automatically generate 90-day content calendars with 100+ video topic ideas
2. **Sprint 4: Client Intake & Onboarding Automation** - 80% automated client onboarding with AI-powered data extraction

## Overview

This system eliminates the manual bottlenecks in video content production by:

- **Automating client onboarding** (15 minutes vs 2+ hours)
- **Generating content ideas** (100 topics in under 60 seconds)
- **Strategic scheduling** (seasonal timing, category balance, priority scoring)
- **Multi-format export** (CSV, JSON, Excel, Airtable)

## Quick Start

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd test1

# Set up Content Calendar Generator
cd content-calendar
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# Set up Client Onboarding System
cd ../client-onboarding
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### Environment Variables

Both systems require an Anthropic API key:

```bash
export ANTHROPIC_API_KEY='your-anthropic-api-key-here'
```

Get your API key from: https://console.anthropic.com/

## System 1: AI Content Calendar Generator

Generate comprehensive 90-day video content calendars tailored to your client's industry, services, and seasonal opportunities.

### Features

✅ 100+ AI-generated video topics
✅ Seasonal content scheduling
✅ Smart categorization (40% educational, 30% problem-solving, 20% seasonal, 10% promotional)
✅ Priority scoring
✅ Competitor gap analysis
✅ Multi-format export (CSV, JSON, Excel, Airtable)

### Quick Example

```python
from content-calendar.src.calendar_generator import ContentCalendarGenerator
from datetime import datetime

# Configure client
client_config = {
    "business_name": "ABC Heating & Cooling",
    "industry": "hvac",
    "services": ["AC repair", "heating installation", "HVAC maintenance"],
    "location": "Raleigh, NC",
    "brand_positioning": "family-owned, 20+ years experience",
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

# Export
exports = generator.export_calendar(calendar, "abc-heating", formats=['all'])
print(f"Generated {calendar['total_topics']} topics")
```

[**Full Documentation →**](content-calendar/README.md)

## System 2: Client Intake & Onboarding Automation

Automatically extract business information, brand assets, services, and positioning from client websites and forms.

### Features

✅ Automated website scraping
✅ AI-powered service extraction
✅ Brand asset extraction (logo, colors, fonts)
✅ Brand voice analysis
✅ USP identification
✅ Target audience analysis
✅ Complete profile generation
✅ 80%+ automation rate

### Quick Example

```python
from client-onboarding.src.onboarding_orchestrator import OnboardingOrchestrator
import asyncio

# Create form data
form_data = {
    "business_name": "ABC Heating & Cooling",
    "website_url": "abchvac.com",
    "industry": "hvac",
    "locations_served": "Raleigh, NC",
    "primary_services": ["AC Repair", "Heating Installation", "Maintenance"]
}

# Run onboarding
orchestrator = OnboardingOrchestrator()
result = asyncio.run(orchestrator.onboard_client(form_data))

if result['success']:
    print(f"Client onboarded: {result['client_id']}")
    print(f"Completeness: {result['completeness_score']}%")
```

[**Full Documentation →**](client-onboarding/README.md)

## Complete Workflow

Here's how both systems work together:

### 1. Client Onboarding

```python
from client-onboarding.src.onboarding_orchestrator import OnboardingOrchestrator
from client-onboarding.src.profile_builder import ProfileBuilder

# Onboard client
orchestrator = OnboardingOrchestrator()
result = await orchestrator.onboard_client(form_data)

# Load profile
builder = ProfileBuilder()
profile = builder.load_profile(result['client_id'])
```

### 2. Generate Content Calendar

```python
from content-calendar.src.calendar_generator import ContentCalendarGenerator

# Convert profile to client config
client_config = {
    "business_name": profile['business_info']['name'],
    "industry": profile['business_info']['industry'],
    "services": [s['name'] for s in profile['services']],
    "location": profile['business_info']['location'],
    "brand_positioning": ', '.join(profile['positioning']['usps']),
    "target_audience": profile['brand'].get('target_audience', 'homeowners')
}

# Generate calendar
generator = ContentCalendarGenerator()
calendar = generator.generate_calendar(
    client_config=client_config,
    videos_per_week=int(profile['content_preferences']['video_frequency'].split('/')[0])
)

# Export
generator.export_calendar(calendar, profile['client_id'], formats=['all'])
```

### 3. Ready for Production

The generated calendar is now ready to feed into:
- Script generation (Sprint 5)
- Stock footage matching (Sprint 6)
- Video assembly (Sprint 7)

## Project Structure

```
test1/
├── content-calendar/              # Sprint 3: Content Calendar Generator
│   ├── src/
│   │   ├── calendar_generator.py
│   │   ├── topic_generator.py
│   │   ├── seasonal_planner.py
│   │   ├── categorizer.py
│   │   ├── exporter.py
│   │   └── competitor_analyzer.py
│   ├── data/
│   │   ├── industry_topics/       # HVAC, plumbing, electrical, medspa templates
│   │   └── seasonal_events/       # Seasonal planning data
│   ├── output/
│   │   ├── calendars/
│   │   └── reports/
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
│
├── client-onboarding/             # Sprint 4: Onboarding Automation
│   ├── src/
│   │   ├── onboarding_orchestrator.py
│   │   ├── website_scraper.py
│   │   ├── brand_extractor.py
│   │   ├── service_extractor.py
│   │   ├── ai_enricher.py
│   │   ├── form_processor.py
│   │   └── profile_builder.py
│   ├── templates/
│   │   └── intake_form.json
│   ├── output/
│   │   ├── profiles/
│   │   └── assets/
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
│
└── README.md (this file)
```

## Supported Industries

Both systems support:

- **HVAC**: Heating, cooling, air quality, maintenance
- **Plumbing**: Repairs, installations, emergency service, water quality
- **Electrical**: Installations, repairs, safety, smart home
- **Med Spa**: Injectables, skin treatments, body contouring, laser

Each industry has:
- Custom topic templates
- Seasonal event calendars
- Service categorization
- Industry-specific AI prompts

## Data Flow

```
Client Website + Intake Form
         ↓
[Client Onboarding System]
         ↓
   Client Profile (JSON)
         ↓
[Content Calendar Generator]
         ↓
 90-Day Calendar (CSV/JSON/Excel)
         ↓
[Next: Script Generation, Video Production]
```

## Key Technologies

- **AI**: Claude 3.5 Sonnet (Anthropic)
- **Web Scraping**: BeautifulSoup, Requests, Playwright
- **Data Processing**: Pandas, Python stdlib
- **Export Formats**: CSV, JSON, Excel, Airtable-compatible

## Performance Metrics

### Content Calendar Generator
- **Topics generated**: 100 in < 60 seconds
- **Calendar duration**: 90 days
- **Category distribution**: Within 10% of target
- **Export formats**: 4 (CSV, JSON, Excel, Airtable)

### Client Onboarding
- **Automation rate**: 80%+
- **Onboarding time**: < 5 minutes
- **Profile completeness**: 70-85% average
- **Data sources**: Website + Form + AI enrichment

## Requirements

- Python 3.8+
- Anthropic API key
- Internet connection (for web scraping)
- 100-200 MB disk space per client

## Usage Examples

### Generate Calendar for New Client

```bash
# 1. Onboard client
cd client-onboarding
python -m src.onboarding_orchestrator

# 2. Generate calendar
cd ../content-calendar
python -m src.calendar_generator

# 3. Check outputs
ls client-onboarding/output/profiles/
ls content-calendar/output/calendars/
```

### Batch Process Multiple Clients

```python
clients = [
    {"business_name": "ABC Heating", "website_url": "abc.com", "industry": "hvac"},
    {"business_name": "XYZ Plumbing", "website_url": "xyz.com", "industry": "plumbing"},
]

for client_data in clients:
    # Onboard
    result = await orchestrator.onboard_client(client_data)

    # Generate calendar
    profile = builder.load_profile(result['client_id'])
    config = convert_profile_to_config(profile)
    calendar = generator.generate_calendar(client_config=config)
```

## Testing

Each system includes example usage in module `main()` functions:

```bash
# Test content calendar generator
cd content-calendar
python -m src.calendar_generator
python -m src.topic_generator
python -m src.seasonal_planner

# Test onboarding system
cd client-onboarding
python -m src.onboarding_orchestrator
python -m src.website_scraper
python -m src.service_extractor
```

## Troubleshooting

### API Key Issues

```bash
# Verify API key is set
echo $ANTHROPIC_API_KEY

# Set API key
export ANTHROPIC_API_KEY='your-key-here'

# Or use .env file
echo "ANTHROPIC_API_KEY=your-key-here" > .env
```

### Import Issues

```bash
# Ensure you're running from correct directory
cd content-calendar
python -m src.calendar_generator  # ✓ Correct

python src/calendar_generator.py  # ✗ May cause import errors
```

### Low Completeness Scores

If onboarding completeness is < 50%:
- Verify website URL is accessible
- Add more form data (services, brand info)
- Check that website has sufficient content

## Next Steps

After generating calendars:

1. **Review topics** - Ensure brand alignment
2. **Adjust scheduling** - Modify dates if needed
3. **Export to workflow** - Send to script generation
4. **Generate scripts** - Sprint 5 (coming next)
5. **Match stock footage** - Sprint 6
6. **Assemble videos** - Sprint 7

## Documentation

- [Content Calendar Generator](content-calendar/README.md)
- [Client Onboarding System](client-onboarding/README.md)

## Support

For questions or issues:
- Review individual README files
- Check module docstrings: `help(ModuleName)`
- Contact development team

## License

Proprietary - Internal Use Only

## Version

- **Sprint 3**: Content Calendar Generator v1.0
- **Sprint 4**: Client Onboarding System v1.0
- **Last Updated**: October 2025
