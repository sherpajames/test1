"""
Client Profile Builder

Combines all data sources into a unified client profile.
"""

import json
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path
import uuid


class ProfileBuilder:
    """
    Builds comprehensive client profiles from multiple data sources.
    """

    def __init__(self, output_dir: Optional[str] = None):
        """
        Initialize the profile builder.

        Args:
            output_dir: Directory to save profiles
        """
        if output_dir is None:
            output_dir = Path(__file__).parent.parent / "output" / "profiles"
        else:
            output_dir = Path(output_dir)

        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def build_profile(
        self,
        form_data: Dict,
        scraped_data: Dict,
        brand_assets: Dict,
        services: List[Dict],
        enriched_data: Dict,
        competitor_analysis: Optional[Dict] = None
    ) -> Dict:
        """
        Build complete client profile from all data sources.

        Args:
            form_data: Processed form data
            scraped_data: Website scraping results
            brand_assets: Extracted brand assets
            services: Service list
            enriched_data: AI-enriched data
            competitor_analysis: Optional competitor analysis

        Returns:
            Complete client profile dictionary
        """
        print("Building client profile...")

        # Generate unique client ID
        client_id = self._generate_client_id(form_data.get('business_name', 'client'))

        # Build profile structure
        profile = {
            "client_id": client_id,
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),

            # Business Information
            "business_info": self._build_business_info(form_data, scraped_data),

            # Brand
            "brand": self._build_brand_section(form_data, brand_assets, enriched_data),

            # Services
            "services": services,

            # Positioning & Marketing
            "positioning": self._build_positioning(enriched_data, competitor_analysis),

            # Content Preferences
            "content_preferences": self._build_content_preferences(form_data),

            # Metadata
            "metadata": {
                "data_sources": {
                    "form_submitted": bool(form_data),
                    "website_scraped": bool(scraped_data),
                    "ai_enriched": bool(enriched_data)
                },
                "completeness_score": 0  # Will be calculated
            }
        }

        # Calculate completeness
        profile['metadata']['completeness_score'] = self._calculate_completeness(profile)

        print(f"✓ Profile built for {profile['business_info']['name']} ({client_id})")
        print(f"  Completeness: {profile['metadata']['completeness_score']}%")

        return profile

    def _generate_client_id(self, business_name: str) -> str:
        """Generate a unique client ID"""

        # Create slug from business name
        slug = business_name.lower()
        slug = slug.replace('&', 'and')
        slug = ''.join(c for c in slug if c.isalnum() or c in ' -')
        slug = slug.replace(' ', '-')
        slug = slug[:20]  # Limit length

        # Add unique suffix
        suffix = str(uuid.uuid4())[:8]

        return f"{slug}-{suffix}"

    def _build_business_info(self, form_data: Dict, scraped_data: Dict) -> Dict:
        """Build business information section"""

        # Prefer form data, fall back to scraped data
        business_info = {
            "name": form_data.get('business_name') or scraped_data.get('business_name', ''),
            "industry": form_data.get('industry', 'unknown'),
            "website": form_data.get('website_url') or scraped_data.get('url', ''),
            "location": form_data.get('locations_served', ''),
            "service_radius": form_data.get('service_area_radius'),
            "contact": {}
        }

        # Extract contact from scraped data
        if scraped_data.get('contact'):
            contact = scraped_data['contact']
            business_info['contact'] = {
                "phone": contact.get('phone', ''),
                "email": contact.get('email', ''),
                "address": contact.get('address', '')
            }

        # Add social media
        if scraped_data.get('social_media'):
            business_info['social_media'] = scraped_data['social_media']

        return business_info

    def _build_brand_section(
        self,
        form_data: Dict,
        brand_assets: Dict,
        enriched_data: Dict
    ) -> Dict:
        """Build brand section"""

        brand = {
            "logo_url": brand_assets.get('logo_url'),
            "logo_path": brand_assets.get('logo_path'),
            "colors": {},
            "fonts": {},
            "voice": {}
        }

        # Colors (prefer form data, fall back to extracted)
        form_colors = form_data.get('brand_colors')
        if form_colors:
            # Parse colors from form (e.g., "#FF6B35, #004E89")
            if isinstance(form_colors, str):
                color_list = [c.strip() for c in form_colors.split(',')]
                if len(color_list) >= 1:
                    brand['colors']['primary'] = color_list[0]
                if len(color_list) >= 2:
                    brand['colors']['secondary'] = color_list[1]
        else:
            brand['colors'] = brand_assets.get('colors', {})

        # Fonts
        brand['fonts'] = brand_assets.get('fonts', {})

        # Brand voice (from AI enrichment)
        if enriched_data.get('brand_voice'):
            voice = enriched_data['brand_voice']
            brand['voice'] = {
                "tone": voice.get('tone', ''),
                "personality": voice.get('personality_traits', []),
                "language_style": voice.get('language_style', ''),
                "key_phrases": voice.get('key_phrases', [])
            }

            # Add target audience from enrichment
            if enriched_data.get('target_audience'):
                audience = enriched_data['target_audience']
                brand['target_audience'] = audience.get('primary_audience', '')
                brand['target_demographics'] = audience.get('demographics', {})

        return brand

    def _build_positioning(
        self,
        enriched_data: Dict,
        competitor_analysis: Optional[Dict]
    ) -> Dict:
        """Build positioning section"""

        positioning = {
            "usps": [],
            "differentiators": [],
            "social_proof": {},
            "competitive_insights": {}
        }

        # USPs from AI enrichment
        if enriched_data.get('usps'):
            usps_data = enriched_data['usps']
            positioning['usps'] = usps_data.get('main_usps', [])
            positioning['differentiators'] = usps_data.get('competitive_advantages', [])

            # Add credentials
            credentials = usps_data.get('credentials', [])
            guarantees = usps_data.get('guarantees', [])

            positioning['credentials'] = credentials
            positioning['guarantees'] = guarantees

        # Social proof
        if enriched_data.get('social_proof'):
            positioning['social_proof'] = enriched_data['social_proof']

        # Competitive insights
        if competitor_analysis:
            positioning['competitive_insights'] = {
                "service_gaps": competitor_analysis.get('content_gaps', {}).get('missing_from_client', []),
                "service_advantages": competitor_analysis.get('content_gaps', {}).get('unique_to_client', []),
                "content_opportunities": []
            }

        return positioning

    def _build_content_preferences(self, form_data: Dict) -> Dict:
        """Build content preferences section"""

        return {
            "video_frequency": form_data.get('video_frequency', '3/week'),
            "approval_required": form_data.get('approval_preference') != 'auto-publish low-risk',
            "approval_preference": form_data.get('approval_preference', 'approve all'),
            "marketing_goals": form_data.get('marketing_goals', ''),
            "current_marketing": form_data.get('current_marketing', [])
        }

    def _calculate_completeness(self, profile: Dict) -> int:
        """Calculate profile completeness score"""

        score = 0
        max_score = 100

        # Business info (30 points)
        if profile['business_info'].get('name'):
            score += 10
        if profile['business_info'].get('website'):
            score += 5
        if profile['business_info'].get('contact', {}).get('phone'):
            score += 5
        if profile['business_info'].get('contact', {}).get('email'):
            score += 5
        if profile['business_info'].get('location'):
            score += 5

        # Brand (25 points)
        if profile['brand'].get('logo_url'):
            score += 10
        if profile['brand'].get('colors', {}).get('primary'):
            score += 5
        if profile['brand'].get('voice', {}).get('tone'):
            score += 10

        # Services (20 points)
        if len(profile.get('services', [])) > 0:
            score += 10
        if len(profile.get('services', [])) >= 3:
            score += 10

        # Positioning (15 points)
        if profile['positioning'].get('usps'):
            score += 10
        if profile['positioning'].get('social_proof'):
            score += 5

        # Content preferences (10 points)
        if profile['content_preferences'].get('video_frequency'):
            score += 5
        if profile['content_preferences'].get('approval_preference'):
            score += 5

        return min(score, max_score)

    def save_profile(self, profile: Dict, filename: Optional[str] = None) -> str:
        """
        Save profile to JSON file.

        Args:
            profile: Profile dictionary
            filename: Optional filename (defaults to client_id.json)

        Returns:
            Path to saved file
        """
        if filename is None:
            filename = f"{profile['client_id']}.json"

        filepath = self.output_dir / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(profile, f, indent=2, default=str)

        print(f"✓ Profile saved to {filepath}")

        return str(filepath)

    def load_profile(self, client_id: str) -> Dict:
        """Load a profile from file"""

        filepath = self.output_dir / f"{client_id}.json"

        if not filepath.exists():
            raise FileNotFoundError(f"Profile not found: {client_id}")

        with open(filepath, 'r', encoding='utf-8') as f:
            profile = json.load(f)

        return profile

    def update_profile(self, client_id: str, updates: Dict) -> Dict:
        """Update an existing profile"""

        # Load existing profile
        profile = self.load_profile(client_id)

        # Update fields
        for key, value in updates.items():
            if key in profile:
                if isinstance(profile[key], dict) and isinstance(value, dict):
                    profile[key].update(value)
                else:
                    profile[key] = value

        # Update timestamp
        profile['last_updated'] = datetime.now().isoformat()

        # Recalculate completeness
        profile['metadata']['completeness_score'] = self._calculate_completeness(profile)

        # Save
        self.save_profile(profile)

        return profile


def main():
    """Example usage"""

    # Sample data
    sample_form = {
        "business_name": "ABC Heating & Cooling",
        "website_url": "https://abchvac.com",
        "industry": "hvac",
        "locations_served": "Raleigh, NC",
        "brand_colors": "#FF6B35, #004E89",
        "video_frequency": "3/week"
    }

    sample_scraped = {
        "url": "https://abchvac.com",
        "business_name": "ABC Heating & Cooling",
        "contact": {
            "phone": "(919) 555-1234",
            "email": "info@abchvac.com"
        }
    }

    sample_brand = {
        "logo_url": "https://abchvac.com/logo.png",
        "colors": {"primary": "#FF6B35"},
        "fonts": {"primary": "Open Sans"}
    }

    sample_services = [
        {"name": "AC Repair", "category": "repair"},
        {"name": "Heating Installation", "category": "installation"}
    ]

    sample_enriched = {
        "brand_voice": {
            "tone": "professional and friendly",
            "personality_traits": ["trustworthy", "experienced"],
            "language_style": "conversational"
        },
        "usps": {
            "main_usps": ["Same-day service", "20+ years experience"],
            "competitive_advantages": ["Family-owned"]
        }
    }

    builder = ProfileBuilder()

    print("Building sample profile...\n")

    profile = builder.build_profile(
        form_data=sample_form,
        scraped_data=sample_scraped,
        brand_assets=sample_brand,
        services=sample_services,
        enriched_data=sample_enriched
    )

    print(f"\nProfile Summary:")
    print(f"  Client ID: {profile['client_id']}")
    print(f"  Business: {profile['business_info']['name']}")
    print(f"  Services: {len(profile['services'])}")
    print(f"  USPs: {len(profile['positioning']['usps'])}")
    print(f"  Completeness: {profile['metadata']['completeness_score']}%")

    # Save profile
    filepath = builder.save_profile(profile)
    print(f"\n✓ Profile saved to: {filepath}")


if __name__ == "__main__":
    main()
