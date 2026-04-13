"""
URL Validation Script for Editor Source Links
Tests all URLs from editor_crew.py and reports status
"""
import requests
from time import sleep

# Current URL list from editor_crew.py
EDITOR_SOURCES = [
    # CORPORATE AI LABS (Official Blogs)
    "openai.com/blog",
    "anthropic.com/news",
    "deepmind.google/discover/blog",
    "ai.meta.com/blog",
    "ai.google/discover/blog",  # USER REPORTED: BROKEN
    "microsoft.com/en-us/research/blog",
    "cohere.com/blog",
    "inflection.ai/blog",
    "adept.ai/blog",
    "runway.com/research",
    "midjourney.com",
    "stability.ai/news",
    "huggingface.co/blog",
    "mistral.ai/news",  # USER REPORTED: Requires UI interaction
    "research.ibm.com/blog/category/ai",
    "blog.research.google",
    "ai.facebook.com/blog",
    "research.samsung.com/artificial-intelligence",
    "research.nvidia.com/labs/toronto-ai",
    "research.tencent.com/",  # USER REPORTED: Not responding
    
    # ACADEMIC & RESEARCH HUBS
    "arxiv.org/list/cs.AI/recent",
    "arxiv.org/list/cs.LG/recent",
    "arxiv.org/list/cs.CL/recent",
    
    # NEWS WIRES & AGENCIES
    "apnews.com/hub/artificial-intelligence",
    "reuters.com/technology/artificial-intelligence",
    "bloomberg.com/technology",
    "afp.com/en/news-hub",
    
    # TECH MEDIA & ANALYSIS
    "techcrunch.com",
    "theverge.com/ai-artificial-intelligence",
    "arstechnica.com/ai",
    "wired.com/tag/artificial-intelligence",
    "venturebeat.com/ai",
    "news.ycombinator.com",
    
    # GLOBAL PERSPECTIVES
    "scmp.com/tech",
    "nikkei.com/technology",
    "technologyreview.com",
    
    # HARD SCIENCE & RESEARCH
    "phys.org/technology-news/ai",
    "eurekalert.org/news-releases/subject/artificial_intelligence",
    "nature.com/subjects/machine-learning",
    
    # PRESS RELEASES
    "prnewswire.com/news-releases/artificial-intelligence-latest-news/list",
    "businesswire.com/portal/site/home/news/subject/?vnsId=31339",
]

def test_url(url):
    """Test if URL is accessible"""
    full_url = f"https://{url}" if not url.startswith('http') else url
    
    try:
        response = requests.head(full_url, timeout=5, allow_redirects=True, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        return response.status_code, response.url
    except requests.exceptions.Timeout:
        return 'TIMEOUT', full_url
    except requests.exceptions.ConnectionError:
        return 'CONNECTION_ERROR', full_url
    except Exception as e:
        return f'ERROR: {type(e).__name__}', full_url

if __name__ == "__main__":
    print("="*80)
    print("EDITOR SOURCE LINK VALIDATION")
    print("="*80)
    
    broken = []
    working = []
    slow = []
    
    for i, url in enumerate(EDITOR_SOURCES, 1):
        print(f"\n[{i}/{len(EDITOR_SOURCES)}] Testing: {url}")
        status, final_url = test_url(url)
        
        if isinstance(status, int):
            if 200 <= status < 400:
                print(f"  ✅ OK ({status})")
                working.append(url)
            else:
                print(f"  ⚠️ WARNING ({status})")
                broken.append((url, status))
        else:
            print(f"  ❌ FAILED ({status})")
            broken.append((url, status))
        
        sleep(0.5)  # Be nice to servers
    
    print("\n" + "="*80)
    print(f"SUMMARY: {len(working)} working, {len(broken)} broken")
    print("="*80)
    
    print("\n🔴 BROKEN/PROBLEMATIC URLS:")
    for url, status in broken:
        print(f"  - {url} ({status})")
    
    print("\n✅ WORKING URLS:")
    for url in working[:10]:  # Show first 10
        print(f"  - {url}")
    if len(working) > 10:
        print(f"  ... and {len(working) - 10} more")
