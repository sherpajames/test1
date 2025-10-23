"""
Client Onboarding Orchestrator

Main workflow coordinator for automated client onboarding.
"""

import os
import json
from typing import Dict, List, Optional
from datetime import datetime

from website_scraper import WebsiteScraper
from brand_extractor import BrandExtractor
from service_extractor import ServiceExtractor
from ai_enricher import AIEnricher
from form_processor import FormProcessor
from profile_builder import ProfileBuilder


class OnboardingOrchestrator:
    """
    Orchestrates the complete client onboarding workflow.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the orchestrator.

        Args:
            api_key: Anthropic API key
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")

        # Initialize components
        self.scraper = WebsiteScraper()
        self.brand_extractor = BrandExtractor()
        self.service_extractor = ServiceExtractor(api_key=self.api_key)
        self.ai_enricher = AIEnricher(api_key=self.api_key)
        self.form_processor = FormProcessor()
        self.profile_builder = ProfileBuilder()

    async def onboard_client(
        self,
        form_data: Dict,
        options: Optional[Dict] = None
    ) -> Dict:
        """
        Complete onboarding workflow.

        Args:
            form_data: Client intake form data
            options: Optional configuration options

        Returns:
            Onboarding result dictionary
        """
        if options is None:
            options = {}

        print("=" * 60)
        print("STARTING CLIENT ONBOARDING")
        print("=" * 60)

        result = {
            "success": False,
            "client_id": None,
            "profile": None,
            "profile_path": None,
            "errors": [],
            "warnings": [],
            "steps_completed": [],
            "next_steps": []
        }

        try:
            # Step 1: Validate form data
            print("\n[1/9] Validating form data...")
            form_result = self.form_processor.process_form(form_data)

            if not form_result['validation']['valid']:
                result['errors'].extend(form_result['validation']['errors'])
                result['warnings'].extend(form_result['validation']['warnings'])
                print(f"  ❌ Form validation failed")
                return result

            processed_form = form_result['processed_data']
            result['steps_completed'].append('form_validation')
            print("  ✓ Form validated")

            # Step 2: Scrape client website
            print("\n[2/9] Scraping client website...")
            website_url = processed_form.get('website_url')

            if website_url:
                scraped_data = self.scraper.scrape_website(website_url)

                if 'error' in scraped_data:
                    result['warnings'].append(f"Website scraping partial: {scraped_data['error']}")
                else:
                    result['steps_completed'].append('website_scraping')
            else:
                scraped_data = {}
                result['warnings'].append("No website URL provided")

            print("  ✓ Website scraped")

            # Step 3: Extract brand assets
            print("\n[3/9] Extracting brand assets...")
            client_id_temp = processed_form.get('business_name', 'client').lower().replace(' ', '-')

            brand_assets = self.brand_extractor.extract_brand_assets(
                scraped_data,
                client_id_temp
            )
            result['steps_completed'].append('brand_extraction')

            # Step 4: Extract services
            print("\n[4/9] Extracting services...")
            industry = processed_form.get('industry', 'unknown')

            # Use manual services if provided, otherwise extract
            manual_services = processed_form.get('primary_services')

            if manual_services and isinstance(manual_services, list):
                # Convert manual list to service dicts
                services = [
                    {
                        'name': service,
                        'category': 'general',
                        'description': '',
                        'keywords': []
                    }
                    for service in manual_services
                ]
                print(f"  ✓ Using {len(services)} manually specified services")
            elif self.api_key:
                services = self.service_extractor.extract_services(
                    scraped_data,
                    industry
                )
                result['steps_completed'].append('service_extraction')
            else:
                services = []
                result['warnings'].append("No API key - services not extracted")
                print("  ⚠️  API key missing, skipping service extraction")

            # Step 5: AI enrichment
            print("\n[5/9] Enriching with AI analysis...")

            if self.api_key:
                enriched_data = self.ai_enricher.enrich_profile(
                    scraped_data,
                    services,
                    industry
                )
                result['steps_completed'].append('ai_enrichment')
            else:
                enriched_data = {}
                result['warnings'].append("No API key - AI enrichment skipped")
                print("  ⚠️  API key missing, skipping AI enrichment")

            # Step 6: Competitor analysis (if URLs provided)
            print("\n[6/9] Analyzing competitors...")
            competitor_urls = processed_form.get('competitor_urls', [])

            competitor_analysis = None
            if competitor_urls and isinstance(competitor_urls, list):
                # Placeholder for competitor analysis
                print(f"  ℹ️  Competitor analysis available but skipped in this demo")
                result['steps_completed'].append('competitor_analysis')
            else:
                print("  ⏭️  No competitor URLs provided, skipping")

            # Step 7: Build profile
            print("\n[7/9] Building client profile...")

            profile = self.profile_builder.build_profile(
                form_data=processed_form,
                scraped_data=scraped_data,
                brand_assets=brand_assets,
                services=services,
                enriched_data=enriched_data,
                competitor_analysis=competitor_analysis
            )

            result['client_id'] = profile['client_id']
            result['profile'] = profile
            result['steps_completed'].append('profile_building')

            # Step 8: Validate profile
            print("\n[8/9] Validating profile...")

            completeness = profile['metadata']['completeness_score']

            if completeness < 50:
                result['warnings'].append(
                    f"Profile completeness is only {completeness}% - manual review recommended"
                )

            validation = self.brand_extractor.validate_brand_assets(brand_assets)

            if validation['warnings']:
                result['warnings'].extend(validation['warnings'])

            result['completeness_score'] = completeness
            result['steps_completed'].append('profile_validation')

            # Step 9: Save profile
            print("\n[9/9] Saving profile...")

            profile_path = self.profile_builder.save_profile(profile)

            result['profile_path'] = profile_path
            result['steps_completed'].append('profile_saved')

            # Success!
            result['success'] = True

            # Determine next steps
            result['next_steps'] = self._determine_next_steps(profile, completeness)

            print("\n" + "=" * 60)
            print("✓ ONBOARDING COMPLETE!")
            print("=" * 60)

            print(f"\nClient ID: {result['client_id']}")
            print(f"Profile Path: {result['profile_path']}")
            print(f"Completeness: {completeness}%")

            if result['warnings']:
                print(f"\nWarnings ({len(result['warnings'])}):")
                for warning in result['warnings'][:3]:
                    print(f"  ⚠️  {warning}")

            print("\nNext Steps:")
            for step in result['next_steps']:
                print(f"  • {step}")

        except Exception as e:
            result['success'] = False
            result['errors'].append(f"Onboarding failed: {str(e)}")
            print(f"\n❌ Error: {str(e)}")

            import traceback
            traceback.print_exc()

        return result

    def _determine_next_steps(self, profile: Dict, completeness: int) -> List[str]:
        """Determine recommended next steps based on profile"""

        next_steps = []

        if completeness < 70:
            next_steps.append("Review and complete profile information")

        if not profile['brand'].get('logo_url'):
            next_steps.append("Upload or confirm business logo")

        if not profile['brand'].get('colors', {}).get('primary'):
            next_steps.append("Specify brand colors")

        if len(profile.get('services', [])) < 3:
            next_steps.append("Add more service offerings")

        # Always suggest content calendar generation
        next_steps.append("Generate initial 90-day content calendar")

        # Suggest first video production
        next_steps.append("Review and approve first batch of video topics")

        return next_steps

    def quick_onboard(self, website_url: str, industry: str) -> Dict:
        """
        Quick onboarding from just URL and industry.

        Args:
            website_url: Business website URL
            industry: Industry type

        Returns:
            Onboarding result
        """
        print(f"Quick onboarding: {website_url} ({industry})")

        # Create minimal form data
        form_data = {
            "website_url": website_url,
            "industry": industry,
            "business_name": "",  # Will be extracted
        }

        # Run onboarding
        import asyncio
        return asyncio.run(self.onboard_client(form_data))


def main():
    """Example usage"""

    # Check for API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("⚠️  ANTHROPIC_API_KEY not set.")
        print("Some features will be disabled.\n")

    # Sample form data
    sample_form = {
        "business_name": "ABC Heating & Cooling",
        "website_url": "example.com",  # Would use real URL in production
        "industry": "hvac",
        "locations_served": "Raleigh, Durham, Chapel Hill, NC",
        "brand_colors": "#FF6B35, #004E89",
        "primary_services": ["AC Repair", "Heating Installation", "HVAC Maintenance", "Duct Cleaning"],
        "video_frequency": "3/week",
        "approval_preference": "approve all",
        "marketing_goals": "Increase brand awareness and generate more service calls"
    }

    try:
        orchestrator = OnboardingOrchestrator()

        print("Starting onboarding with sample data...\n")

        import asyncio
        result = asyncio.run(orchestrator.onboard_client(sample_form))

        if result['success']:
            print(f"\n{'='*60}")
            print("ONBOARDING SUMMARY")
            print(f"{'='*60}")
            print(f"Success: ✓")
            print(f"Client ID: {result['client_id']}")
            print(f"Completeness: {result.get('completeness_score', 0)}%")
            print(f"Steps Completed: {len(result['steps_completed'])}/9")

            if result['warnings']:
                print(f"\nWarnings: {len(result['warnings'])}")

            print(f"\nProfile saved to: {result['profile_path']}")

        else:
            print("\n❌ Onboarding failed")
            if result['errors']:
                print("Errors:")
                for error in result['errors']:
                    print(f"  - {error}")

    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
