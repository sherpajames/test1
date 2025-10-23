# Client Intake & Onboarding Automation

Automatically extract business information, brand assets, service offerings, and competitive positioning from new clients through smart forms and web scraping. This system achieves 80%+ automation of the client onboarding process, reducing manual data entry from hours to minutes.

## Features

- **Automated Website Scraping**: Extract business info, contact details, and content from client websites
- **AI-Powered Service Extraction**: Identify all services offered using Claude AI
- **Brand Asset Extraction**: Automatically download logos and extract brand colors
- **Brand Voice Analysis**: AI analysis of tone, personality, and messaging style
- **USP Identification**: Extract unique selling propositions and differentiators
- **Target Audience Analysis**: Determine demographics and customer needs
- **Form Processing**: Validate and process intake form responses
- **Complete Profile Building**: Combine all data sources into unified client profile
- **Validation & Quality Control**: 80%+ completeness scores with error flagging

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
from src.onboarding_orchestrator import OnboardingOrchestrator
import asyncio

# Create intake form data
form_data = {
    "business_name": "ABC Heating & Cooling",
    "website_url": "abchvac.com",
    "industry": "hvac",
    "locations_served": "Raleigh, NC",
    "brand_colors": "#FF6B35, #004E89",
    "primary_services": ["AC Repair", "Heating Installation", "HVAC Maintenance"],
    "video_frequency": "3/week",
    "approval_preference": "approve all"
}

# Run onboarding
orchestrator = OnboardingOrchestrator()
result = asyncio.run(orchestrator.onboard_client(form_data))

if result['success']:
    print(f"Client onboarded: {result['client_id']}")
    print(f"Profile saved to: {result['profile_path']}")
    print(f"Completeness: {result['completeness_score']}%")
else:
    print(f"Onboarding failed: {result['errors']}")
```

### Quick Onboarding (URL Only)

```python
# Minimal onboarding with just URL and industry
result = orchestrator.quick_onboard(
    website_url="abchvac.com",
    industry="hvac"
)
```

## Project Structure

```
client-onboarding/
├── src/
│   ├── onboarding_orchestrator.py  # Main workflow coordinator
│   ├── website_scraper.py          # Website data extraction
│   ├── brand_extractor.py          # Logo, colors, fonts
│   ├── service_extractor.py        # AI-powered service identification
│   ├── ai_enricher.py              # Brand voice & USP analysis
│   ├── form_processor.py           # Form validation & processing
│   └── profile_builder.py          # Unified profile creation
├── templates/
│   └── intake_form.json            # Form structure definition
├── output/
│   ├── profiles/                   # Client profiles (JSON)
│   └── assets/                     # Downloaded logos & images
└── requirements.txt
```

## Onboarding Workflow

The system performs a 9-step automated workflow:

1. **Form Validation** - Validate required fields and data formats
2. **Website Scraping** - Extract content, images, and metadata
3. **Brand Asset Extraction** - Download logo, identify colors
4. **Service Extraction** - AI-powered service identification
5. **AI Enrichment** - Brand voice, USPs, target audience
6. **Competitor Analysis** - Optional gap analysis
7. **Profile Building** - Combine all data sources
8. **Validation** - Quality checks and completeness scoring
9. **Save Profile** - Store complete profile as JSON

## Key Components

### 1. Onboarding Orchestrator (`onboarding_orchestrator.py`)

Main coordinator that runs the complete workflow:

```python
from src.onboarding_orchestrator import OnboardingOrchestrator

orchestrator = OnboardingOrchestrator()

result = await orchestrator.onboard_client(form_data)

print(f"Steps completed: {result['steps_completed']}")
print(f"Next steps: {result['next_steps']}")
```

### 2. Website Scraper (`website_scraper.py`)

Extracts data from client websites:

```python
from src.website_scraper import WebsiteScraper

scraper = WebsiteScraper()

data = scraper.scrape_website("https://example.com")

print(f"Business: {data['business_name']}")
print(f"Contact: {data['contact']}")
print(f"Images: {len(data['images'])}")
```

### 3. Brand Extractor (`brand_extractor.py`)

Extracts brand assets:

```python
from src.brand_extractor import BrandExtractor

extractor = BrandExtractor()

assets = extractor.extract_brand_assets(website_data, client_id="abc-001")

print(f"Logo: {assets['logo_url']}")
print(f"Colors: {assets['colors']}")
print(f"Fonts: {assets['fonts']}")
```

### 4. Service Extractor (`service_extractor.py`)

AI-powered service identification:

```python
from src.service_extractor import ServiceExtractor

extractor = ServiceExtractor()

services = extractor.extract_services(
    website_content=website_data,
    industry="hvac"
)

for service in services:
    print(f"- {service['name']} ({service['category']})")
```

### 5. AI Enricher (`ai_enricher.py`)

Analyzes brand voice and positioning:

```python
from src.ai_enricher import AIEnricher

enricher = AIEnricher()

enriched = enricher.enrich_profile(
    website_content=website_data,
    services=services,
    industry="hvac"
)

print(f"Brand voice: {enriched['brand_voice']['tone']}")
print(f"USPs: {enriched['usps']['main_usps']}")
print(f"Target audience: {enriched['target_audience']['primary_audience']}")
```

### 6. Form Processor (`form_processor.py`)

Validates and processes intake forms:

```python
from src.form_processor import FormProcessor

processor = FormProcessor()

result = processor.process_form(form_data)

validation = result['validation']
print(f"Valid: {validation['valid']}")
print(f"Completeness: {validation['completeness']}%")
print(f"Errors: {validation['errors']}")
```

### 7. Profile Builder (`profile_builder.py`)

Creates unified client profiles:

```python
from src.profile_builder import ProfileBuilder

builder = ProfileBuilder()

profile = builder.build_profile(
    form_data=form_data,
    scraped_data=scraped_data,
    brand_assets=brand_assets,
    services=services,
    enriched_data=enriched_data
)

# Save profile
profile_path = builder.save_profile(profile)
```

## Client Profile Structure

```json
{
  "client_id": "abc-heating-a1b2c3d4",
  "created_at": "2025-10-23T10:00:00",
  "business_info": {
    "name": "ABC Heating & Cooling",
    "industry": "hvac",
    "website": "https://abchvac.com",
    "location": "Raleigh, NC",
    "contact": {
      "phone": "(919) 555-1234",
      "email": "info@abchvac.com"
    }
  },
  "brand": {
    "logo_url": "https://abchvac.com/logo.png",
    "colors": {
      "primary": "#FF6B35",
      "secondary": "#004E89"
    },
    "voice": {
      "tone": "professional and friendly",
      "personality": ["trustworthy", "experienced", "responsive"],
      "language_style": "conversational with technical accuracy"
    }
  },
  "services": [
    {
      "name": "AC Repair",
      "category": "repair",
      "description": "Fast, reliable AC repair",
      "keywords": ["AC repair", "air conditioning fix"]
    }
  ],
  "positioning": {
    "usps": ["same-day service", "20+ years experience"],
    "differentiators": ["family-owned", "100% satisfaction guarantee"]
  },
  "content_preferences": {
    "video_frequency": "3/week",
    "approval_required": true
  },
  "metadata": {
    "completeness_score": 85
  }
}
```

## Intake Form Schema

The system supports the following form fields:

### Business Basics
- `business_name` (required)
- `website_url` (required)
- `industry` (required: hvac|plumbing|electrical|medspa)
- `locations_served`

### Brand Info
- `logo_upload` (file)
- `brand_colors` (comma-separated hex codes)
- `brand_voice` (professional|friendly|technical|casual)

### Services
- `primary_services` (comma-separated or list)
- `service_area_radius` (miles)

### Marketing
- `current_marketing` (checkbox: social media, google ads, email)
- `marketing_goals` (text area)
- `competitor_urls` (comma-separated URLs)

### Preferences
- `video_frequency` (3/week|5/week|daily)
- `approval_preference` (approve all|auto-publish low-risk|monthly review)

## Validation & Quality Control

The system validates:

✅ **Required fields**: Business name, website URL, industry
✅ **URL format**: Valid website URLs
✅ **Select options**: Values match allowed options
✅ **Completeness**: Minimum 50% form completion

And provides:

- **Completeness score** (0-100%)
- **Error list**: Missing or invalid fields
- **Warning list**: Recommendations for improvement

## Best Practices

### Data Collection

1. **Minimum Required**: Website URL + Industry
2. **Recommended**: Add business name, location, and 3-5 services
3. **Optimal**: Complete entire form for 100% automation

### Brand Assets

1. **Logo**: System downloads automatically if found, or accepts upload
2. **Colors**: Extract from website or accept manual input
3. **Fonts**: Identified from website CSS

### Service Extraction

1. **Automatic**: Works best with service pages on website
2. **Manual**: Can specify services in form if website is basic
3. **Hybrid**: System merges automated + manual inputs

## Completeness Scoring

Profiles are scored 0-100% based on:

- **Business Info (30%)**: Name, website, contact, location
- **Brand (25%)**: Logo, colors, voice analysis
- **Services (20%)**: Number and quality of services
- **Positioning (15%)**: USPs and social proof
- **Preferences (10%)**: Content settings

### Scoring Targets

- **<50%**: Needs manual review and additional data
- **50-70%**: Usable but incomplete
- **70-85%**: Good quality, ready for content generation
- **85-100%**: Excellent, fully automated

## Error Handling

The system handles:

- **Website unavailable**: Falls back to manual form data
- **Scraping blocked**: Uses form inputs as primary source
- **Logo not found**: Accepts manual upload
- **AI API errors**: Provides defaults, flags for review
- **Partial failures**: Saves progress, continues workflow

## Integration with Content Calendar

Once a profile is complete:

```python
# Load profile
from src.profile_builder import ProfileBuilder
builder = ProfileBuilder()
profile = builder.load_profile("abc-heating-a1b2c3d4")

# Use in content calendar generator
from content-calendar.src.calendar_generator import ContentCalendarGenerator

client_config = {
    "business_name": profile['business_info']['name'],
    "industry": profile['business_info']['industry'],
    "services": [s['name'] for s in profile['services']],
    "brand_positioning": ', '.join(profile['positioning']['usps']),
    "target_audience": profile['brand'].get('target_audience', 'homeowners')
}

generator = ContentCalendarGenerator()
calendar = generator.generate_calendar(client_config=client_config)
```

## Command Line Usage

```bash
# Run demo onboarding
python -m src.onboarding_orchestrator

# Process a form file
python -m src.form_processor < intake_form.json

# Scrape a website
python -m src.website_scraper --url https://example.com

# Extract services
python -m src.service_extractor --url https://example.com --industry hvac
```

## Troubleshooting

### API Key Issues

```bash
export ANTHROPIC_API_KEY='your-key-here'
```

### Website Scraping Fails

- Check robots.txt compliance
- Verify website is accessible
- Try fallback to manual form data

### Low Completeness Scores

- Ensure website URL is correct
- Provide more form data
- Check that website has sufficient content

### Service Extraction Incomplete

- Add `primary_services` to form
- Ensure website has service pages
- Check industry is set correctly

## Examples

See module `main()` functions for working examples:

```bash
python -m src.onboarding_orchestrator
python -m src.website_scraper
python -m src.service_extractor
python -m src.ai_enricher
```

## API Reference

```python
help(OnboardingOrchestrator)
help(WebsiteScraper)
help(ServiceExtractor)
help(AIEnricher)
help(ProfileBuilder)
```

## License

Proprietary - Internal Use Only

## Support

For issues or questions, contact the development team.
