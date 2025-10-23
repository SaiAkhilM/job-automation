"""
Job scraping and parsing utilities for extracting job information
from URLs and raw text descriptions.
"""

import re
import logging
from typing import Dict, Any, Optional
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class JobScraper:
    """
    Scrapes job postings from various platforms and extracts relevant information.
    """

    def __init__(self):
        """Initialize the job scraper."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

    def scrape_job_from_url(self, url: str) -> Dict[str, Any]:
        """
        Scrape job information from a URL.

        Args:
            url: Job posting URL

        Returns:
            Dictionary with job information
        """
        try:
            logger.info(f"Scraping job from URL: {url}")

            # Determine the platform and use appropriate scraping strategy
            domain = urlparse(url).netloc.lower()

            if 'linkedin.com' in domain:
                return self._scrape_linkedin(url)
            elif 'indeed.com' in domain:
                return self._scrape_indeed(url)
            elif 'glassdoor.com' in domain:
                return self._scrape_glassdoor(url)
            elif 'handshake.com' in domain:
                return self._scrape_handshake(url)
            else:
                # Generic scraping for other sites
                return self._scrape_generic(url)

        except Exception as e:
            logger.error(f"Error scraping job URL {url}: {e}")
            return {
                "success": False,
                "error": str(e),
                "job_title": "Unknown",
                "company": "Unknown",
                "job_description": f"Error scraping URL: {url}\nPlease copy-paste the job description manually."
            }

    def _scrape_generic(self, url: str) -> Dict[str, Any]:
        """Generic scraping for unknown job sites."""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract title - try common selectors
            title_selectors = [
                'h1',
                '[data-testid*="job-title"]',
                '.job-title',
                '.jobTitle',
                '.position-title'
            ]

            job_title = "Unknown Position"
            for selector in title_selectors:
                title_elem = soup.select_one(selector)
                if title_elem and title_elem.get_text(strip=True):
                    job_title = title_elem.get_text(strip=True)
                    break

            # Extract company - try common selectors
            company_selectors = [
                '[data-testid*="company"]',
                '.company',
                '.companyName',
                '.employer',
                '.company-name'
            ]

            company = "Unknown Company"
            for selector in company_selectors:
                company_elem = soup.select_one(selector)
                if company_elem and company_elem.get_text(strip=True):
                    company = company_elem.get_text(strip=True)
                    break

            # Extract job description - get main content
            description_selectors = [
                '[data-testid*="description"]',
                '.job-description',
                '.jobDescription',
                '.description',
                '.content',
                'main',
                '.job-details'
            ]

            job_description = ""
            for selector in description_selectors:
                desc_elem = soup.select_one(selector)
                if desc_elem:
                    job_description = desc_elem.get_text(separator='\n', strip=True)
                    if len(job_description) > 100:  # Ensure we got substantial content
                        break

            if not job_description:
                # Fallback: get all text content
                job_description = soup.get_text(separator='\n', strip=True)

            return {
                "success": True,
                "job_title": self._clean_text(job_title),
                "company": self._clean_text(company),
                "job_description": self._clean_text(job_description),
                "source_url": url
            }

        except Exception as e:
            logger.error(f"Generic scraping failed for {url}: {e}")
            raise

    def _scrape_linkedin(self, url: str) -> Dict[str, Any]:
        """Scrape LinkedIn job posting."""
        # LinkedIn has anti-scraping measures, so this is a simplified version
        return self._scrape_generic(url)

    def _scrape_indeed(self, url: str) -> Dict[str, Any]:
        """Scrape Indeed job posting."""
        return self._scrape_generic(url)

    def _scrape_glassdoor(self, url: str) -> Dict[str, Any]:
        """Scrape Glassdoor job posting."""
        return self._scrape_generic(url)

    def _scrape_handshake(self, url: str) -> Dict[str, Any]:
        """Scrape Handshake job posting."""
        return self._scrape_generic(url)

    def _clean_text(self, text: str) -> str:
        """Clean and normalize extracted text."""
        if not text:
            return ""

        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())

        # Remove common unwanted phrases
        unwanted_phrases = [
            'Skip to main content',
            'Sign in',
            'Register',
            'Apply now',
            'Save job'
        ]

        for phrase in unwanted_phrases:
            text = text.replace(phrase, '')

        return text.strip()

    def parse_job_description_text(self, text: str, company: str = "", job_title: str = "") -> Dict[str, Any]:
        """
        Parse a raw job description text and extract information.

        Args:
            text: Raw job description text
            company: Optional company name
            job_title: Optional job title

        Returns:
            Dictionary with parsed job information
        """
        try:
            # Try to extract company and job title from text if not provided
            if not company:
                company = self._extract_company_from_text(text)

            if not job_title:
                job_title = self._extract_job_title_from_text(text)

            return {
                "success": True,
                "job_title": job_title or "Software Engineer",
                "company": company or "Unknown Company",
                "job_description": text.strip(),
                "source": "manual_text"
            }

        except Exception as e:
            logger.error(f"Error parsing job description text: {e}")
            return {
                "success": False,
                "error": str(e),
                "job_title": job_title or "Unknown",
                "company": company or "Unknown",
                "job_description": text
            }

    def _extract_company_from_text(self, text: str) -> str:
        """Try to extract company name from job description text."""
        # Look for common patterns
        patterns = [
            r"(?:at|@)\s+([A-Z][a-zA-Z\s&]+?)(?:\s|$|,|\.|!)",
            r"([A-Z][a-zA-Z\s&]+?)\s+(?:is|seeks|looking|hiring)",
            r"Join\s+([A-Z][a-zA-Z\s&]+?)(?:\s|$|,|\.|!)"
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                company = match.group(1).strip()
                if len(company) > 1 and len(company) < 50:  # Reasonable company name length
                    return company

        return "Unknown Company"

    def _extract_job_title_from_text(self, text: str) -> str:
        """Try to extract job title from job description text."""
        # Look for common job title patterns
        patterns = [
            r"(?:Position|Role|Job|Title):\s*([^\n]+)",
            r"^([^\n]+?)(?:\s*-\s*|\s*at\s*)",
            r"We're\s+(?:hiring|looking for|seeking)\s+(?:a|an)?\s*([^\n]+?)(?:\s|$|,|\.|!)"
        ]

        lines = text.split('\n')
        first_line = lines[0].strip() if lines else ""

        # Often the job title is in the first line
        if len(first_line) < 100 and any(word in first_line.lower() for word in
                                       ['engineer', 'developer', 'intern', 'analyst', 'manager', 'specialist']):
            return first_line

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                title = match.group(1).strip()
                if len(title) > 3 and len(title) < 100:
                    return title

        return "Software Engineer"  # Default fallback