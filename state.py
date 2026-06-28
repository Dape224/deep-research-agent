from typing import List, Annotated
from typing_extensions import TypedDict

class GraphState(TypedDict):
    
    user_query: str
    user_email: str
    search_queries: List[str]
    scraped_urls: List[str]
    raw_research: str
    current_draft: str               
    critic_feedback: str             
    loop_count: int                  
    is_complete: bool                
    pdf_path: str 
