import os
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from state import GraphState
from search_agent import browser_node         
from agent_writer import writer_and_critics  
from pdf_generator import generate_pdf_report  
from email_sender import send_pdf_email 

load_dotenv()

def router_edge(state: GraphState) -> str:
    """
    Conditional edge function. Reads the 'is_complete' flag 
    decided by your Mistral LLM to choose the next route.
    """
    if state.get("is_complete") is True:
        print("\n--> [Router] Report marked COMPLETE. Directing workflow to END.")
        return "pdf_compiler"
    else:
        print("\n--> [Router] Critic identified gaps. Directing workflow back to Browser Agent.")
        return "browser"

def pdf_compile_node(state: GraphState) -> dict:

    final_report = state.get("current_draft", "No content compiled.")
    final_generated_report = generate_pdf_report(final_report, "final_research_report.pdf")

    return {
        "pdf_path": final_generated_report
    }
    
def email_delivery_node(state: GraphState) -> dict:
    print("\n=== [Post-Processing Engine] Activating Email Delivery Node ===")
    
    target_email = state.get("user_email", "")
    pdf_location = state.get("pdf_path", "")
    topic_query = state.get("user_query", "")
    
    if target_email:
        send_pdf_email(recipient_email=target_email, pdf_file_path=pdf_location, search_topic=topic_query)
    else:
        print("[Email Delivery Node] No target recipient email address specified in State. Skipping step.")
        
    return {}

memory = MemorySaver()
workflow = StateGraph(GraphState)

workflow.add_node("browser", browser_node)
workflow.add_node("writer_critics", writer_and_critics)
workflow.add_node("pdf_compiler", pdf_compile_node)
workflow.add_node("email_sender", email_delivery_node)

workflow.set_entry_point("browser")
workflow.add_edge("browser", "writer_critics")

workflow.add_conditional_edges(
    "writer_critics",
    router_edge,
    ["browser",  "pdf_compiler"]
)

workflow.add_edge("pdf_compiler", "email_sender")
workflow.add_edge("email_sender", END)

agent = workflow.compile(checkpointer=memory)
    
if __name__ == "__main__":
    print("==========================================================")
    print("   Initializing Multi-Agent Research System (Terminal)    ")
    print("==========================================================")
    
    test_query = "What are the biggest breakthroughs in solid-state EV batteries this year?"
    
    initial_state = {
        "user_query": test_query,
        "user_email": "noahitiola@gmail.com",
        "search_queries": [],
        "scraped_urls": [],
        "raw_research": [],
        "current_draft": "",
        "critic_feedback": "",
        "loop_count": 0,
        "is_complete": False,
        "pdf_path": ""
    }
    
    print(f"Targeting Topic: '{test_query}'\n")
    final_state = agent.invoke(initial_state)
    
    print("\n==========================================================")
    print("                 FINAL RESEARCH REPORT                     ")
    print("==========================================================")
    print(final_state["current_draft"])
