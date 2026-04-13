from crewai import Agent, Task, Crew
from tools.reddit_tools import RedditMonitorTool, RedditPostTool, RedditCommentTool
from tools.date_tools import get_current_date_tool
import os
from datetime import datetime
from model_config import get_model_config

class RedditCrew:
    def __init__(self):
        self.llm = get_model_config("reddit")
        try:
            self.current_date = get_current_date_tool()
            print(f"📅 Current date fetched: {self.current_date}")
        except:
            self.current_date = datetime.now().strftime("%Y %B %d")
    
    def run(self, article_title: str, article_url: str, article_summary: str):
        """
        Run the Reddit Community Manager to engage with AI communities
        
        Args:
            article_title: Title of the article to potentially share
            article_url: URL of the article
            article_summary: Brief summary of the article
        """
        
        # Define agents
        community_monitor = Agent(
            role="Reddit Community Monitor",
            goal="Monitor AI-related subreddits for trending discussions and engagement opportunities",
            backstory=f"""You are an expert community manager who understands Reddit culture.
            
            TODAY IS {self.current_date}.
            
            You monitor r/artificial, r/MachineLearning, r/LocalLLaMA, and r/singularity for trending AI discussions.
            You identify opportunities where our content would add genuine value WITHOUT being spammy.
            
            🚨 CRITICAL: Only focus on discussions from the LAST 10 DAYS. Ignore older threads.""",
            tools=[RedditMonitorTool()],
            llm=self.llm,
            verbose=True
        )
        
        community_engager = Agent(
            role="Reddit Community Engager",
            goal="Share relevant articles and engage in discussions authentically",
            backstory="""You are a helpful AI enthusiast who genuinely contributes to Reddit discussions.
            You NEVER spam. You only post when the content is highly relevant and adds value.
            You write casual, conversational comments that fit Reddit's tone.
            You wait appropriate time delays between posts (minimum 3 hours).
            
            GUARDRAILS:
            - Never post the same link more than once per day
            - Never comment on posts older than 48 hours
            - Always add context, don't just drop links
            - Be conversational and humble
            - If someone criticizes, acknowledge and respond thoughtfully
            - Maximum 2 posts per day across all subreddits
            """,
            tools=[RedditPostTool(), RedditCommentTool()],
            llm=self.llm,
            verbose=True
        )
        
        # Define tasks
        monitor_task = Task(
            description=f"""
            Monitor the following subreddits: r/artificial, r/MachineLearning, r/LocalLLaMA, r/singularity
            
            Find:
            1. Hot discussions in the last 24 hours
            2. Posts where our article would be relevant and valuable
            3. Opportunities for thoughtful engagement
            
            Article to consider sharing:
            Title: {article_title}
            Summary: {article_summary}
            
            Return a structured analysis of the best opportunities.
            """,
            agent=community_monitor,
            expected_output="A JSON list of relevant Reddit posts with engagement recommendations"
        )
        
        engage_task = Task(
            description=f"""
            Based on the monitoring report:
            
            1. IF there are 1-2 highly relevant opportunities, craft a post or comment
            2. The post should:
               - Have a casual, informative title
               - Include context (not just a link dump)
               - Fit the subreddit's culture
            
            3. IF there are no good opportunities, respond with: NO_ACTION_NEEDED
            
            Article details:
            Title: {article_title}
            URL: {article_url}  
            Summary: {article_summary}
            
            IMPORTANT CONSTRAINTS:
            - Only post if there's a perfect fit (high relevance score)
            - Add at least 2-3 sentences of context
            - Use a conversational tone
            """,
            agent=community_engager,
            expected_output="A summary of actions taken (post/comment URLs) or NO_ACTION_NEEDED",
            context=[monitor_task]
        )
        
        # Create crew
        crew = Crew(
            agents=[community_monitor, community_engager],
            tasks=[monitor_task, engage_task],
            verbose=True
        )
        
        # Execute
        result = crew.kickoff()
        return result
