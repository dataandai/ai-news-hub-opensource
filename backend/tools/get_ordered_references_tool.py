import json
from crewai.tools import BaseTool
from pydantic import BaseModel
from .reference_registry import get_ordered_references

class GetOrderedReferencesInput(BaseModel):
    pass

class GetOrderedReferencesTool(BaseTool):
    name: str = "Get Ordered References"
    description: str = "Retrieve the prioritized list of up to 20 verified references for citation. Returns a JSON string with an array of reference objects (source, url, title, priority)."
    args_schema: type = GetOrderedReferencesInput

    def _run(self) -> str:
        refs = get_ordered_references()
        return json.dumps(refs, ensure_ascii=False)

# Export tool instance
get_ordered_references_tool = GetOrderedReferencesTool()
