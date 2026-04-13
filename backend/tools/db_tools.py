import os
from crewai.tools import tool
from database import SessionLocal, Article
from vector_db import get_vector_db
from sqlalchemy import or_

@tool("Search Article Archive (Keyword)")
def search_archive_keyword(query: str) -> str:
    """
    Search for past articles in the SQL database using keyword matching.
    Useful for finding specific facts, quotes, or previous coverage when you know exact keywords.
    """
    session = SessionLocal()
    try:
        results = session.query(Article).filter(
            or_(
                Article.title.ilike(f"%{query}%"),
                Article.summary.ilike(f"%{query}%")
            )
        ).order_by(Article.timestamp.desc()).limit(5).all()

        if not results:
            return "No articles found matching that query."

        output = "📚 Found in Archive (Keyword Match):\n"
        for art in results:
            output += f"• [{art.id}] {art.title}\n  Date: {art.timestamp} | Category: {art.category}\n  Summary: {art.summary[:150]}...\n\n"
        return output
    except Exception as e:
        return f"Error searching archive: {str(e)}"
    finally:
        session.close()

@tool("Search Article Archive (Semantic)")
def search_archive_semantic(query: str) -> str:
    """
    Search for past articles using semantic similarity (AI-powered vector search).
    Finds articles conceptually related to the query, even without exact keywords.
    """
    try:
        vector_db = get_vector_db()
        
        if vector_db is None:
            return f"⚠️ Vector database not available. Falling back to keyword search:\n\n{search_archive_keyword(query)}"
        
        # Perform semantic search using Qdrant
        results = vector_db.search(query, limit=3)
        
        if not results:
            return "No semantically similar articles found in the archive."
        
        output = "🔍 Found in Archive (Semantic Similarity):\n\n"
        for result in results:
            payload = result.get("payload", {})
            score = result.get("score", 0)
            similarity_pct = int(score * 100)
            
            output += f"• [{result['id']}] {payload.get('title', 'Untitled')}\n"
            output += f"  Similarity: {similarity_pct}% | Category: {payload.get('category', 'Unknown')}\n"
            output += f"  Summary: {payload.get('content', 'No content available')[:150]}...\n\n"
        
        return output
        
    except Exception as e:
        error_msg = f"Error in semantic search: {str(e)}"
        print(f"❌ {error_msg}")
        return f"{error_msg}\n\nFalling back to keyword search:\n\n{search_archive_keyword(query)}"

# Export the decorated functions (which are now StructuredTool objects)
archive_search_tool = search_archive_semantic
archive_keyword_tool = search_archive_keyword

@tool("Check for Duplicate Articles")
def check_duplicate_article(agent_role: str, topic_keywords: str) -> str:
    """
    Check if YOU (the agent) have already written about this topic recently.
    Prevents duplicate content.
    
    Args:
        agent_role: Your role name (e.g., "AI Agent Scout", "Business Analyst")
        topic_keywords: Key terms of the topic you are about to write on.
        
    Returns:
        "DUPLICATE FOUND: [Title]" if a similar article exists.
        "NO DUPLICATES" if the topic is fresh.
    """
    session = SessionLocal()
    try:
        from datetime import datetime, timedelta
        
        # Look back 7 days
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        
        # Split keywords
        keywords = [k.strip() for k in topic_keywords.split(',') if len(k.strip()) > 3]
        if not keywords:
            keywords = [topic_keywords]
            
        # Base query: Articles by this agent in last 7 days
        query = session.query(Article).filter(
            Article.source.ilike(f"%{agent_role}%"),
            Article.timestamp >= seven_days_ago
        )
        
        # Filter by keywords (OR logic - if any keyword matches title or summary)
        filters = []
        for kw in keywords:
            filters.append(Article.title.ilike(f"%{kw}%"))
            filters.append(Article.summary.ilike(f"%{kw}%"))
            
        if filters:
            query = query.filter(or_(*filters))
            
        results = query.limit(3).all()
        
        if not results:
            return "NO DUPLICATES. You may proceed with this topic."
            
        output = "⚠️ DUPLICATE FOUND! You have already covered this topic recently:\n"
        for art in results:
            output += f"- '{art.title}' ({art.timestamp.strftime('%Y-%m-%d')})\n"
            
        output += "\nACTION REQUIRED: Please choose a DIFFERENT topic or angle."
        return output
        
    except Exception as e:
        return f"Error checking duplicates: {str(e)}"
    finally:
        session.close()

check_duplicate_tool = check_duplicate_article

@tool("Backlog Full Access (Editorial Synthesizer)")
def backlog_full_access(query: str, mode: str = "semantic") -> str:
    """
    UNRESTRICTED access to the entire article backlog for the Editorial Synthesizer.
    No date restrictions, no filters - searches ALL articles ever published.
    
    Args:
        query: Search query for semantic or keyword search
        mode: "semantic" (default) or "keyword" or "all" (returns everything)
    
    Returns:
        Comprehensive results from the entire backlog with metadata
    """
    session = SessionLocal()
    try:
        if mode == "all":
            # Return ALL articles (limited to 100 for sanity)
            results = session.query(Article).order_by(Article.timestamp.desc()).limit(100).all()
            
            output = f"📚 FULL BACKLOG ({len(results)} most recent articles):\\n\\n"
            for art in results:
                output += f"• [{art.id}] {art.title}\\n"
                output += f"  Date: {art.timestamp} | Category: {art.category} | Source: {art.source}\\n"
                output += f"  Summary: {art.summary[:200]}...\\n\\n"
            return output
        
        elif mode == "semantic":
            # Semantic search across entire backlog
            vector_db = get_vector_db()
            
            if vector_db is None:
                return f"⚠️ Vector DB unavailable. Falling back to keyword mode.\\n\\n{backlog_full_access(query, mode='keyword')}"
            
            results = vector_db.search(query, limit=10)
            
            if not results:
                return "No results found in backlog."
            
            output = f"🔍 BACKLOG SEMANTIC SEARCH ({len(results)} results for '{query}'):\\n\\n"
            for result in results:
                payload = result.get("payload", {})
                score = result.get("score", 0)
                similarity_pct = int(score * 100)
                
                output += f"• [{result['id']}] {payload.get('title', 'Untitled')}\\n"
                output += f"  Similarity: {similarity_pct}% | Category: {payload.get('category', 'Unknown')}\\n"
                output += f"  Content: {payload.get('content', '')[:200]}...\\n\\n"
            
            return output
        
        else:  # keyword mode
            results = session.query(Article).filter(
                or_(
                    Article.title.ilike(f"%{query}%"),
                    Article.summary.ilike(f"%{query}%")
                )
            ).order_by(Article.timestamp.desc()).limit(10).all()
            
            if not results:
                return f"No articles found matching '{query}' in backlog."
            
            output = f"📚 BACKLOG KEYWORD SEARCH ({len(results)} results for '{query}'):\\n\\n"
            for art in results:
                output += f"• [{art.id}] {art.title}\\n"
                output += f"  Date: {art.timestamp} | Category: {art.category}\\n"
                output += f"  Summary: {art.summary[:200]}...\\n\\n"
            
            return output
            
    except Exception as e:
        return f"❌ Error accessing backlog: {str(e)}"
    finally:
        session.close()

@tool("Get Editor's Daily Assignments")
def get_editor_assignments() -> str:
    """
    Retrieves the Editor-in-Chief's daily assignments for all specialist agents.
    Returns today's assignments with headlines and instructions.
    Used by Editorial Synthesizer to select a theme.
    """
    try:
        import json
        import os
        from datetime import datetime
        
        assignments_file = "daily_assignments.json"
        
        if not os.path.exists(assignments_file):
            return "❌ No assignments found. Editor has not run yet today."
        
        with open(assignments_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # Check if assignments are from today
        today_str = datetime.now().strftime("%Y-%m-%d")
        file_date = data.get("date", "")
        
        if file_date != today_str:
            return f"⚠️ Assignments are stale (from {file_date}, today is {today_str}). Wait for Editor to run."
        
        output = f"📋 EDITOR'S DAILY ASSIGNMENTS ({file_date}):\\n\\n"
        
        for agent_name, assignment in data.items():
            if agent_name in ["date", "updated_at"]:
                continue
            
            if isinstance(assignment, dict):
                headline = assignment.get("headline", "")
                instruction = assignment.get("instruction", "")
                output += f"### {agent_name.upper()}\\n"
                output += f"**Headline**: {headline}\\n"
                output += f"**Instruction**: {instruction}\\n\\n"
            elif isinstance(assignment, str):
                output += f"### {agent_name.upper()}\\n"
                output += f"{assignment}\\n\\n"
        
        return output
        
    except Exception as e:
        return f"❌ Error reading assignments: {str(e)}"

@tool("Extract Trending Themes")
def extract_trending_themes(days_back: int = 7) -> str:
    """
    Analyzes recent articles to extract trending technical themes.
    Returns top themes with article counts and keywords.
    
    Args:
        days_back: Number of days to look back (default 7)
    """
    session = SessionLocal()
    try:
        from datetime import datetime, timedelta
        from collections import Counter
        import re
        
        cutoff_date = datetime.utcnow() - timedelta(days=days_back)
        
        articles = session.query(Article).filter(
            Article.timestamp >= cutoff_date
        ).all()
        
        if not articles:
            return f"No articles found in the last {days_back} days."
        
        # Extract keywords and themes
        theme_counter = Counter()
        keyword_counter = Counter()
        
        for article in articles:
            text = f"{article.title} {article.summary}".lower()
            
            # Extract potential themes (multi-word patterns)
            themes = re.findall(r'\\b(\\w+\\s+\\w+\\s+ai|ai\\s+\\w+\\s+\\w+|\\w+\\s+learning|quantum\\s+\\w+)\\b', text)
            theme_counter.update(themes)
            
            # Extract tech keywords
            keywords = re.findall(r'\\b(gpt|claude|gemini|llm|transformer|diffusion|gan|cnn|bert|vision|multimodal|agent|rag|fine-tuning)\\b', text)
            keyword_counter.update(keywords)
        
        output = f"📊 TRENDING THEMES (Last {days_back} days, {len(articles)} articles):\\n\\n"
        
        output += "**Top Themes:**\\n"
        for theme, count in theme_counter.most_common(10):
            output += f"  • {theme}: {count} mentions\\n"
        
        output += "\\n**Top Keywords:**\\n"
        for keyword, count in keyword_counter.most_common(10):
            output += f"  • {keyword}: {count} mentions\\n"
        
        return output
        
    except Exception as e:
        return f"❌ Error extracting themes: {str(e)}"
    finally:
        session.close()

# Export new tools
backlog_full_access_tool = backlog_full_access
editor_assignments_tool = get_editor_assignments
trending_themes_tool = extract_trending_themes

@tool("Backlog Cluster Analysis")
def backlog_cluster_tool(topic: str) -> str:
    """
    Analyzes the backlog for a specific topic and groups results into semantic clusters.
    Use this to build a 'map' of what we know about a topic.
    
    Args:
        topic: The broad topic to analyze (e.g. "Generative Biology")
        
    Returns:
        Structured clusters of articles with IDs and relationships.
    """
    try:
        vector_db = get_vector_db()
        if not vector_db:
            return "❌ Vector DB unavailable."
            
        # Get more results for clustering
        results = vector_db.search(topic, limit=20)
        
        if not results:
            return f"No articles found for '{topic}'."
            
        # Simple clustering by category
        clusters = {}
        for res in results:
            payload = res.get("payload", {})
            category = payload.get("category", "Uncategorized")
            
            if category not in clusters:
                clusters[category] = []
                
            clusters[category].append({
                "id": res["id"],
                "title": payload.get("title", "Untitled"),
                "score": res.get("score", 0)
            })
            
        output = f"🗺️ TOPIC MAP: '{topic}'\\n\\n"
        
        for category, items in clusters.items():
            output += f"## Cluster: {category} ({len(items)} articles)\\n"
            for item in items:
                similarity = int(item['score'] * 100)
                output += f"- [ID: {item['id']}] {item['title']} ({similarity}% match)\\n"
            output += "\\n"
            
        return output
        
    except Exception as e:
        return f"❌ Error clustering backlog: {str(e)}"

@tool("Deep Read Article")
def deep_read_tool(article_id: int) -> str:
    """
    Retrieves the FULL content and metadata of a specific article by ID.
    Use this to 'read' a paper or report in detail after finding it in the backlog.
    
    Args:
        article_id: The integer ID of the article to read.
    """
    session = SessionLocal()
    try:
        article = session.query(Article).filter(Article.id == article_id).first()
        
        if not article:
            return f"❌ Article ID {article_id} not found."
            
        output = f"📄 DEEP READ REPORT (ID: {article.id})\\n"
        output += f"Title: {article.title}\\n"
        output += f"Source: {article.source} | Date: {article.timestamp}\\n"
        output += f"Category: {article.category}\\n"
        output += "-" * 40 + "\\n"
        output += f"SUMMARY:\\n{article.summary}\\n"
        output += "-" * 40 + "\\n"
        output += f"FULL CONTENT (Agent Result):\\n{article.agent_result}\\n"
        
        return output
        
    except Exception as e:
        return f"❌ Error reading article: {str(e)}"
    finally:
        session.close()

# Export new tools
backlog_cluster_tool = backlog_cluster_tool
deep_read_tool = deep_read_tool
