#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web Scraper for Vietnamese Business Directory (trangvangvietnam.com)
Crawls business information including name, website, phone, and email.
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re
from urllib.parse import urljoin, urlparse
import logging
from typing import List, Dict, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BusinessScraper:
    """Scraper for Vietnamese business directory website."""

    def __init__(self, delay: float = 2.0):
        """
        Initialize the scraper.

        Args:
            delay: Delay between requests in seconds (default: 2.0)
        """
        self.delay = delay
        self.session = requests.Session()

        # Set headers to mimic a real browser
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        })

    def fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """
        Fetch a page and return BeautifulSoup object.

        Args:
            url: URL to fetch

        Returns:
            BeautifulSoup object or None if failed
        """
        try:
            logger.info(f"Fetching: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()

            # Add delay to be respectful to the server
            time.sleep(self.delay)

            return BeautifulSoup(response.content, 'html.parser')

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            return None

    def extract_business_info(self, business_element) -> Dict[str, str]:
        """
        Extract business information from a business listing element.

        Args:
            business_element: BeautifulSoup element containing business info

        Returns:
            Dictionary with business information
        """
        business = {
            'Tên doanh nghiệp': '',
            'Website': '',
            'Số điện thoại': '',
            'Email': ''
        }

        try:
            # Extract company name
            name_elem = business_element.find(['h3', 'h2', 'h4'], class_=re.compile(r'(name|title|company)', re.I))
            if not name_elem:
                name_elem = business_element.find('a', class_=re.compile(r'(name|title)', re.I))
            if name_elem:
                business['Tên doanh nghiệp'] = name_elem.get_text(strip=True)

            # Extract website
            website_elem = business_element.find('a', href=re.compile(r'http'))
            if website_elem and 'href' in website_elem.attrs:
                href = website_elem['href']
                if 'trangvangvietnam.com' not in href:
                    business['Website'] = href

            # Look for website in text
            if not business['Website']:
                text = business_element.get_text()
                website_match = re.search(r'(https?://[^\s]+|www\.[^\s]+)', text)
                if website_match:
                    business['Website'] = website_match.group(1)

            # Extract phone number
            phone_elem = business_element.find(text=re.compile(r'(\+84|0)[0-9\s\-\.]{8,}'))
            if phone_elem:
                phone_text = str(phone_elem)
                phone_match = re.search(r'(\+84|0)[0-9\s\-\.]{8,}', phone_text)
                if phone_match:
                    business['Số điện thoại'] = phone_match.group(0).strip()

            # Also look for phone in specific elements
            if not business['Số điện thoại']:
                phone_elem = business_element.find(['span', 'div', 'p'], class_=re.compile(r'(phone|tel)', re.I))
                if phone_elem:
                    phone_text = phone_elem.get_text(strip=True)
                    phone_match = re.search(r'(\+84|0)[0-9\s\-\.]{8,}', phone_text)
                    if phone_match:
                        business['Số điện thoại'] = phone_match.group(0).strip()

            # Extract email
            email_elem = business_element.find(text=re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'))
            if email_elem:
                email_text = str(email_elem)
                email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', email_text)
                if email_match:
                    business['Email'] = email_match.group(0).strip()

            # Also look for email in mailto links
            if not business['Email']:
                mailto_elem = business_element.find('a', href=re.compile(r'mailto:', re.I))
                if mailto_elem and 'href' in mailto_elem.attrs:
                    email = mailto_elem['href'].replace('mailto:', '').strip()
                    business['Email'] = email

        except Exception as e:
            logger.error(f"Error extracting business info: {e}")

        return business

    def get_pagination_urls(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """
        Extract pagination URLs from the page.

        Args:
            soup: BeautifulSoup object of the current page
            base_url: Base URL for resolving relative URLs

        Returns:
            List of pagination URLs
        """
        urls = []

        try:
            # Look for pagination elements
            pagination = soup.find(['div', 'ul', 'nav'], class_=re.compile(r'(pag|page)', re.I))

            if pagination:
                links = pagination.find_all('a', href=True)
                for link in links:
                    url = urljoin(base_url, link['href'])
                    if url not in urls and base_url.split('?')[0] in url:
                        urls.append(url)

            # Also look for page number links
            page_links = soup.find_all('a', href=re.compile(r'(page=|/page/)', re.I))
            for link in page_links:
                url = urljoin(base_url, link['href'])
                if url not in urls:
                    urls.append(url)

        except Exception as e:
            logger.error(f"Error extracting pagination: {e}")

        return urls

    def scrape_page(self, url: str) -> List[Dict[str, str]]:
        """
        Scrape business listings from a single page.

        Args:
            url: URL of the page to scrape

        Returns:
            List of business dictionaries
        """
        businesses = []
        soup = self.fetch_page(url)

        if not soup:
            return businesses

        # Try different selectors to find business listings
        selectors = [
            {'class': re.compile(r'(business|company|listing|item)', re.I)},
            {'class': re.compile(r'result', re.I)},
            {'class': re.compile(r'entry', re.I)},
        ]

        business_elements = []
        for selector in selectors:
            elements = soup.find_all(['div', 'article', 'li'], **selector)
            if elements:
                business_elements = elements
                logger.info(f"Found {len(elements)} business elements using selector: {selector}")
                break

        # If no specific business elements found, try finding all divs with certain patterns
        if not business_elements:
            all_divs = soup.find_all('div')
            # Filter divs that likely contain business info
            for div in all_divs:
                text = div.get_text()
                # Check if div contains phone or email patterns
                if re.search(r'(\+84|0)[0-9\s\-\.]{8,}', text) or re.search(r'@', text):
                    business_elements.append(div)

        logger.info(f"Processing {len(business_elements)} potential business listings")

        # Extract information from each business element
        for element in business_elements:
            business = self.extract_business_info(element)

            # Only add if we have at least a name
            if business['Tên doanh nghiệp']:
                businesses.append(business)
                logger.debug(f"Extracted: {business['Tên doanh nghiệp']}")

        return businesses

    def scrape_category(self, start_url: str, max_pages: Optional[int] = None) -> List[Dict[str, str]]:
        """
        Scrape all businesses from a category, handling pagination.

        Args:
            start_url: Starting URL of the category
            max_pages: Maximum number of pages to scrape (None for all)

        Returns:
            List of all business dictionaries
        """
        all_businesses = []
        visited_urls = set()
        urls_to_visit = [start_url]

        page_count = 0

        while urls_to_visit and (max_pages is None or page_count < max_pages):
            url = urls_to_visit.pop(0)

            if url in visited_urls:
                continue

            visited_urls.add(url)
            page_count += 1

            logger.info(f"Scraping page {page_count}: {url}")

            # Scrape current page
            businesses = self.scrape_page(url)
            all_businesses.extend(businesses)

            logger.info(f"Found {len(businesses)} businesses on this page. Total so far: {len(all_businesses)}")

            # Get pagination URLs if we haven't reached max pages
            if max_pages is None or page_count < max_pages:
                soup = self.fetch_page(url)
                if soup:
                    new_urls = self.get_pagination_urls(soup, url)
                    for new_url in new_urls:
                        if new_url not in visited_urls and new_url not in urls_to_visit:
                            urls_to_visit.append(new_url)

        return all_businesses

    def export_to_excel(self, businesses: List[Dict[str, str]], filename: str):
        """
        Export businesses to Excel file.

        Args:
            businesses: List of business dictionaries
            filename: Output filename
        """
        if not businesses:
            logger.warning("No businesses to export")
            return

        df = pd.DataFrame(businesses)

        # Remove duplicates based on company name
        df = df.drop_duplicates(subset=['Tên doanh nghiệp'], keep='first')

        # Save to Excel
        df.to_excel(filename, index=False, engine='openpyxl')
        logger.info(f"Exported {len(df)} businesses to {filename}")


def main():
    """Main function to run the scraper."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Crawl business data from Vietnamese business directory'
    )
    parser.add_argument(
        'url',
        help='URL of the category page to scrape'
    )
    parser.add_argument(
        '-o', '--output',
        default='businesses.xlsx',
        help='Output Excel filename (default: businesses.xlsx)'
    )
    parser.add_argument(
        '-d', '--delay',
        type=float,
        default=2.0,
        help='Delay between requests in seconds (default: 2.0)'
    )
    parser.add_argument(
        '-m', '--max-pages',
        type=int,
        default=None,
        help='Maximum number of pages to scrape (default: all pages)'
    )

    args = parser.parse_args()

    # Create scraper
    scraper = BusinessScraper(delay=args.delay)

    # Scrape businesses
    logger.info(f"Starting to scrape: {args.url}")
    businesses = scraper.scrape_category(args.url, max_pages=args.max_pages)

    # Export to Excel
    if businesses:
        scraper.export_to_excel(businesses, args.output)
        logger.info(f"Scraping completed! Found {len(businesses)} businesses.")
    else:
        logger.warning("No businesses found. Please check the URL and website structure.")


if __name__ == '__main__':
    main()
