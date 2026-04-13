"""
RSS Feed Discovery Tool
Tests common RSS feed endpoints for AI news sources
"""
import requests
from xml.etree import ElementTree as ET

def test_rss_feed(url):
    """Test if URL is a valid RSS/Atom feed"""
    try:
        response = requests.get(url, timeout=5, headers={
            'User-Agent': 'Mozilla/5.0 (compatible; NewsBot/1.0)'
        })
        
        if response.status_code != 200:
            return False, f"HTTP {response.status_code}"
        
        # Try to parse as XML
        try:
            root = ET.fromstring(response.content)
            # Check if it's RSS or Atom
            if 'rss' in root.tag.lower() or 'feed' in root.tag.lower():
                return True, "Valid RSS/Atom"
            return False, "Not RSS/Atom XML"
        except ET.ParseError:
            return False, "Invalid XML"
            
    except Exception as e:
        return False, str(type(e).__name__)

# Common RSS feed patterns to test
RSS_CANDIDATES = {
    # OpenAI
    "OpenAI News": [
        "https://openai.com/news/rss",
        "https://openai.com/blog/rss",
        "https://openai.com/feed",
        "https://openai.com/rss.xml",
    ],
    "OpenAI Research": [
        "https://openai.com/research/rss",
        "https://openai.com/research/feed",
    ],
    
    # Anthropic
    "Anthropic": [
        "https://anthropic.com/news/rss",
        "https://anthropic.com/feed",
        "https://www.anthropic.com/news.rss",
    ],
    
    # Google/DeepMind
    "Google AI Blog": [
        "https://blog.research.google/feeds/posts/default",
        "https://ai.googleblog.com/feeds/posts/default",
    ],
    "DeepMind": [
        "https://deepmind.google/discover/blog/rss",
        "https://www.deepmind.com/blog/rss",
    ],
    
    # Meta
    "Meta AI": [
        "https://ai.meta.com/blog/feed/",
        "https://ai.facebook.com/blog/rss",
    ],
    
    # HuggingFace
    "HuggingFace": [
        "https://huggingface.co/blog/feed.xml",
        "https://huggingface.co/blog/rss",
    ],
    
    # Stability AI
    "Stability AI": [
        "https://stability.ai/news/feed",
        "https://stability.ai/blog/feed",
    ],
    
    # Tech News
    "TechCrunch AI": [
        "https://techcrunch.com/category/artificial-intelligence/feed/",
    ],
    "The Verge AI": [
        "https://www.theverge.com/ai-artificial-intelligence/rss/index.xml",
    ],
    "Ars Technica AI": [
        "https://feeds.arstechnica.com/arstechnica/technology-lab",
    ],
    "VentureBeat AI": [
        "https://venturebeat.com/category/ai/feed/",
    ],
    "Wired AI": [
        "https://www.wired.com/feed/tag/ai/latest/rss",
    ],
    
    # Research/Academic
    "ArXiv CS.AI": [
        "http://export.arxiv.org/rss/cs.AI",
    ],
    "ArXiv CS.LG": [
        "http://export.arxiv.org/rss/cs.LG",
    ],
    "ArXiv CS.CL": [
        "http://export.arxiv.org/rss/cs.CL",
    ],
    
    # Other
    "MIT Tech Review": [
        "https://www.technologyreview.com/feed/",
    ],
    "Papers With Code": [
        "https://paperswithcode.com/latest/rss",
    ],
}

if __name__ == "__main__":
    print("="*80)
    print("RSS FEED DISCOVERY FOR AI NEWS SOURCES")
    print("="*80)
    
    working_feeds = {}
    failed_sources = []
    
    for source, candidates in RSS_CANDIDATES.items():
        print(f"\n🔍 Testing: {source}")
        found = False
        
        for url in candidates:
            is_valid, message = test_rss_feed(url)
            if is_valid:
                print(f"  ✅ FOUND: {url}")
                working_feeds[source] = url
                found = True
                break
            else:
                print(f"  ❌ {url} - {message}")
        
        if not found:
            failed_sources.append(source)
            print(f"  ⚠️ No RSS feed found for {source}")
    
    print("\n" + "="*80)
    print(f"SUMMARY: {len(working_feeds)} sources with RSS, {len(failed_sources)} without")
    print("="*80)
    
    print("\n✅ WORKING RSS FEEDS:")
    for source, url in working_feeds.items():
        print(f"  - {source}: {url}")
    
    if failed_sources:
        print("\n❌ NO RSS FEED FOUND:")
        for source in failed_sources:
            print(f"  - {source}")
