"""
Job scraping and parsing utilities for extracting job information
from URLs and raw text descriptions.
"""

import re
import os
import json
import logging
from typing import Dict, Any, Optional
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse

try:
    from scrapingbee import ScrapingBeeClient
    SCRAPINGBEE_AVAILABLE = True
except ImportError:
    SCRAPINGBEE_AVAILABLE = False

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

        # Initialize ScrapingBee client if API key is available
        self.scrapingbee_client = None
        if SCRAPINGBEE_AVAILABLE:
            api_key = os.getenv('SCRAPINGBEE_API_KEY')
            if api_key:
                self.scrapingbee_client = ScrapingBeeClient(api_key=api_key)
                logger.info("ScrapingBee API initialized")
            else:
                logger.info("ScrapingBee API key not found, using fallback scraping")
        else:
            logger.info("ScrapingBee not installed, using fallback scraping")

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

            # Try ScrapingBee API first if available
            if self.scrapingbee_client:
                result = self._scrape_with_scrapingbee(url)
                if result["success"]:
                    return result
                else:
                    logger.warning(f"ScrapingBee failed for {url}, falling back to direct scraping")

            # Fallback to direct scraping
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

    def _scrape_with_scrapingbee(self, url: str) -> Dict[str, Any]:
        """Scrape using ScrapingBee API with advanced features for job sites."""
        try:
            logger.info(f"Using ScrapingBee API with AI extraction to scrape: {url}")

            # Advanced ScrapingBee parameters for job sites with proper encoding
            params = {
                'render_js': 'true',  # Enable JavaScript rendering
                'stealth_proxy': 'true',  # Use stealth proxies for maximum success rate
                'country_code': 'us',  # Use US proxies
                'block_ads': 'true',  # Block ads for cleaner content
                'wait': 3000,  # Wait 3 seconds for JavaScript to fully load
                'wait_for': '.job-description, .jobDescription, [data-testid*="description"], main',  # Wait for job content
                'ai_query': 'Extract ONLY the English job title, company name, job description, requirements, responsibilities, and qualifications from this job posting page. Ignore any non-English text or navigation elements.',
                'json_response': 'true',  # Get structured JSON response
                'screenshot': 'false',  # Disable screenshots to reduce response size
                'extract_rules': json.dumps({
                    'job_title': {'selector': 'h1, .job-title, [data-testid*="title"]', 'attribute': 'text'},
                    'company': {'selector': '.company-name, [data-testid*="company"], .employer', 'attribute': 'text'},
                    'description': {'selector': '.job-description, .job-details, [data-testid*="description"]', 'attribute': 'text'}
                })
            }

            response = self.scrapingbee_client.get(url, params=params)

            if response.status_code != 200:
                logger.error(f"ScrapingBee API returned status {response.status_code}")
                # Fallback to basic scraping if stealth proxy fails
                return self._scrape_with_basic_scrapingbee(url)

            # Ensure proper encoding for response content
            if response.encoding:
                response.encoding = 'utf-8'

            # Try to parse AI-extracted JSON first
            try:
                json_data = response.json()
                if 'ai_extraction' in json_data and json_data['ai_extraction']:
                    ai_data = json_data['ai_extraction']

                    # Combine all text fields and clean them
                    combined_description = ' '.join(filter(None, [
                        ai_data.get('job_description', ''),
                        ai_data.get('requirements', ''),
                        ai_data.get('responsibilities', ''),
                        ai_data.get('qualifications', '')
                    ]))

                    return {
                        "success": True,
                        "job_title": self._clean_text(ai_data.get('job_title', 'Unknown Position')),
                        "company": self._clean_text(ai_data.get('company_name', 'Unknown Company')),
                        "job_description": self._clean_text(combined_description),
                        "source_url": url,
                        "extraction_method": "scrapingbee_ai"
                    }
            except (ValueError, KeyError) as e:
                logger.warning(f"Failed to parse AI extraction, falling back to HTML parsing: {e}")

            # Fallback to HTML parsing with proper encoding
            soup = BeautifulSoup(response.content, 'html.parser', from_encoding='utf-8')
            result = self._parse_job_content(soup, url)
            result["extraction_method"] = "scrapingbee_html"
            return result

        except Exception as e:
            logger.error(f"ScrapingBee stealth API error for {url}: {e}")
            # Fallback to basic ScrapingBee
            return self._scrape_with_basic_scrapingbee(url)

    def _scrape_with_basic_scrapingbee(self, url: str) -> Dict[str, Any]:
        """Fallback ScrapingBee scraping without stealth proxies."""
        try:
            logger.info(f"Using basic ScrapingBee API for: {url}")

            params = {
                'render_js': 'true',
                'premium_proxy': 'true',
                'country_code': 'us',
                'block_ads': 'true',
                'block_resources': 'true',
                'wait': 2000
            }

            response = self.scrapingbee_client.get(url, params=params)

            if response.status_code != 200:
                logger.error(f"Basic ScrapingBee API returned status {response.status_code}")
                return {"success": False, "error": f"API returned status {response.status_code}"}

            soup = BeautifulSoup(response.content, 'html.parser')
            result = self._parse_job_content(soup, url)
            result["extraction_method"] = "scrapingbee_basic"
            return result

        except Exception as e:
            logger.error(f"Basic ScrapingBee API error for {url}: {e}")
            return {"success": False, "error": str(e)}

    def _scrape_generic(self, url: str) -> Dict[str, Any]:
        """Generic scraping for unknown job sites."""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')
            return self._parse_job_content(soup, url)

        except Exception as e:
            logger.error(f"Generic scraping failed for {url}: {e}")
            raise

    def _parse_job_content(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Parse job content from BeautifulSoup object."""
        try:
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

            # Clean the description
            cleaned_description = self._clean_text(job_description)

            # Validate that we got actual job content, not just navigation
            if self._is_navigation_content(cleaned_description):
                return {
                    "success": False,
                    "error": "Could not extract job description from this URL. The page may require login or have anti-scraping protection.",
                    "job_title": self._clean_text(job_title),
                    "company": self._clean_text(company),
                    "job_description": f"Unable to scrape job description from: {url}\n\nPlease copy and paste the job description manually using the 'Paste Job Description' option instead."
                }

            return {
                "success": True,
                "job_title": self._clean_text(job_title),
                "company": self._clean_text(company),
                "job_description": cleaned_description,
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
        """
        Scrape Handshake job posting with manual fallback.

        Handshake requires authentication, so this provides a user-friendly
        fallback that guides users to copy-paste the job description manually.
        """
        logger.warning(f"Handshake URL detected: {url}")
        logger.warning("Handshake requires authentication - returning manual entry guidance")

        # Extract job ID from URL for reference
        job_id = "unknown"
        if "/jobs/" in url:
            try:
                job_id = url.split("/jobs/")[-1].split("/")[0]
            except (IndexError, AttributeError, TypeError):
                # Handle cases where URL structure is unexpected
                pass

        return {
            "success": False,
            "error": "HANDSHAKE_AUTH_REQUIRED",
            "job_title": "Handshake Position",
            "company": "Please copy from Handshake",
            "job_description": f"""HANDSHAKE AUTHENTICATION REQUIRED

This job posting is from Handshake (Job ID: {job_id}) which requires you to be logged in.

TO CONTINUE:
1. Go to this URL in your browser: {url}
2. Log in to your Handshake account
3. Copy the entire job description text
4. Come back here and paste it using the "Paste Job Description" option

INSTRUCTIONS FOR COPYING:
- Copy the job title, company name, and full description
- Include requirements, responsibilities, and qualifications
- Don't worry about formatting - the AI will parse it automatically

Once you paste the job description, the system will work exactly the same way!""",
            "manual_entry_required": True,
            "handshake_url": url,
            "job_id": job_id,
            "extraction_method": "manual_fallback_required"
        }

    def _clean_text(self, text: str) -> str:
        """Clean extracted text by removing extra whitespace, unwanted elements, and fixing encoding issues."""
        if not text:
            return "Not specified"

        # Handle potential encoding issues
        if isinstance(text, bytes):
            try:
                text = text.decode('utf-8')
            except UnicodeDecodeError:
                try:
                    text = text.decode('latin-1')
                except UnicodeDecodeError:
                    text = text.decode('utf-8', errors='ignore')

        # Remove or replace non-printable and problematic characters
        text = ''.join(char for char in text if char.isprintable() or char.isspace())

        # Remove Chinese/other non-Latin characters that might appear due to encoding issues
        import unicodedata
        text = ''.join(char for char in text if unicodedata.category(char)[0] in ('L', 'N', 'P', 'S', 'Z') and ord(char) < 1024)

        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text.strip())

        # Remove HTML entities if any remain
        import html
        text = html.unescape(text)

        # Remove common unwanted phrases
        unwanted_phrases = [
            'Skip to main content',
            'Sign in',
            'Sign up',
            'Log in',
            'Register',
            'Apply now',
            'Save job',
            'No account?',
            'Sign up here',
            'Get connected',
            'Enter your email',
            'UK or EU?',
            'Handshake',
            'Cookie Policy',
            'Privacy Policy',
            'Terms of Service',
            'All Rights Reserved'
        ]

        for phrase in unwanted_phrases:
            text = text.replace(phrase, '')

        # Remove very short text that's likely navigation
        if len(text.strip()) < 10:
            return "Not specified"

        return text.strip()

    def _is_navigation_content(self, text: str) -> bool:
        """Check if the scraped content is mostly navigation/UI elements rather than job content."""
        if len(text) < 50:  # Very short content is likely not a job description
            return True

        # Check for high concentration of navigation keywords
        navigation_keywords = [
            'sign up', 'log in', 'sign in', 'register', 'login',
            'no account', 'create account', 'get connected',
            'enter your email', 'forgot password', 'privacy policy',
            'terms of service', 'cookie policy', 'uk or eu'
        ]

        text_lower = text.lower()
        keyword_count = sum(1 for keyword in navigation_keywords if keyword in text_lower)

        # If more than 30% of the text length consists of navigation keywords, it's likely navigation
        if keyword_count > len(text) * 0.3 / 20:  # Rough estimate
            return True

        # Check if the text is mostly short phrases (typical of navigation)
        words = text.split()
        if len(words) < 20:  # Very few words, likely navigation
            return True

        return False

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