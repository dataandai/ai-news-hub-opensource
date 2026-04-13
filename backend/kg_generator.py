import json
import os
import re
from typing import Dict, List, Optional
from crewai import Agent, Task, Crew
from database import get_db, Article
from sqlalchemy.orm import Session
from model_config import get_model_config

# Define LLM
llm = get_model_config()


def extract_references_from_article(article_content: str) -> List[Dict]:
    """
    Extracts verified references from the article's ## References section.
    Returns a list of dicts with title and url.
    """
    references = []
    
    # Find the ## References section
    ref_match = re.search(r'##\s*References\s*\n(.*?)(?:\n##|\Z)', article_content, re.DOTALL | re.IGNORECASE)
    
    if not ref_match:
        print("⚠️ No ## References section found in article")
        return references
    
    ref_section = ref_match.group(1)
    
    # Extract markdown links: [Title](URL) or plain URLs
    # Pattern 1: Markdown links [text](url)
    markdown_links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', ref_section)
    for title, url in markdown_links:
        references.append({
            "title": title.strip(),
            "url": url.strip()
        })
    
    # Pattern 2: Plain URLs that weren't in markdown format
    plain_urls = re.findall(r'(?<!\()https?://[^\s\)]+', ref_section)
    for url in plain_urls:
        # Check if this URL is already captured
        if not any(ref['url'] == url for ref in references):
            # Try to extract domain as title
            domain_match = re.search(r'https?://(?:www\.)?([^/]+)', url)
            title = domain_match.group(1) if domain_match else url[:50]
            references.append({
                "title": title,
                "url": url.strip()
            })
    
    print(f"📚 Extracted {len(references)} references from article")
    return references


def generate_knowledge_graph_from_text(content: str, title: str) -> Optional[Dict]:
    """
    Generates a knowledge graph from raw text content.
    Returns the KG data as a dict (not saved to DB).
    Used by EditorialGrandmaster for custom content.
    """
    print(f"🧠 Generating Knowledge Graph from text for '{title[:50]}...'")
    
    if not content or len(content) < 100:
        print("⚠️ Content too short for KG generation")
        return None
    
    # Extract references from content
    references = extract_references_from_article(content)
    
    # Format references for LLM
    references_text = ""
    if references:
        for i, ref in enumerate(references, 1):
            references_text += f"{i}. [{ref['title']}]({ref['url']})\n"
    else:
        references_text = "No explicit references found in content."
    
    # Define Agent & Task
    kg_agent = Agent(
        role="Knowledge Graph Architect",
        goal="Create a knowledge graph visualization from article content",
        backstory="""You are an expert in data visualization and knowledge representation.
        Your job is to create a connected graph showing relationships between the topic,
        key concepts mentioned, and any sources cited.
        You output STRICT JSON format compatible with react-force-graph.""",
        allow_delegation=False,
        llm=llm,
        verbose=False
    )

    kg_task = Task(
        description=f"""
        Analyze the following content and create a Knowledge Graph:

        TITLE: {title}
        
        CONTENT (first 2000 chars):
        {content[:2000]}...
        
        REFERENCES (if any):
        {references_text}

        Create a Knowledge Graph that visualizes this content's structure.
        
        Nodes should represent:
        - The Main Topic (Group: "topic") - central node
        - Key Concepts (Group: "concept") - max 8-10
        - Sources if found (Group: "source")
        - Key Findings (Group: "finding") - max 3-5

        Links should represent relationships like:
        - "discusses" (topic -> concept)
        - "cites" (topic/finding -> source)
        - "supports" (source -> finding)
        - "related_to" (concept -> concept)

        OUTPUT FORMAT (STRICT JSON):
        {{
            "nodes": [
                {{"id": "topic_main", "label": "{title[:40]}", "group": "topic", "url": null}},
                {{"id": "concept_1", "label": "Key Concept", "group": "concept", "url": null}},
                ...
            ],
            "links": [
                {{"source": "topic_main", "target": "concept_1", "label": "discusses"}},
                ...
            ]
        }}
        
        Rules:
        1. The title should be the central "topic" node.
        2. Limit to 15-25 nodes total for clarity.
        3. Ensure all source and target IDs exist in the nodes list.
        4. Output ONLY valid JSON, no markdown code blocks.
        """,
        agent=kg_agent,
        expected_output="JSON object with nodes and links"
    )

    crew = Crew(
        agents=[kg_agent],
        tasks=[kg_task],
        verbose=False
    )

    try:
        result = crew.kickoff()
        
        # Parse result
        res_str = str(result)
        if "```json" in res_str:
            res_str = res_str.split("```json")[1].split("```")[0]
        elif "```" in res_str:
            res_str = res_str.split("```")[1].split("```")[0]
            
        kg_data = json.loads(res_str.strip())
        
        # Verify structure
        if "nodes" not in kg_data or "links" not in kg_data:
            raise ValueError("Invalid KG structure - missing nodes or links")
        
        print(f"✅ Knowledge Graph generated with {len(kg_data['nodes'])} nodes")
        return kg_data
        
    except Exception as e:
        print(f"❌ KG generation failed: {e}")
        return None


def generate_knowledge_graph(article_id: int, topic: str):
    """
    Generates a knowledge graph for the given article using VERIFIED REFERENCES from the article.
    Updates the article in the database with the generated graph JSON.
    """
    print(f"🧠 Generating Knowledge Graph for article {article_id} (Topic: {topic})...")
    
    # 1. Get Article from Database
    db: Session = next(get_db())
    article = db.query(Article).filter(Article.id == article_id).first()
    
    if not article:
        print(f"❌ Article {article_id} not found in DB")
        return
    
    # 2. Extract verified references from article content
    article_content = article.summary or ""
    references = extract_references_from_article(article_content)
    
    if not references:
        print(f"⚠️ No references found in article {article_id}. Skipping KG generation.")
        return
    
    # Format references for LLM
    references_text = ""
    for i, ref in enumerate(references, 1):
        references_text += f"{i}. [{ref['title']}]({ref['url']})\n"

    # 3. Define Agent & Task
    kg_agent = Agent(
        role="Knowledge Graph Architect",
        goal="Create a knowledge graph visualization from article and its verified references",
        backstory="""You are an expert in data visualization and knowledge representation.
        Your job is to create a connected graph showing relationships between the article's topic,
        key concepts mentioned, and the VERIFIED sources cited in the article.
        You output STRICT JSON format compatible with react-force-graph.""",
        allow_delegation=False,
        llm=llm,
        verbose=True
    )

    kg_task = Task(
        description=f"""
        Analyze the following article and its VERIFIED REFERENCES:

        ARTICLE TITLE: {article.title}
        
        ARTICLE TOPIC: {topic}
        
        ARTICLE SUMMARY (first 1000 chars):
        {article_content[:1000]}...
        
        VERIFIED REFERENCES (from the article's ## References section):
        {references_text}

        Create a Knowledge Graph that visualizes this article's knowledge structure.
        
        IMPORTANT: Only use the VERIFIED REFERENCES listed above as source nodes.
        Do NOT invent or hallucinate any sources.
        
        Nodes should represent:
        - The Main Topic (Group: "topic") - central node
        - Key Concepts from the article (Group: "concept") - max 8-10
        - Verified Sources from References (Group: "source") - use exact titles from references
        - Key Findings or Claims (Group: "finding") - max 3-5

        Links should represent relationships like:
        - "cites" (topic/finding -> source)
        - "discusses" (topic -> concept)
        - "supports" (source -> finding)
        - "related_to" (concept -> concept)

        OUTPUT FORMAT (STRICT JSON):
        {{
            "nodes": [
                {{"id": "topic_main", "label": "{article.title[:40]}", "group": "topic", "url": null}},
                {{"id": "source_1", "label": "Source Title", "group": "source", "url": "https://..."}},
                {{"id": "concept_1", "label": "Key Concept", "group": "concept", "url": null}},
                ...
            ],
            "links": [
                {{"source": "topic_main", "target": "source_1", "label": "cites"}},
                ...
            ]
        }}
        
        Rules:
        1. The article title should be the central "topic" node.
        2. ONLY use sources from the VERIFIED REFERENCES list - include their URLs.
        3. Limit to 15-25 nodes total for clarity.
        4. Ensure all source and target IDs exist in the nodes list.
        5. Source nodes MUST have their actual URL from the references.
        6. Group colors: topic (red), concept (blue), source (green), finding (orange).
        """,
        agent=kg_agent,
        expected_output="JSON object with nodes and links"
    )

    crew = Crew(
        agents=[kg_agent],
        tasks=[kg_task],
        verbose=True
    )

    result = crew.kickoff()
    
    # 4. Parse and Save
    try:
        # Clean result string
        res_str = str(result)
        if "```json" in res_str:
            res_str = res_str.split("```json")[1].split("```")[0]
        elif "```" in res_str:
            res_str = res_str.split("```")[1].split("```")[0]
            
        kg_data = json.loads(res_str)
        
        # Verify structure
        if "nodes" not in kg_data or "links" not in kg_data:
            raise ValueError("Invalid KG structure")
        
        # Validate that source nodes have URLs from our references
        ref_urls = {ref['url'] for ref in references}
        for node in kg_data.get("nodes", []):
            if node.get("group") == "source" and node.get("url"):
                if node["url"] not in ref_urls:
                    print(f"⚠️ Warning: Source URL not in verified references: {node['url'][:50]}")

        # Save to DB
        article.knowledge_graph = json.dumps(kg_data)
        db.commit()
        print(f"✅ Knowledge Graph saved for article {article_id} with {len(kg_data['nodes'])} nodes")
            
    except Exception as e:
        print(f"❌ Failed to generate/save KG: {e}")
    finally:
        db.close()

