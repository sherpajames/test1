"""
Service Extractor

Uses AI to extract and categorize services offered by a business.
"""

import os
import json
from typing import Dict, List, Optional
import anthropic


class ServiceExtractor:
    """
    Extracts services from website content using AI.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the service extractor.

        Args:
            api_key: Anthropic API key
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")

        if not self.api_key:
            raise ValueError(
                "Anthropic API key required. Set ANTHROPIC_API_KEY environment variable."
            )

        self.client = anthropic.Anthropic(api_key=self.api_key)

    def extract_services(
        self,
        website_content: Dict,
        industry: str
    ) -> List[Dict]:
        """
        Extract all services from website content.

        Args:
            website_content: Scraped website content
            industry: Industry type (hvac, plumbing, electrical, medspa)

        Returns:
            List of service dictionaries
        """
        print(f"Extracting services for {industry} business...")

        # Combine all text content
        content_text = self._combine_content(website_content)

        # Use AI to extract services
        services = self._extract_with_ai(content_text, industry)

        print(f"✓ Extracted {len(services)} services")

        return services

    def _combine_content(self, website_content: Dict) -> str:
        """Combine all relevant content for analysis"""

        text_parts = []

        # Homepage content
        if 'content' in website_content:
            home_content = website_content['content'].get('home', '')
            if home_content:
                text_parts.append(home_content)

            headlines = website_content['content'].get('headlines', [])
            if headlines:
                text_parts.append(' '.join(headlines))

        # About content
        if 'about_content' in website_content:
            text_parts.append(website_content['about_content'])

        # Service pages
        if 'service_pages' in website_content:
            for page in website_content['service_pages']:
                text_parts.append(page.get('content', ''))

        # Meta description
        if 'meta' in website_content:
            desc = website_content['meta'].get('description', '')
            if desc:
                text_parts.append(desc)

        combined = ' '.join(text_parts)

        # Limit length for API
        return combined[:8000]

    def _extract_with_ai(self, content: str, industry: str) -> List[Dict]:
        """Use Claude to extract services from content"""

        prompt = f"""You are analyzing a {industry} business website to extract their service offerings.

Website Content:
{content}

Extract ALL services this business offers. For each service:
1. **Name**: Standardized service name (e.g., "AC Repair" not "A/C Fixing")
2. **Category**: Service category (installation, repair, maintenance, emergency, consultation, etc.)
3. **Description**: Brief description of the service (1-2 sentences)
4. **Keywords**: Related search keywords (3-5 keywords)

INDUSTRY-SPECIFIC GUIDANCE:

For HVAC businesses, look for:
- AC/cooling services (repair, installation, maintenance)
- Heating services (furnace, boiler, heat pump)
- Indoor air quality (filtration, purification, humidifiers)
- Ductwork services
- Emergency services
- Maintenance plans

For Plumbing businesses, look for:
- Repair services (leaks, clogs, fixtures)
- Installation services (water heaters, fixtures, appliances)
- Drain cleaning
- Sewer services
- Water treatment
- Emergency services

For Electrical businesses, look for:
- Repairs and troubleshooting
- Installations (outlets, lighting, panels)
- Upgrades (panel upgrades, rewiring)
- Safety inspections
- Smart home integration
- Generator installation

For Med Spa businesses, look for:
- Injectable treatments (Botox, fillers)
- Skin treatments (facials, peels, microdermabrasion)
- Laser treatments (hair removal, skin resurfacing)
- Body treatments (contouring, cellulite reduction)
- Skincare products
- Consultation services

Return as JSON array:
[
  {{
    "name": "AC Repair",
    "category": "repair",
    "description": "Fast and reliable air conditioning repair services",
    "keywords": ["AC repair", "air conditioning repair", "cooling problems", "HVAC repair"]
  }}
]

Extract all services now:"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4000,
                messages=[{"role": "user", "content": prompt}]
            )

            content = response.content[0].text

            # Parse JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            services = json.loads(content.strip())

            # Validate and clean services
            cleaned_services = []
            for service in services:
                if service.get('name'):
                    cleaned_services.append({
                        'name': service.get('name', ''),
                        'category': service.get('category', 'general'),
                        'description': service.get('description', ''),
                        'keywords': service.get('keywords', [])
                    })

            return cleaned_services

        except Exception as e:
            print(f"Warning: AI extraction failed: {str(e)}")
            return []

    def categorize_services(self, services: List[Dict]) -> Dict[str, List[Dict]]:
        """Group services by category"""

        categorized = {}

        for service in services:
            category = service.get('category', 'general')

            if category not in categorized:
                categorized[category] = []

            categorized[category].append(service)

        return categorized

    def get_primary_services(
        self,
        services: List[Dict],
        max_count: int = 5
    ) -> List[Dict]:
        """
        Get primary/main services (typically installation and repair).

        Args:
            services: Full service list
            max_count: Maximum number of primary services

        Returns:
            List of primary services
        """
        # Prioritize certain categories
        priority_categories = ['installation', 'repair', 'maintenance']

        primary = []

        for category in priority_categories:
            for service in services:
                if service.get('category') == category and len(primary) < max_count:
                    primary.append(service)

        # Fill remaining slots with other services
        for service in services:
            if service not in primary and len(primary) < max_count:
                primary.append(service)

        return primary[:max_count]


def main():
    """Example usage"""

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("⚠️  ANTHROPIC_API_KEY not set.")
        return

    # Sample website content
    sample_content = {
        'content': {
            'home': 'Welcome to ABC Heating & Cooling. We provide AC repair, heating installation, '
                    'HVAC maintenance, duct cleaning, and 24/7 emergency service. Family owned for 20 years.',
            'headlines': [
                'Professional HVAC Services',
                'AC Repair & Installation',
                'Heating System Experts',
                'Indoor Air Quality Solutions'
            ]
        },
        'meta': {
            'description': 'ABC Heating offers AC repair, furnace installation, and HVAC maintenance '
                          'in Raleigh, NC. Same-day service available.'
        }
    }

    try:
        extractor = ServiceExtractor()

        print("Extracting services from sample content...\n")

        services = extractor.extract_services(sample_content, industry="hvac")

        print(f"\nExtracted {len(services)} services:")
        for service in services:
            print(f"\n- {service['name']} ({service['category']})")
            print(f"  {service['description']}")
            print(f"  Keywords: {', '.join(service['keywords'][:3])}")

        # Get primary services
        print("\n" + "="*60)
        print("Primary Services:")
        primary = extractor.get_primary_services(services, max_count=5)
        for service in primary:
            print(f"  • {service['name']}")

    except Exception as e:
        print(f"Error: {str(e)}")


if __name__ == "__main__":
    main()
