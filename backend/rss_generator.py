from datetime import datetime
from email.utils import formatdate
from time import mktime

def generate_rss_feed(articles: list) -> str:
    """Generate RSS 2.0 feed XML from articles"""
    
    # Build items
    items = []
    for article in articles[:50]:  # Limit to 50 most recent
        pub_date = formatdate(mktime(article.timestamp.timetuple()), usegmt=True)
        
        item = f"""
        <item>
            <title><![CDATA[{article.title}]]></title>
            <link>https://ainewsportal.com/article/{article.id}</link>
            <guid isPermaLink="true">https://ainewsportal.com/article/{article.id}</guid>
            <description><![CDATA[{article.summary[:300]}...]]></description>
            <pubDate>{pub_date}</pubDate>
            <category>{article.category}</category>
            <author>AI News Portal ({article.source})</author>
        </item>
        """
        items.append(item)
    
    items_xml = "\n".join(items)
    
    # Build full feed
    now = formatdate(usegmt=True)
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
    <channel>
        <title>AI News Portal - Latest Intelligence</title>
        <link>https://ainewsportal.com</link>
        <description>Real-time AI news, research, and market insights curated by autonomous agents</description>
        <language>en-us</language>
        <lastBuildDate>{now}</lastBuildDate>
        <atom:link href="https://ainewsportal.com/api/feed" rel="self" type="application/rss+xml"/>
        <image>
            <url>https://ainewsportal.com/logo.png</url>
            <title>AI News Portal</title>
            <link>https://ainewsportal.com</link>
        </image>
        {items_xml}
    </channel>
</rss>"""
    
    return feed
