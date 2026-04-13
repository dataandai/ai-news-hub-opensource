import praw
from praw.models import Submission, Comment
import os
import time
from datetime import datetime, timedelta
from crewai_tools import BaseTool

class RedditMonitorTool(BaseTool):
    name: str = "Monitor Reddit Subreddits"
    description: str = """
    Monitors specific AI-related subreddits for trending discussions and opportunities to share content.
    Returns a list of hot posts from targeted subreddits.
    """
    
    def __init__(self):
        super().__init__()
        self.reddit = praw.Reddit(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            user_agent=os.getenv("REDDIT_USER_AGENT", "AINewsPortal/1.0"),
            username=os.getenv("REDDIT_USERNAME"),
            password=os.getenv("REDDIT_PASSWORD")
        )
    
    def _run(self, subreddits: str = "artificial,MachineLearning,LocalLLaMA") -> str:
        """Monitor subreddits and return hot posts"""
        try:
            results = []
            for sub_name in subreddits.split(','):
                subreddit = self.reddit.subreddit(sub_name.strip())
                
                # Get hot posts from the last 24 hours
                for post in subreddit.hot(limit=10):
                    age_hours = (datetime.utcnow() - datetime.fromtimestamp(post.created_utc)).total_seconds() / 3600
                    
                    if age_hours < 24:
                        results.append({
                            "subreddit": sub_name,
                            "title": post.title,
                            "url": f"https://reddit.com{post.permalink}",
                            "score": post.score,
                            "num_comments": post.num_comments,
                            "id": post.id
                        })
            
            return str(results[:20])  # Top 20 posts
        except Exception as e:
            return f"Error monitoring Reddit: {str(e)}"


class RedditPostTool(BaseTool):
    name: str = "Post to Reddit"
    description: str = """
    Posts a link or text to a specific subreddit. 
    Use this carefully and only for relevant, high-quality content to avoid spam.
    Input should be: subreddit_name,title,url (or text for self-post)
    """
    
    def __init__(self):
        super().__init__()
        self.reddit = praw.Reddit(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            user_agent=os.getenv("REDDIT_USER_AGENT", "AINewsPortal/1.0"),
            username=os.getenv("REDDIT_USERNAME"),
            password=os.getenv("REDDIT_PASSWORD")
        )
    
    def _run(self, input_str: str) -> str:
        """Post to Reddit"""
        try:
            parts = input_str.split(',', 2)
            if len(parts) < 3:
                return "Error: Invalid input format. Expected: subreddit,title,url_or_text"
            
            subreddit_name, title, content = parts
            subreddit = self.reddit.subreddit(subreddit_name.strip())
            
            # Check if URL or text
            if content.strip().startswith('http'):
                submission = subreddit.submit(title.strip(), url=content.strip())
            else:
                submission = subreddit.submit(title.strip(), selftext=content.strip())
            
            return f"Posted successfully! URL: https://reddit.com{submission.permalink}"
        except Exception as e:
            return f"Error posting to Reddit: {str(e)}"


class RedditCommentTool(BaseTool):
    name: str = "Reply to Reddit Comment"
    description: str = """
    Replies to a specific Reddit comment or post with a thoughtful, helpful response.
    Input should be: post_id,comment_text
    """
    
    def __init__(self):
        super().__init__()
        self.reddit = praw.Reddit(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            user_agent=os.getenv("REDDIT_USER_AGENT", "AINewsPortal/1.0"),
            username=os.getenv("REDDIT_USERNAME"),
            password=os.getenv("REDDIT_PASSWORD")
        )
    
    def _run(self, input_str: str) -> str:
        """Reply to a Reddit post or comment"""
        try:
            parts = input_str.split(',', 1)
            if len(parts) < 2:
                return "Error: Invalid input. Expected: post_id,comment_text"
            
            post_id, comment_text = parts
            submission = self.reddit.submission(id=post_id.strip())
            
            # Add delay to avoid spam detection (3-5 minutes)
            time.sleep(180)  # 3 minutes delay
            
            comment = submission.reply(comment_text.strip())
            return f"Replied successfully! URL: https://reddit.com{comment.permalink}"
        except Exception as e:
            return f"Error replying to Reddit: {str(e)}"
