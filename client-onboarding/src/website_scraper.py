"""
Website Scraper

Extracts business information, content, and assets from client websites.
"""

import re
import requests
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import time


class WebsiteScraper:
    """
    Scrapes client websites to extract business information.
    """

    def __init__(self, timeout: int = 10, max_pages: int = 10):
        """
        Initialize the website scraper.

        Args:
            timeout: Request timeout in seconds
            max_pages: Maximum number of pages to scrape
        """
        self.timeout = timeout
        self.max_pages = max_pages
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def scrape_website(self, url: str) -> Dict:
        """
        Scrape a website and extract all relevant data.

        Args:
            url: Website URL to scrape

        Returns:
            Dictionary with extracted website data
        """
        if not url.startswith('http'):
            url = 'https://' + url

        print(f"Scraping {url}...")

        try:
            # Fetch homepage
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract data
            data = {
                'url': url,
                'business_name': self._extract_business_name(soup, url),
                'content': self._extract_content(soup),
                'contact': self._extract_contact_info(soup),
                'images': self._extract_images(soup, url),
                'meta': self._extract_meta_data(soup),
                'links': self._extract_internal_links(soup, url),
                'social_media': self._extract_social_links(soup),
                'structured_data': self._extract_structured_data(soup)
            }

            # Try to get service pages
            service_links = self._find_service_pages(data['links'])
            if service_links:
                data['service_pages'] = self._scrape_service_pages(service_links[:5])

            # Try to get about page
            about_link = self._find_about_page(data['links'])
            if about_link:
                data['about_content'] = self._scrape_about_page(about_link)

            print(f"✓ Successfully scraped {url}")

            return data

        except requests.RequestException as e:
            print(f"❌ Error scraping {url}: {str(e)}")
            return {
                'url': url,
                'error': str(e),
                'business_name': self._extract_domain_name(url)
            }

    def _extract_business_name(self, soup: BeautifulSoup, url: str) -> str:
        """Extract business name from page"""

        # Try title tag
        title = soup.find('title')
        if title:
            # Clean up title (remove common suffixes)
            name = title.text.strip()
            name = re.sub(r'\s*[-|]\s*(Home|Official Site|Welcome).*$', '', name, flags=re.IGNORECASE)
            if name:
                return name

        # Try h1 tag
        h1 = soup.find('h1')
        if h1:
            return h1.text.strip()

        # Try logo alt text
        logo = soup.find('img', {'class': re.compile(r'logo', re.I)})
        if logo and logo.get('alt'):
            return logo['alt'].strip()

        # Fallback to domain name
        return self._extract_domain_name(url)

    def _extract_domain_name(self, url: str) -> str:
        """Extract clean domain name from URL"""
        domain = urlparse(url).netloc
        domain = domain.replace('www.', '')
        domain = domain.split('.')[0]
        return domain.title()

    def _extract_content(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract main content from page"""

        content = {}

        # Get homepage content
        main_content = soup.find('main') or soup.find('body')
        if main_content:
            # Remove script and style elements
            for script in main_content(['script', 'style', 'nav', 'footer', 'header']):
                script.decompose()

            text = main_content.get_text(separator=' ', strip=True)
            # Clean up whitespace
            text = re.sub(r'\s+', ' ', text)
            content['home'] = text[:2000]  # First 2000 chars

        # Extract headlines
        headlines = []
        for h_tag in soup.find_all(['h1', 'h2', 'h3']):
            headlines.append(h_tag.text.strip())

        content['headlines'] = headlines[:20]

        return content

    def _extract_contact_info(self, soup: BeautifulSoup) -> Dict:
        """Extract contact information"""

        contact = {}

        # Full page text for pattern matching
        page_text = soup.get_text()

        # Extract phone number
        phone_pattern = r'(\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})'
        phone_match = re.search(phone_pattern, page_text)
        if phone_match:
            contact['phone'] = phone_match.group(1)

        # Extract email
        email_pattern = r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
        email_match = re.search(email_pattern, page_text)
        if email_match:
            # Filter out common non-contact emails
            email = email_match.group(1)
            if not any(x in email.lower() for x in ['example.com', 'sentry', 'google', 'facebook']):
                contact['email'] = email

        # Extract address (simplified)
        address_pattern = r'(\d+\s+[\w\s]+,\s*[A-Z]{2}\s+\d{5})'
        address_match = re.search(address_pattern, page_text)
        if address_match:
            contact['address'] = address_match.group(1)

        return contact

    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract image URLs"""

        images = []

        for img in soup.find_all('img'):
            src = img.get('src') or img.get('data-src')
            if src:
                # Convert to absolute URL
                absolute_url = urljoin(base_url, src)
                images.append(absolute_url)

        return images[:50]  # Limit to 50 images

    def _extract_meta_data(self, soup: BeautifulSoup) -> Dict:
        """Extract meta tags"""

        meta = {}

        # Title
        title = soup.find('title')
        if title:
            meta['title'] = title.text.strip()

        # Meta description
        desc = soup.find('meta', attrs={'name': 'description'})
        if desc:
            meta['description'] = desc.get('content', '')

        # Meta keywords
        keywords = soup.find('meta', attrs={'name': 'keywords'})
        if keywords:
            meta['keywords'] = keywords.get('content', '')

        # OG tags
        og_title = soup.find('meta', property='og:title')
        if og_title:
            meta['og_title'] = og_title.get('content', '')

        og_desc = soup.find('meta', property='og:description')
        if og_desc:
            meta['og_description'] = og_desc.get('content', '')

        return meta

    def _extract_internal_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract internal links"""

        links = []
        domain = urlparse(base_url).netloc

        for a in soup.find_all('a', href=True):
            href = a['href']
            absolute_url = urljoin(base_url, href)

            # Only include internal links
            if urlparse(absolute_url).netloc == domain:
                links.append(absolute_url)

        # Remove duplicates
        return list(set(links))[:self.max_pages]

    def _extract_social_links(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract social media links"""

        social = {}

        social_patterns = {
            'facebook': r'facebook\.com/[^/\s"\']+',
            'instagram': r'instagram\.com/[^/\s"\']+',
            'twitter': r'twitter\.com/[^/\s"\']+',
            'linkedin': r'linkedin\.com/(company|in)/[^/\s"\']+',
            'youtube': r'youtube\.com/(c|channel|user)/[^/\s"\']+'
        }

        page_html = str(soup)

        for platform, pattern in social_patterns.items():
            match = re.search(pattern, page_html, re.IGNORECASE)
            if match:
                social[platform] = 'https://' + match.group(0)

        return social

    def _extract_structured_data(self, soup: BeautifulSoup) -> Dict:
        """Extract schema.org structured data"""

        structured_data = {}

        # Look for JSON-LD
        scripts = soup.find_all('script', type='application/ld+json')

        for script in scripts:
            try:
                import json
                data = json.loads(script.string)

                if isinstance(data, dict):
                    # Extract organization info
                    if data.get('@type') in ['Organization', 'LocalBusiness']:
                        structured_data['name'] = data.get('name', '')
                        structured_data['address'] = data.get('address', {})
                        structured_data['phone'] = data.get('telephone', '')
                        structured_data['email'] = data.get('email', '')

            except:
                continue

        return structured_data

    def _find_service_pages(self, links: List[str]) -> List[str]:
        """Find links that likely contain service information"""

        service_keywords = ['service', 'services', 'treatment', 'offerings', 'solutions', 'what-we-do']

        service_links = []
        for link in links:
            link_lower = link.lower()
            if any(keyword in link_lower for keyword in service_keywords):
                service_links.append(link)

        return service_links

    def _find_about_page(self, links: List[str]) -> Optional[str]:
        """Find the about page"""

        about_keywords = ['about', 'about-us', 'our-story', 'who-we-are']

        for link in links:
            link_lower = link.lower()
            if any(keyword in link_lower for keyword in about_keywords):
                return link

        return None

    def _scrape_service_pages(self, service_links: List[str]) -> List[Dict]:
        """Scrape service pages"""

        services = []

        for link in service_links[:5]:  # Limit to 5 pages
            try:
                time.sleep(1)  # Be respectful
                response = self.session.get(link, timeout=self.timeout)
                soup = BeautifulSoup(response.content, 'html.parser')

                # Extract main content
                main = soup.find('main') or soup.find('body')
                if main:
                    text = main.get_text(separator=' ', strip=True)
                    text = re.sub(r'\s+', ' ', text)

                    services.append({
                        'url': link,
                        'content': text[:1000]
                    })

            except:
                continue

        return services

    def _scrape_about_page(self, about_link: str) -> str:
        """Scrape about page content"""

        try:
            time.sleep(1)
            response = self.session.get(about_link, timeout=self.timeout)
            soup = BeautifulSoup(response.content, 'html.parser')

            main = soup.find('main') or soup.find('body')
            if main:
                # Remove nav, footer, etc
                for tag in main(['nav', 'footer', 'header', 'script', 'style']):
                    tag.decompose()

                text = main.get_text(separator=' ', strip=True)
                text = re.sub(r'\s+', ' ', text)
                return text[:2000]

        except:
            pass

        return ""


def main():
    """Example usage"""

    scraper = WebsiteScraper()

    # Example: Scrape a website
    test_url = "https://example.com"  # Replace with actual URL

    print(f"Scraping {test_url}...\n")

    data = scraper.scrape_website(test_url)

    print("\nExtracted Data:")
    print(f"Business Name: {data.get('business_name', 'N/A')}")
    print(f"Contact Email: {data.get('contact', {}).get('email', 'N/A')}")
    print(f"Contact Phone: {data.get('contact', {}).get('phone', 'N/A')}")
    print(f"Images found: {len(data.get('images', []))}")
    print(f"Internal links: {len(data.get('links', []))}")
    print(f"Social media: {data.get('social_media', {})}")

    if data.get('meta'):
        print(f"\nMeta Description: {data['meta'].get('description', 'N/A')[:100]}...")


if __name__ == "__main__":
    main()
