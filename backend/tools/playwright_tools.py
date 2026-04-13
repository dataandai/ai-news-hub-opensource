from crewai.tools import BaseTool
from typing import Type, Optional, Dict, Any, List
from pydantic import BaseModel, Field
from playwright.sync_api import sync_playwright
import time

# Global URL tracker to prevent reference hallucination
_scraped_urls: List[str] = []

def get_scraped_urls() -> List[str]:
    """Returns all URLs that have been scraped in this session."""
    return _scraped_urls.copy()

def reset_scraped_urls():
    """Resets the scraped URLs tracker. Call this at the start of each agent run."""
    global _scraped_urls
    _scraped_urls = []

class PlaywrightScrapeInput(BaseModel):
    """Input schema for PlaywrightScrapeTool."""
    url: str = Field(..., description="The URL of the website to scrape")
    wait_selector: Optional[str] = Field(None, description="CSS selector to wait for before scraping (optional)")
    click_selector: Optional[str] = Field(None, description="CSS selector to click (e.g., 'Load More') before scraping (optional)")

class PlaywrightScrapeTool(BaseTool):
    name: str = "Scrape with Playwright"
    description: str = (
        "Scrapes a website using a real browser (Playwright). "
        "Capable of handling JavaScript-rendered content, clicking buttons, and waiting for elements. "
        "Use this when standard scraping fails or for dynamic pages. "
        "Automatically tracks the URL for reference validation."
    )
    args_schema: Type[BaseModel] = PlaywrightScrapeInput

    def _run(self, url: str, wait_selector: Optional[str] = None, click_selector: Optional[str] = None) -> str:
        """
        Scrapes the website using Playwright.
        """
        try:
            with sync_playwright() as p:
                # Launch browser with stealth args
                browser = p.chromium.launch(
                    headless=True,
                    args=[
                        '--disable-blink-features=AutomationControlled',  # Hide automation
                        '--disable-dev-shm-usage',
                        '--disable-accelerated-2d-canvas',
                        '--no-first-run',
                        '--no-zygote',
                        '--disable-gpu',
                        '--no-sandbox',
                        '--disable-setuid-sandbox',
                    ]
                )
                
                # Dynamic Geolocation & Locale
                import random
                
                # Default to random European city
                euro_cities = [
                    {'lat': 51.5074, 'lon': -0.1278, 'tz': 'Europe/London', 'loc': 'en-GB'}, # London
                    {'lat': 48.8566, 'lon': 2.3522, 'tz': 'Europe/Paris', 'loc': 'fr-FR'},   # Paris
                    {'lat': 52.5200, 'lon': 13.4050, 'tz': 'Europe/Berlin', 'loc': 'de-DE'}, # Berlin
                    {'lat': 40.4168, 'lon': -3.7038, 'tz': 'Europe/Madrid', 'loc': 'es-ES'}, # Madrid
                    {'lat': 41.9028, 'lon': 12.4964, 'tz': 'Europe/Rome', 'loc': 'it-IT'},   # Rome
                    {'lat': 52.3676, 'lon': 4.9041, 'tz': 'Europe/Amsterdam', 'loc': 'nl-NL'},# Amsterdam
                ]
                
                # Check if target is Chinese
                if any(x in url for x in ['.cn', 'baidu', 'weibo', 'qq.com', 'zhihu']):
                    # Beijing, China
                    geo = {'latitude': 39.9042, 'longitude': 116.4074}
                    timezone = 'Asia/Shanghai'
                    locale = 'zh-CN'
                    print("🌏 Using China geolocation (Beijing)")
                else:
                    # Random European city
                    city = random.choice(euro_cities)
                    geo = {'latitude': city['lat'], 'longitude': city['lon']}
                    timezone = city['tz']
                    locale = city['loc']
                    print(f"🌍 Using European geolocation ({timezone})")

                # Create context with realistic settings
                context = browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    locale=locale,
                    timezone_id=timezone,
                    permissions=['geolocation'],
                    geolocation=geo,
                    color_scheme='light',
                    # Proxy configuration (Uncomment to use)
                    # proxy={
                    #     "server": "http://proxy-server:port",
                    #     "username": "user",
                    #     "password": "password"
                    # },
                    extra_http_headers={
                        'Accept-Language': f'{locale},en-US;q=0.9,en;q=0.8',
                        'Accept-Encoding': 'gzip, deflate, br',
                        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                        'Referer': 'https://www.google.com/',
                        'sec-ch-ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
                        'sec-ch-ua-mobile': '?0',
                        'sec-ch-ua-platform': '"Windows"',
                    }
                )
                
                # Create page from context
                page = context.new_page()
                
                # Inject stealth scripts before navigation
                page.add_init_script(f"""
                    // Overwrite the `languages` property to match Accept-Language header
                    Object.defineProperty(navigator, 'languages', {{
                        get: function() {{ return ['{locale}', 'en-US', 'en']; }}
                    }});
                    
                    // Overwrite the `plugins` property to add fake plugins
                    Object.defineProperty(navigator, 'plugins', {{
                        get: function() {{ 
                            return [
                                {{name: 'Chrome PDF Plugin', description: 'Portable Document Format', filename: 'internal-pdf-viewer'}},
                                {{name: 'Chrome PDF Viewer', description: '', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai'}},
                                {{name: 'Native Client', description: '', filename: 'internal-nacl-plugin'}}
                            ]; 
                        }}
                    }});
                    
                    // Remove webdriver flag
                    delete navigator.__proto__.webdriver;
                    
                    // Mock chrome runtime
                    window.chrome = {{
                        runtime: {{}}
                    }};
                    
                    // Mock permissions
                    const originalQuery = window.navigator.permissions.query;
                    window.navigator.permissions.query = (parameters) => (
                        parameters.name === 'notifications' ?
                            Promise.resolve({{ state: Notification.permission }}) :
                            originalQuery(parameters)
                    );
                    
                    // WebGL vendor/renderer spoofing
                    const getParameter = WebGLRenderingContext.prototype.getParameter;
                    WebGLRenderingContext.prototype.getParameter = function(parameter) {{
                        if (parameter === 37445) {{
                            return 'Intel Inc.';
                        }}
                        if (parameter === 37446) {{
                            return 'Intel Iris OpenGL Engine';
                        }}
                        return getParameter.apply(this, [parameter]);
                    }};
                """)
                
                # Navigate to URL
                print(f"🌍 Navigating to {url}...")
                page.goto(url, timeout=60000, wait_until='domcontentloaded')
                
                # Wait for specific element if requested
                if wait_selector:
                    print(f"⏳ Waiting for selector: {wait_selector}")
                    page.wait_for_selector(wait_selector, timeout=10000)
                else:
                    # Default wait for network idle
                    page.wait_for_load_state("networkidle", timeout=10000)
                
                # Click element if requested (e.g. cookie banner or load more)
                if click_selector:
                    try:
                        print(f"🖱️ Clicking selector: {click_selector}")
                        page.click(click_selector, timeout=5000)
                        # Random delay between 1 and 5 seconds
                        delay = random.uniform(1, 5)
                        print(f"⏳ Waiting {delay:.2f}s (humanizing)...")
                        time.sleep(delay)
                    except Exception as e:
                        print(f"⚠️ Could not click {click_selector}: {e}")
                
                # Get content
                content = page.content()
                
                # Use BeautifulSoup to clean it up (optional, but good for token limits)
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(content, 'html.parser')
                
                # Remove scripts/styles
                for script in soup(["script", "style", "nav", "footer", "header", "iframe", "svg"]):
                    script.decompose()
                
                text = soup.get_text(separator='\n')
                
                # Clean up text
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = '\n'.join(chunk for chunk in chunks if chunk)
                
                browser.close()
                
                # Track this URL for reference validation
                global _scraped_urls
                if url not in _scraped_urls:
                    _scraped_urls.append(url)
                    print(f"✓ URL tracked for references: {url}")
                
                return f"[SCRAPED FROM: {url}]\n\n{text[:15000]}" # Return first 15k chars with source marker
                
        except Exception as e:
            return f"❌ Error scraping with Playwright: {str(e)}"

# Create instance
playwright_tool = PlaywrightScrapeTool()
