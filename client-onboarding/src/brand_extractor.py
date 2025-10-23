"""
Brand Asset Extractor

Extracts logos, colors, and fonts from websites and images.
"""

import re
import requests
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse
from io import BytesIO
from pathlib import Path
from collections import Counter


class BrandExtractor:
    """
    Extracts brand assets including logos, colors, and fonts.
    """

    def __init__(self, output_dir: Optional[str] = None):
        """
        Initialize the brand extractor.

        Args:
            output_dir: Directory to save extracted assets
        """
        if output_dir is None:
            output_dir = Path(__file__).parent.parent / "output" / "assets"
        else:
            output_dir = Path(output_dir)

        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def extract_brand_assets(
        self,
        website_data: Dict,
        client_id: str
    ) -> Dict:
        """
        Extract all brand assets from website data.

        Args:
            website_data: Scraped website data
            client_id: Unique client identifier

        Returns:
            Dictionary with extracted brand assets
        """
        print("Extracting brand assets...")

        assets = {
            'logo_url': None,
            'colors': {},
            'fonts': {},
            'client_id': client_id
        }

        # Extract logo
        logo_url = self._find_logo(website_data)
        if logo_url:
            assets['logo_url'] = logo_url
            # Optionally download logo
            logo_path = self._download_logo(logo_url, client_id)
            if logo_path:
                assets['logo_path'] = logo_path

        # Extract colors (requires image processing library)
        # For now, we'll extract from CSS or use placeholder
        assets['colors'] = self._extract_colors_from_website(website_data)

        # Extract fonts
        assets['fonts'] = self._extract_fonts(website_data)

        print("✓ Brand assets extracted")

        return assets

    def _find_logo(self, website_data: Dict) -> Optional[str]:
        """Find the logo image URL"""

        images = website_data.get('images', [])
        url = website_data.get('url', '')

        # Look for images with 'logo' in filename or URL
        for img_url in images:
            if 'logo' in img_url.lower():
                return img_url

        # Look for images in header area (first few images)
        if images:
            # Return first image as fallback (often the logo)
            return images[0]

        # Check for favicon
        if url:
            favicon_url = urljoin(url, '/favicon.ico')
            return favicon_url

        return None

    def _download_logo(self, logo_url: str, client_id: str) -> Optional[str]:
        """Download and save logo image"""

        try:
            response = requests.get(logo_url, timeout=10)
            response.raise_for_status()

            # Determine file extension
            content_type = response.headers.get('content-type', '')
            if 'png' in content_type:
                ext = 'png'
            elif 'jpeg' in content_type or 'jpg' in content_type:
                ext = 'jpg'
            elif 'svg' in content_type:
                ext = 'svg'
            else:
                ext = 'png'  # default

            # Save logo
            logo_path = self.output_dir / f"{client_id}_logo.{ext}"

            with open(logo_path, 'wb') as f:
                f.write(response.content)

            print(f"  ✓ Logo saved to {logo_path}")

            return str(logo_path)

        except Exception as e:
            print(f"  Warning: Failed to download logo: {str(e)}")
            return None

    def _extract_colors_from_website(self, website_data: Dict) -> Dict:
        """
        Extract brand colors from website.

        Note: This is a simplified version. Full implementation would:
        - Parse CSS files for color variables
        - Analyze logo image for dominant colors
        - Use computer vision libraries
        """

        colors = {
            'primary': None,
            'secondary': None,
            'accent': None,
            'text': '#333333',
            'background': '#FFFFFF'
        }

        # Try to extract from meta tags or structured data
        structured_data = website_data.get('structured_data', {})

        # Placeholder: In real implementation, would parse CSS or analyze images
        # For now, return common defaults

        return colors

    def _extract_fonts(self, website_data: Dict) -> Dict:
        """Extract font information from website"""

        fonts = {
            'primary': None,
            'heading': None,
            'body': None
        }

        # Check for Google Fonts in the URL (simplified)
        # Real implementation would parse HTML and CSS

        # Common defaults
        fonts['primary'] = 'Sans-serif'
        fonts['body'] = 'Arial, sans-serif'

        return fonts

    def extract_colors_from_css(self, css_text: str) -> List[str]:
        """Extract hex colors from CSS text"""

        # Find all hex colors
        hex_pattern = r'#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b'
        colors = re.findall(hex_pattern, css_text)

        # Count occurrences
        color_counts = Counter(colors)

        # Return most common colors
        return [color for color, count in color_counts.most_common(10)]

    def validate_brand_assets(self, assets: Dict) -> Dict:
        """
        Validate extracted brand assets.

        Args:
            assets: Extracted brand assets

        Returns:
            Validation result dictionary
        """
        issues = []
        warnings = []

        # Check logo
        if not assets.get('logo_url'):
            issues.append("No logo found")

        # Check colors
        colors = assets.get('colors', {})
        if not colors.get('primary'):
            warnings.append("Primary brand color not identified")

        # Check fonts
        fonts = assets.get('fonts', {})
        if not fonts.get('primary'):
            warnings.append("Primary font not identified")

        completeness = 100
        if issues:
            completeness -= len(issues) * 20
        if warnings:
            completeness -= len(warnings) * 10

        return {
            'valid': len(issues) == 0,
            'completeness': max(0, completeness),
            'issues': issues,
            'warnings': warnings
        }


def main():
    """Example usage"""

    # Sample website data
    sample_data = {
        'url': 'https://example.com',
        'business_name': 'ABC Heating & Cooling',
        'images': [
            'https://example.com/logo.png',
            'https://example.com/hero.jpg'
        ],
        'structured_data': {}
    }

    extractor = BrandExtractor()

    print("Extracting brand assets...\n")

    assets = extractor.extract_brand_assets(sample_data, 'abc-001')

    print("\nExtracted Assets:")
    print(f"Logo URL: {assets.get('logo_url', 'N/A')}")
    print(f"Colors: {assets.get('colors', {})}")
    print(f"Fonts: {assets.get('fonts', {})}")

    # Validate
    validation = extractor.validate_brand_assets(assets)
    print(f"\nValidation:")
    print(f"  Completeness: {validation['completeness']}%")
    if validation['issues']:
        print(f"  Issues: {validation['issues']}")
    if validation['warnings']:
        print(f"  Warnings: {validation['warnings']}")


if __name__ == "__main__":
    main()
