"""
Editorial Agent Tools - Wrappers for specialist agents to be used as tools
by the Editorial Synthesizer Agent.

Each tool wraps a specialist agent crew and allows it to be invoked programmatically.
"""

import json
from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field


class AgentInvocationInput(BaseModel):
    """Input schema for agent invocation"""
    topic: str = Field(..., description="The specific topic/theme for the agent to research and write about")


class MedicalAIAgentTool(BaseTool):
    name: str = "Invoke Medical AI Agent"
    description: str = """
    Invokes the Medical AI specialist agent to research and write an article about a medical/healthcare AI topic.
    The agent will search PubMed, bioRxiv, medRxiv, and other medical sources.
    Returns a complete article with citations and knowledge graph.
    Use this when you need a medical/healthcare perspective on an AI development.
    """
    args_schema: Type[BaseModel] = AgentInvocationInput
    
    def _run(self, topic: str) -> str:
        """Invoke Medical AI agent"""
        try:
            from agents.medical_ai_crew import MedicalAICrew
            print(f"🏥 Invoking Medical AI Agent with topic: {topic}")
            crew = MedicalAICrew(topic=topic)
            result = crew.run()
            return str(result)
        except Exception as e:
            return f"❌ Medical AI Agent failed: {str(e)}"


class ChemistryAgentTool(BaseTool):
    name: str = "Invoke Chemistry Agent"
    description: str = """
    Invokes the Chemistry specialist agent to research and write about chemistry/materials science AI topics.
    The agent searches ChemRxiv, RSC, ACS, and other chemistry sources.
    Returns a complete article with citations and knowledge graph.
    Use this when you need a chemistry/materials science perspective.
    """
    args_schema: Type[BaseModel] = AgentInvocationInput
    
    def _run(self, topic: str) -> str:
        """Invoke Chemistry agent"""
        try:
            from agents.chemistry_crew import ChemistryCrew
            print(f"⚗️ Invoking Chemistry Agent with topic: {topic}")
            crew = ChemistryCrew(topic=topic)
            result = crew.run()
            return str(result)
        except Exception as e:
            return f"❌ Chemistry Agent failed: {str(e)}"


class SocialScienceAgentTool(BaseTool):
    name: str = "Invoke Social Science Agent"
    description: str = """
    Invokes the Social Science specialist agent to research AI's impact on society, psychology, economics.
    The agent searches SocArXiv, PsyArXiv, and social science sources.
    Returns a complete article with citations and knowledge graph.
    Use this when you need a social/psychological perspective on AI developments.
    """
    args_schema: Type[BaseModel] = AgentInvocationInput
    
    def _run(self, topic: str) -> str:
        """Invoke Social Science agent"""
        try:
            from agents.social_science_crew import SocialScienceCrew
            print(f"👥 Invoking Social Science Agent with topic: {topic}")
            crew = SocialScienceCrew(topic=topic)
            result = crew.run()
            return str(result)
        except Exception as e:
            return f"❌ Social Science Agent failed: {str(e)}"


class ScienceAgentTool(BaseTool):
    name: str = "Invoke Science Agent"
    description: str = """
    Invokes the Science specialist agent to research AI in physics, climate, earth science, biology.
    The agent searches arXiv (physics sections), Nature, Science, and other sources.
    Returns a complete article with citations and knowledge graph.
    Use this when you need a natural sciences perspective.
    """
    args_schema: Type[BaseModel] = AgentInvocationInput
    
    def _run(self, topic: str) -> str:
        """Invoke Science agent"""
        try:
            from agents.science_crew import ScienceCrew
            print(f"🔬 Invoking Science Agent with topic: {topic}")
            crew = ScienceCrew(topic=topic)
            result = crew.run()
            return str(result)
        except Exception as e:
            return f"❌ Science Agent failed: {str(e)}"


class CodingAgentTool(BaseTool):
    name: str = "Invoke Coding Agent"
    description: str = """
    Invokes the Coding specialist agent to research AI development tools, frameworks, repositories.
    The agent searches GitHub, Stack Overflow, tech blogs, and documentation.
    Returns a complete article with code examples and citations.
    Use this when you need a software development/engineering perspective.
    """
    args_schema: Type[BaseModel] = AgentInvocationInput
    
    def _run(self, topic: str) -> str:
        """Invoke Coding agent"""
        try:
            from agents.coding_crew import CodingCrew
            print(f"💻 Invoking Coding Agent with topic: {topic}")
            crew = CodingCrew(topic=topic)
            result = crew.run()
            return str(result)
        except Exception as e:
            return f"❌ Coding Agent failed: {str(e)}"


class ArxivAgentTool(BaseTool):
    name: str = "Invoke ArXiv Agent"
    description: str = """
    Invokes the ArXiv specialist agent to research theoretical CS and ML research.
    The agent searches arXiv (CS.AI, CS.LG, CS.CL sections) for cutting-edge papers.
    Returns a complete article with citations and knowledge graph.
    Use this when you need a theoretical/research ML perspective.
    """
    args_schema: Type[BaseModel] = AgentInvocationInput
    
    def _run(self, topic: str) -> str:
        """Invoke ArXiv agent"""
        try:
            from agents.arxiv_crew import ArxivCrew
            print(f"📄 Invoking ArXiv Agent with topic: {topic}")
            crew = ArxivCrew(topic=topic)
            result = crew.run()
            return str(result)
        except Exception as e:
            return f"❌ ArXiv Agent failed: {str(e)}"


class ChinaAIAgentTool(BaseTool):
    name: str = "Invoke China AI Agent"
    description: str = """
    Invokes the China AI specialist agent to research Chinese AI developments, chips, research.
    The agent searches Chinese sources (DeepSeek, Alibaba DAMO, Baidu, Tencent, Huawei).
    Returns a complete article with citations and knowledge graph.
    Use this when you need a Chinese/Eastern AI perspective.
    """
    args_schema: Type[BaseModel] = AgentInvocationInput
    
    def _run(self, topic: str) -> str:
        """Invoke China AI agent"""
        try:
            from agents.china_ai_crew import ChinaAICrew
            print(f"🇨🇳 Invoking China AI Agent with topic: {topic}")
            crew = ChinaAICrew(topic=topic)
            result = crew.run()
            return str(result)
        except Exception as e:
            return f"❌ China AI Agent failed: {str(e)}"


class NorthAmericaAgentTool(BaseTool):
    name: str = "Invoke North America Research Agent"
    description: str = """
    Invokes the North America specialist agent to research US/Canada AI developments, policy, startups.
    The agent searches US/Canadian sources (OpenAI, Anthropic, Google, Meta, academic institutions).
    Returns a complete article with citations and knowledge graph.
    Use this when you need a North American AI perspective.
    """
    args_schema: Type[BaseModel] = AgentInvocationInput
    
    def _run(self, topic: str) -> str:
        """Invoke North America agent"""
        try:
            from agents.north_america_research_crew import NorthAmericaResearchCrew
            print(f"🇺🇸 Invoking North America Research Agent with topic: {topic}")
            crew = NorthAmericaResearchCrew(topic=topic)
            result = crew.run()
            return str(result)
        except Exception as e:
            return f"❌ North America Agent failed: {str(e)}"


# Export all tools for easy import
__all__ = [
    'MedicalAIAgentTool',
    'ChemistryAgentTool',
    'SocialScienceAgentTool',
    'ScienceAgentTool',
    'CodingAgentTool',
    'ArxivAgentTool',
    'ChinaAIAgentTool',
    'NorthAmericaAgentTool',
]
