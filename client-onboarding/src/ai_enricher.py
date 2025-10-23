"""
AI Data Enricher

Uses AI to enrich client data with brand voice analysis, USP extraction,
and target audience identification.
"""

import os
import json
from typing import Dict, List, Optional
import anthropic


class AIEnricher:
    """
    Enriches client data using AI analysis.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the AI enricher.

        Args:
            api_key: Anthropic API key
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")

        if not self.api_key:
            raise ValueError(
                "Anthropic API key required. Set ANTHROPIC_API_KEY environment variable."
            )

        self.client = anthropic.Anthropic(api_key=self.api_key)

    def enrich_profile(
        self,
        website_content: Dict,
        services: List[Dict],
        industry: str
    ) -> Dict:
        """
        Enrich client profile with AI-powered analysis.

        Args:
            website_content: Scraped website content
            services: Extracted services
            industry: Industry type

        Returns:
            Dictionary with enriched data
        """
        print("Enriching client profile with AI analysis...")

        enriched = {}

        # Analyze brand voice
        enriched['brand_voice'] = self.analyze_brand_voice(website_content)

        # Extract USPs
        enriched['usps'] = self.extract_usps(website_content, industry)

        # Identify target audience
        enriched['target_audience'] = self.identify_target_audience(
            website_content,
            services,
            industry
        )

        # Extract social proof elements
        enriched['social_proof'] = self.extract_social_proof(website_content)

        print("✓ Profile enrichment complete")

        return enriched

    def analyze_brand_voice(self, website_content: Dict) -> Dict:
        """
        Analyze brand voice and tone from website copy.

        Args:
            website_content: Website content dictionary

        Returns:
            Brand voice analysis
        """
        print("  Analyzing brand voice...")

        # Get text content
        content = website_content.get('content', {}).get('home', '')
        about = website_content.get('about_content', '')

        combined_text = f"{content} {about}"[:3000]

        if not combined_text.strip():
            return {
                'tone': 'professional',
                'personality_traits': ['reliable'],
                'language_style': 'professional'
            }

        prompt = f"""Analyze the brand voice and tone from this website content:

{combined_text}

Provide a brand voice analysis with:
1. **Tone**: Overall tone (e.g., "professional and friendly", "casual and approachable", "technical and authoritative")
2. **Personality Traits**: 3-5 personality traits that describe the brand (e.g., trustworthy, innovative, caring, expert, responsive)
3. **Language Style**: How they communicate (e.g., "conversational with technical accuracy", "formal and detailed", "simple and direct")
4. **Key Phrases**: 3-5 recurring phrases or unique expressions they use
5. **Emotional Appeal**: Primary emotions they appeal to (e.g., trust, urgency, aspiration, comfort)

Return as JSON:
{{
  "tone": "description",
  "personality_traits": ["trait1", "trait2", "trait3"],
  "language_style": "description",
  "key_phrases": ["phrase1", "phrase2"],
  "emotional_appeal": ["emotion1", "emotion2"]
}}"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1500,
                messages=[{"role": "user", "content": prompt}]
            )

            content = response.content[0].text

            # Parse JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            analysis = json.loads(content.strip())

            return analysis

        except Exception as e:
            print(f"    Warning: Brand voice analysis failed: {str(e)}")
            return {
                'tone': 'professional',
                'personality_traits': ['reliable', 'experienced'],
                'language_style': 'professional and clear'
            }

    def extract_usps(self, website_content: Dict, industry: str) -> Dict:
        """
        Extract unique selling propositions.

        Args:
            website_content: Website content
            industry: Industry type

        Returns:
            USP analysis
        """
        print("  Extracting USPs...")

        content = website_content.get('content', {}).get('home', '')
        about = website_content.get('about_content', '')

        combined_text = f"{content} {about}"[:3000]

        prompt = f"""Analyze this {industry} business website to extract their unique selling propositions (USPs).

Website Content:
{combined_text}

Extract:
1. **Main USPs**: 3-5 primary unique selling propositions or differentiators
2. **Value Propositions**: What specific value do they provide?
3. **Competitive Advantages**: What makes them different from competitors?
4. **Credentials**: Certifications, years in business, awards, affiliations
5. **Guarantees**: Any guarantees or warranties mentioned

Return as JSON:
{{
  "main_usps": ["USP 1", "USP 2"],
  "value_propositions": ["value 1", "value 2"],
  "competitive_advantages": ["advantage 1"],
  "credentials": ["credential 1"],
  "guarantees": ["guarantee 1"]
}}"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1500,
                messages=[{"role": "user", "content": prompt}]
            )

            content = response.content[0].text

            # Parse JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            usps = json.loads(content.strip())

            return usps

        except Exception as e:
            print(f"    Warning: USP extraction failed: {str(e)}")
            return {
                'main_usps': ['Professional service', 'Experienced team'],
                'value_propositions': ['Quality workmanship'],
                'competitive_advantages': []
            }

    def identify_target_audience(
        self,
        website_content: Dict,
        services: List[Dict],
        industry: str
    ) -> Dict:
        """
        Identify target audience based on content and services.

        Args:
            website_content: Website content
            services: Service list
            industry: Industry type

        Returns:
            Target audience analysis
        """
        print("  Identifying target audience...")

        content = website_content.get('content', {}).get('home', '')
        service_names = [s.get('name', '') for s in services[:10]]

        prompt = f"""Analyze this {industry} business to identify their target audience.

Website Content:
{content[:2000]}

Services Offered:
{', '.join(service_names)}

Determine:
1. **Primary Audience**: Who is their main target customer?
2. **Demographics**: Age range, income level, homeowner vs renter, etc.
3. **Business Type**: Residential, commercial, or both?
4. **Customer Needs**: What problems are they trying to solve?
5. **Customer Values**: What do their customers care about most?

Return as JSON:
{{
  "primary_audience": "description",
  "demographics": {{
    "age_range": "range",
    "customer_type": "homeowners/businesses/both",
    "income_level": "description"
  }},
  "business_focus": "residential/commercial/both",
  "customer_needs": ["need 1", "need 2"],
  "customer_values": ["value 1", "value 2"]
}}"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1200,
                messages=[{"role": "user", "content": prompt}]
            )

            content = response.content[0].text

            # Parse JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            audience = json.loads(content.strip())

            return audience

        except Exception as e:
            print(f"    Warning: Audience identification failed: {str(e)}")
            return {
                'primary_audience': 'homeowners',
                'demographics': {'age_range': '30-65', 'customer_type': 'homeowners'},
                'business_focus': 'residential'
            }

    def extract_social_proof(self, website_content: Dict) -> Dict:
        """
        Extract social proof elements.

        Args:
            website_content: Website content

        Returns:
            Social proof analysis
        """
        content = website_content.get('content', {}).get('home', '')

        # Look for common social proof indicators
        social_proof = {
            'years_in_business': None,
            'customer_count': None,
            'review_rating': None,
            'certifications': [],
            'awards': []
        }

        # Simple pattern matching for years in business
        import re

        years_pattern = r'(\d{1,2})\+?\s*years?\s*(in business|of experience|serving)'
        years_match = re.search(years_pattern, content, re.IGNORECASE)
        if years_match:
            social_proof['years_in_business'] = years_match.group(1)

        # Look for customer/project counts
        customers_pattern = r'(\d{1,3},?\d{3})\+?\s*(customers?|clients?|projects?|homes?)'
        customers_match = re.search(customers_pattern, content, re.IGNORECASE)
        if customers_match:
            social_proof['customer_count'] = customers_match.group(1)

        return social_proof


def main():
    """Example usage"""

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("⚠️  ANTHROPIC_API_KEY not set.")
        return

    # Sample data
    sample_content = {
        'content': {
            'home': 'Welcome to ABC Heating & Cooling. We are a family-owned business with over 20 years '
                    'of experience serving the Raleigh area. Our certified technicians provide same-day service '
                    'and we guarantee 100% satisfaction. We care about keeping your family comfortable year-round.'
        },
        'about_content': 'Founded in 2003, ABC Heating has been the trusted HVAC provider for thousands of '
                        'Triangle-area homeowners. Our team is certified, background-checked, and dedicated to '
                        'providing honest, reliable service.'
    }

    sample_services = [
        {'name': 'AC Repair', 'category': 'repair'},
        {'name': 'Heating Installation', 'category': 'installation'},
        {'name': 'HVAC Maintenance', 'category': 'maintenance'}
    ]

    try:
        enricher = AIEnricher()

        print("Enriching profile with AI analysis...\n")

        enriched = enricher.enrich_profile(
            website_content=sample_content,
            services=sample_services,
            industry="hvac"
        )

        print("\n" + "="*60)
        print("ENRICHED PROFILE")
        print("="*60)

        print("\nBrand Voice:")
        voice = enriched.get('brand_voice', {})
        print(f"  Tone: {voice.get('tone', 'N/A')}")
        print(f"  Traits: {', '.join(voice.get('personality_traits', []))}")
        print(f"  Style: {voice.get('language_style', 'N/A')}")

        print("\nUSPs:")
        usps = enriched.get('usps', {})
        for usp in usps.get('main_usps', []):
            print(f"  • {usp}")

        print("\nTarget Audience:")
        audience = enriched.get('target_audience', {})
        print(f"  Primary: {audience.get('primary_audience', 'N/A')}")
        print(f"  Demographics: {audience.get('demographics', {})}")

        print("\nSocial Proof:")
        proof = enriched.get('social_proof', {})
        if proof.get('years_in_business'):
            print(f"  Years in Business: {proof['years_in_business']}")

    except Exception as e:
        print(f"Error: {str(e)}")


if __name__ == "__main__":
    main()
