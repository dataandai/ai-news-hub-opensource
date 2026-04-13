"""
Quality Control Agent - Filters JSON fragments, prompt leaks, and tool messages from articles
Similar to comment moderation, but for AI-generated content before publication.
"""
import re
from typing import Dict, List, Tuple

# Forbidden patterns that indicate technical artifacts in articles
FORBIDDEN_PATTERNS = [
    # JSON structure
    (r'^\s*\{', 'JSON opening brace at start'),
    (r'\}\s*$', 'JSON closing brace at end'),
    (r'"Title":\s*"', 'JSON Title field'),
    (r'"Summary":\s*"', 'JSON Summary field'),
    (r'"Category":\s*"', 'JSON Category field'),
    (r'"TL;DR":\s*\[', 'JSON TL;DR array'),
    (r'"References":\s*\[', 'JSON References array'),
    
    # Prompt instructions (case insensitive)
    (r'(?i)STEP \d+[:\s-]', 'Prompt step instruction'),
    (r'(?i)Your mission:', 'Prompt mission statement'),
    (r'(?i)FORBIDDEN:', 'Prompt forbidden instruction'),
    (r'━{3,}', 'Prompt separator line'),  # Three or more box-drawing characters
    (r'(?i)EDITOR\'?S ASSIGNMENT', 'Prompt editor assignment'),
    (r'(?i)QUALITY CHECK', 'Prompt quality check'),
    (r'(?i)SELF-REVIEW', 'Prompt self-review instruction'),
    (r'(?i)Format as JSON:', 'Prompt JSON formatting instruction'),
    
    # Tool outputs
    (r'\[SCRAPED FROM:', 'Playwright tool output'),
    (r'playwright_tool', 'Playwright tool reference'),
    (r'search_tool', 'Search tool reference'),
    (r'arxiv_tool', 'ArXiv tool reference'),
    (r'(?i)Error:', 'Error message'),
    (r'(?i)Exception:', 'Exception message'),
    (r'(?i)Traceback', 'Python traceback'),
    
    # Agent instructions
    (r'(?i)Did you (?:fully|include|cite)', 'Agent checklist question'),
    (r'(?i)If \w+ → ', 'Conditional instruction with arrow'),
    (r'✓|✗|❌|✅', 'Checkmark/cross symbols from instructions'),
    (r'🚨', 'Warning emoji from prompts'),
    
    # Language detection (non-English characters)
    (r'[\u4e00-\u9fff\u3400-\u4dbf]', 'Chinese characters detected'),
    (r'[\u0400-\u04ff]', 'Cyrillic (Russian) characters detected'),
    (r'[\u0600-\u06ff\u0750-\u077f]', 'Arabic characters detected'),
    (r'[\u0590-\u05ff]', 'Hebrew characters detected'),
]


def detect_quality_issues(text: str) -> List[Dict[str, str]]:
    """
    Scan text for quality issues (JSON fragments, prompt leaks, tool outputs).
    
    Returns:
        List of issues found, each with 'pattern' and 'match' keys
    """
    if not text:
        return []
    
    issues = []
    
    for pattern, description in FORBIDDEN_PATTERNS:
        matches = re.findall(pattern, text, re.MULTILINE)
        if matches:
            issues.append({
                'pattern': description,
                'match': matches[0] if isinstance(matches[0], str) else str(matches[0]),
                'regex': pattern
            })
    
    return issues


def validate_content_quality(summary: str, title: str, source_url: str = None) -> List[str]:
    """
    Additional content validation: language, length, structure, sources.
    
    Args:
        summary: Article summary text
        title: Article title
        source_url: Primary source URL (optional)
    
    Returns:
        List of quality issue descriptions
    """
    issues = []
    
    # Language check: Detect high ratio of non-ASCII characters (likely non-English)
    if summary:
        non_ascii_count = len([c for c in summary if ord(c) > 127])
        total_chars = len(summary)
        if total_chars > 0:
            non_ascii_ratio = non_ascii_count / total_chars
            if non_ascii_ratio > 0.3:  # More than 30% non-ASCII
                issues.append(f"High ratio of non-English characters ({int(non_ascii_ratio * 100)}%)")
    
    # Length check: Minimum 200 words for analytical articles
    if summary:
        word_count = len(summary.split())
        if word_count < 200:
            issues.append(f"Article too short ({word_count} words, minimum 200 required)")
    
    # Title validation
    if not title or len(title.strip()) < 10:
        issues.append("Title missing or too short (minimum 10 characters)")
    
    # Check if Title looks like a source/category label
    common_labels = ['AI Insight', 'Business Analysis', 'Science Report', 'Tech News', 'Coding Update']
    if title and title.strip() in common_labels:
        issues.append(f"Title appears to be a category/source label: '{title}'")
    
    # Source reference validation
    has_url_in_summary = False
    if summary:
        # Check for URLs in summary (http://, https://, www. or markdown links)
        import re
        # Match: raw URLs OR markdown links [text](url)
        url_pattern = r'https?://[^\s\)\]]+|www\.[^\s\)\]]+|\]\(https?://[^\)]+\)'
        urls_found = re.findall(url_pattern, summary)
        if urls_found:
            has_url_in_summary = True
    
    # Check if there's a source reference (either in source_url param or in summary)
    if not source_url and not has_url_in_summary:
        issues.append("No source reference found - articles must cite original sources")
    
    # Warn if source is only a generic site reference (e.g., "Source: openai.com" without article link)
    if source_url:
        generic_sources = ['openai.com', 'anthropic.com', 'google.com', 'microsoft.com', 'meta.com']
        source_domain = source_url.replace('http://', '').replace('https://', '').replace('www.', '').split('/')[0]
        if source_domain in generic_sources and '/' not in source_url.replace('http://', '').replace('https://', '')[len(source_domain):]:
            issues.append(f"Source URL is generic ({source_domain}) - should link to specific article")
    
    # Check for References/Sources section
    import re
    has_references_section = re.search(r'(?i)^#+\s*(References|Sources|Bibliography)', summary, re.MULTILINE)
    if not has_references_section:
        issues.append("Missing 'References' or 'Sources' section - article must list sources explicitly")

    # Check for placeholder/fake URLs
    placeholder_domains = [
        'example.com', 'example.org', 'example.net',
        'placeholder.com', 'test.com', 'fake.com',
        'domain.com', 'yoursite.com', 'website.com',
        'sample.com', 'demo.com', 'localhost'
    ]
    if summary:
        url_pattern = r'https?://([^\s\)\]/"\']+)'
        found_urls = re.findall(url_pattern, summary)
        for url in found_urls:
            domain = url.split('/')[0].lower()
            for placeholder in placeholder_domains:
                if placeholder in domain:
                    issues.append(f"CRITICAL: Placeholder URL detected ({domain}) - must use verified real sources")

    return issues


def clean_article_summary(summary: str) -> Tuple[str, List[str]]:
    """
    Attempt to clean an article summary by removing technical artifacts.
    
    Returns:
        (cleaned_summary, list_of_removals)
    """
    if not summary:
        return summary, []
    
    cleaned = summary
    removals = []
    
    # Remove JSON wrapper if present
    if cleaned.strip().startswith('{') and cleaned.strip().endswith('}'):
        cleaned = cleaned.strip()[1:-1]
        removals.append('Removed JSON wrapper')
    
    # Remove common prompt separators
    cleaned = re.sub(r'━{3,}', '', cleaned)
    if '━' in summary and '━' not in cleaned:
        removals.append('Removed separator lines')
    
    # Remove STEP instructions
    original_length = len(cleaned)
    cleaned = re.sub(r'(?i)STEP \d+[:\s-][^\n]*\n?', '', cleaned)
    if len(cleaned) < original_length:
        removals.append('Removed STEP instructions')
    
    return cleaned.strip(), removals


def validate_article_quality(article_data: Dict) -> Dict:
    """
    Validate an article's quality before publication.
    
    Args:
        article_data: Dict with 'title', 'summary', and optionally 'source_url' keys
    
    Returns:
        {
            'approved': bool,
            'issues': List[Dict],
            'content_issues': List[str],
            'cleaned_summary': str (if cleanable),
            'recommendation': str
        }
    """
    title = article_data.get('title', '')
    summary = article_data.get('summary', '')
    source_url = article_data.get('source_url', None)
    
    # Check title for forbidden patterns
    title_issues = detect_quality_issues(title)
    
    # Check summary for forbidden patterns
    summary_issues = detect_quality_issues(summary)
    
    # Check content quality (language, length, structure, sources)
    content_issues = validate_content_quality(summary, title, source_url)
    
    all_pattern_issues = title_issues + summary_issues
    
    # Attempt cleaning
    cleaned_summary, cleaning_actions = clean_article_summary(summary)
    cleaned_summary_issues = detect_quality_issues(cleaned_summary)
    
    # Determine approval: BOTH pattern checks AND content checks must pass
    approved = len(all_pattern_issues) == 0 and len(content_issues) == 0
    
    # If original has pattern issues but cleaned version is OK, and no content issues
    if not approved and len(cleaned_summary_issues) == 0 and len(cleaning_actions) > 0 and len(content_issues) == 0:
        recommendation = f"CLEAN_AND_APPROVE: {', '.join(cleaning_actions)}"
    elif not approved:
        total_issues = len(all_pattern_issues) + len(content_issues)
        recommendation = f"REJECT: {total_issues} quality issues found"
    else:
        recommendation = "APPROVE"
    
    return {
        'approved': approved,
        'issues': all_pattern_issues,
        'content_issues': content_issues,
        'cleaned_summary': cleaned_summary if cleaned_summary != summary else None,
        'cleaning_actions': cleaning_actions,
        'recommendation': recommendation
    }


# Example usage
if __name__ == "__main__":
    # Test with a contaminated article
    test_article = {
        'title': 'OpenAI Releases GPT-5',
        'summary': '''
        STEP 1 - Analysis:
        OpenAI has released GPT-5, a groundbreaking model.
        
        [SCRAPED FROM: https://openai.com]
        
        This is a significant development...
        
        ━━━━━━━━━━━━━━━━━━━━
        🚨 CRITICAL: Verify sources
        '''
    }
    
    result = validate_article_quality(test_article)
    print(f"Approved: {result['approved']}")
    print(f"Issues found: {len(result['issues'])}")
    for issue in result['issues']:
        print(f"  - {issue['pattern']}: {issue['match']}")
    print(f"Recommendation: {result['recommendation']}")
