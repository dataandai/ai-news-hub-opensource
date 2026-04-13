"""
Agent-as-Tool Wrappers

Wraps existing specialized crews as tools that can be called by other agents.
This enables the CustomResearchCrew to delegate research to domain experts.

IMPORTANT: These tools return JSON with both the article text AND the knowledge graph,
so the calling agent can merge the KG into the master knowledge graph.
"""

from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
import logging
import json

logger = logging.getLogger(__name__)


def _extract_kg_from_crew_result(result) -> dict:
    """Extract knowledge graph data from a crew result."""
    try:
        if isinstance(result, dict):
            # If result is already a dict, check for kg key
            return result.get('knowledge_graph', result.get('kg', {}))
        # Try to parse JSON from string result
        if isinstance(result, str) and '{' in result:
            import re
            # Look for JSON object in result
            match = re.search(r'\{[\s\S]*"nodes"[\s\S]*"links"[\s\S]*\}', str(result))
            if match:
                try:
                    return json.loads(match.group(0))
                except:
                    pass
    except Exception as e:
        logger.warning(f"Could not extract KG from crew result: {e}")
    return {}


class ChinaAIResearchInput(BaseModel):
    """Input schema for China AI research tool."""
    topic: str = Field(..., description="The specific China AI topic to research")


class ChinaAIResearchTool(BaseTool):
    name: str = "Research China AI Developments"
    description: str = (
        "Delegates research about Chinese AI developments to a specialized China AI analyst. "
        "Use this tool when the topic involves: Chinese AI companies (Baidu, Tencent, Alibaba, "
        "ByteDance, DeepSeek, Huawei), China AI regulation, or US-China AI competition. "
        "Returns JSON with 'content' and 'knowledge_graph' keys."
    )
    args_schema: Type[BaseModel] = ChinaAIResearchInput

    def _run(self, topic: str) -> str:
        try:
            from agents.china_ai_crew import ChinaAICrew
            crew = ChinaAICrew(topic=topic)
            result = crew.run()
            
            # Extract content and KG
            content = str(result.get('content', result)) if isinstance(result, dict) else str(result)
            kg = _extract_kg_from_crew_result(result)
            
            # Return as JSON for parsing by caller
            return json.dumps({
                "source_agent": "china_ai",
                "topic": topic,
                "content": content[:3000],  # Limit to avoid token overflow
                "knowledge_graph": kg
            })
        except Exception as e:
            logger.error(f"China AI research failed: {e}")
            return json.dumps({"error": str(e), "source_agent": "china_ai"})


class BusinessResearchInput(BaseModel):
    """Input schema for business research tool."""
    topic: str = Field(..., description="The business/market topic to research")


class BusinessResearchTool(BaseTool):
    name: str = "Research Business & Markets"
    description: str = (
        "Delegates research about AI business developments to a specialized business analyst. "
        "Use this tool when the topic involves: markets, investments, acquisitions, company strategies, "
        "funding, valuations, or business impact of AI. Returns JSON with 'content' and 'knowledge_graph' keys."
    )
    args_schema: Type[BaseModel] = BusinessResearchInput

    def _run(self, topic: str) -> str:
        try:
            from agents.business_crew import BusinessCrew
            # Extended date range for grand master delegation
            crew = BusinessCrew(topic=topic, extended_date_range=True)
            result = crew.run()
            
            content = str(result.get('content', result)) if isinstance(result, dict) else str(result)
            kg = _extract_kg_from_crew_result(result)
            
            return json.dumps({
                "source_agent": "business",
                "topic": topic,
                "content": content[:3000],
                "knowledge_graph": kg
            })
        except Exception as e:
            logger.error(f"Business research failed: {e}")
            return json.dumps({"error": str(e), "source_agent": "business"})


class ScienceResearchInput(BaseModel):
    """Input schema for science research tool."""
    topic: str = Field(..., description="The scientific topic to research")


class ScienceResearchTool(BaseTool):
    name: str = "Research Scientific Papers"
    description: str = (
        "Delegates research about scientific AI developments to a specialized science analyst. "
        "Use this tool when the topic involves: academic papers, research breakthroughs, "
        "new architectures, benchmarks, or technical innovations in AI/ML. "
        "Returns JSON with 'content' and 'knowledge_graph' keys."
    )
    args_schema: Type[BaseModel] = ScienceResearchInput

    def _run(self, topic: str) -> str:
        try:
            from agents.science_crew import ScienceCrew
            # Extended date range for grand master delegation
            crew = ScienceCrew(topic=topic, extended_date_range=True)
            result = crew.run()
            
            content = str(result.get('content', result)) if isinstance(result, dict) else str(result)
            kg = _extract_kg_from_crew_result(result)
            
            return json.dumps({
                "source_agent": "science",
                "topic": topic,
                "content": content[:3000],
                "knowledge_graph": kg
            })
        except Exception as e:
            logger.error(f"Science research failed: {e}")
            return json.dumps({"error": str(e), "source_agent": "science"})


class CodingResearchInput(BaseModel):
    """Input schema for coding research tool."""
    topic: str = Field(..., description="The coding/developer topic to research")


class CodingResearchTool(BaseTool):
    name: str = "Research Coding & Developer Tools"
    description: str = (
        "Delegates research about coding and developer topics to a specialized tech analyst. "
        "Use this tool when the topic involves: programming, developer tools, AI coding assistants, "
        "software engineering, or technical implementations. "
        "Returns JSON with 'content' and 'knowledge_graph' keys."
    )
    args_schema: Type[BaseModel] = CodingResearchInput

    def _run(self, topic: str) -> str:
        try:
            from agents.coding_crew import CodingCrew
            # Extended date range for grand master delegation
            crew = CodingCrew(topic=topic, extended_date_range=True)
            result = crew.run()
            
            content = str(result.get('content', result)) if isinstance(result, dict) else str(result)
            kg = _extract_kg_from_crew_result(result)
            
            return json.dumps({
                "source_agent": "coding",
                "topic": topic,
                "content": content[:3000],
                "knowledge_graph": kg
            })
        except Exception as e:
            logger.error(f"Coding research failed: {e}")
            return json.dumps({"error": str(e), "source_agent": "coding"})


class MedicalAIResearchInput(BaseModel):
    """Input schema for medical AI research tool."""
    topic: str = Field(..., description="The medical AI topic to research")


class MedicalAIResearchTool(BaseTool):
    name: str = "Research Medical AI"
    description: str = (
        "Delegates research about medical AI developments to a specialized medical analyst. "
        "Use this tool when the topic involves: healthcare AI, medical diagnostics, "
        "drug discovery, clinical AI, or biotech applications. "
        "Returns JSON with 'content' and 'knowledge_graph' keys."
    )
    args_schema: Type[BaseModel] = MedicalAIResearchInput

    def _run(self, topic: str) -> str:
        try:
            from agents.medical_ai_crew import MedicalAICrew
            # Extended date range for grand master delegation
            crew = MedicalAICrew(topic=topic, extended_date_range=True)
            result = crew.run()
            
            content = str(result.get('content', result)) if isinstance(result, dict) else str(result)
            kg = _extract_kg_from_crew_result(result)
            
            return json.dumps({
                "source_agent": "medical_ai",
                "topic": topic,
                "content": content[:3000],
                "knowledge_graph": kg
            })
        except Exception as e:
            logger.error(f"Medical AI research failed: {e}")
            return json.dumps({"error": str(e), "source_agent": "medical_ai"})


# Create instances for use in agents
china_ai_research_tool = ChinaAIResearchTool()
business_research_tool = BusinessResearchTool()
science_research_tool = ScienceResearchTool()
coding_research_tool = CodingResearchTool()
medical_ai_research_tool = MedicalAIResearchTool()

