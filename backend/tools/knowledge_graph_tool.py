from typing import List, Dict, Optional, Type
import json
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

class KnowledgeGraphSchema(BaseModel):
    operation: str = Field(..., description="Operation to perform: 'add_node', 'add_edge', 'get_graph', 'summary'")
    label: Optional[str] = Field(None, description="Label for the node (required for add_node)")
    type: Optional[str] = Field("concept", description="Type of node: 'paper', 'concept', 'author', 'metric'")
    source: Optional[str] = Field(None, description="Source node ID (required for add_edge)")
    target: Optional[str] = Field(None, description="Target node ID (required for add_edge)")
    relation: Optional[str] = Field(None, description="Relationship label (required for add_edge)")
    metadata: Optional[str] = Field("{}", description="JSON string of additional metadata")
    graph_id: str = Field("current", description="ID of the graph to modify")

class KnowledgeGraphTool(BaseTool):
    name: str = "Build Knowledge Graph"
    description: str = """
    Use this tool to build a working memory of your research.
    Add papers (nodes) and concepts (nodes) and link them (edges).
    This helps you organize 30-40 references and visualize connections.
    
    Operations:
    - add_node: Add a paper or concept.
    - add_edge: Link two nodes.
    - get_graph: View current graph.
    """
    args_schema: Type[BaseModel] = KnowledgeGraphSchema
    
    # We use a class-level dictionary to store graphs for running agents
    # Key = agent_id or topic (simplified for now, we'll use a singleton pattern or context)
    _graphs: Dict[str, Dict] = {}
    
    def _run(self, operation: str, label: str = "", type: str = "concept", 
             source: str = "", target: str = "", relation: str = "", 
             metadata: str = "{}", graph_id: str = "current") -> str:
        
        if graph_id not in self._graphs:
            self._graphs[graph_id] = {"nodes": [], "edges": []}
            
        graph = self._graphs[graph_id]
        
        if operation == "add_node":
            # Check if node exists
            if any(n['id'] == label for n in graph['nodes']):
                return f"Node '{label}' already exists."
            
            try:
                meta = json.loads(metadata)
            except:
                meta = {"info": metadata}
                
            node = {
                "id": label,
                "label": label,
                "type": type, # 'paper', 'concept', 'author', 'metric'
                **meta
            }
            graph['nodes'].append(node)
            return f"Added node: {label} ({type})"
            
        elif operation == "add_edge":
            # Check if edge exists
            if any(e['source'] == source and e['target'] == target for e in graph['edges']):
                return f"Edge {source} -> {target} already exists."
                
            edge = {
                "source": source,
                "target": target,
                "relation": relation
            }
            graph['edges'].append(edge)
            return f"Added edge: {source} --[{relation}]--> {target}"
            
        elif operation == "get_graph":
            return json.dumps(graph, indent=2)
            
        elif operation == "summary":
            return f"Graph has {len(graph['nodes'])} nodes and {len(graph['edges'])} edges."
            
        return "Invalid operation. Use add_node, add_edge, or get_graph."

    def get_graph_json(self, graph_id: str = "current") -> Dict:
        return self._graphs.get(graph_id, {"nodes": [], "edges": []})
