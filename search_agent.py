import os
import time
from dotenv import load_dotenv
from firecrawl import Firecrawl
from state import GraphState
from tavily import TavilyClient

from langchain_mistralai import ChatMistralAI

load_dotenv()
firecrawl_key = os.getenv("FIRECRAWL_API_KEY")
tavily_key= os.getenv("TAVILY_API_KEY")

llm = ChatMistralAI(model= "mistral-medium-3.5")

client = TavilyClient(api_key=tavily_key)

firecrawl = Firecrawl(api_key=firecrawl_key)

def browser_node(state: GraphState) -> dict:
    print("\n=== [Browser Agent] Starting Research ===")

    user_query = state["user_query"]
    critic_feedback = state.get("critic_feedback", "")

    prompt = f"The user wants research on: '{user_query}'. "

    if critic_feedback:
        prompt += (
            f"Previous research was missing these gaps: {critic_feedback}.\n"
            "Generate a highly specific search query to find this missing information.\n"
            "CRITICAL: The final query MUST be a short, concise search string under 150 characters total. "
            "Pick only the single most important missing data point to look up."
        )
    else:
        prompt += "Generate a highly optimized, targeted search query to find deep technical details on this topic."

    prompt += "\n\nCRITICAL RULE: You must return ONLY the plain text search query. Do NOT include introductory text, explanations, markdown formatting, formatting backticks, or multiple options. Return exactly ONE string to be pasted directly into a search bar."

    print(f"[Browser Agent] Optimizing search parameters...")
    
   
    ai_response = None
    for attempt in range(4):
        try:
            ai_response = llm.invoke(prompt)
            break
        except Exception as llm_error:
            error_message = str(llm_error)
            if "429" in error_message or "rate_limited" in error_message.lower():
                wait_time = (attempt + 1) * 15 
                print(f"\n[⚠️ Rate Limited] Mistral requested a pause in Browser Agent. Waiting {wait_time} seconds... (Attempt {attempt+1}/4)")
                time.sleep(wait_time)
            else:
                raise llm_error
 
    if ai_response is None:
        print("\n[❌ Critical Error] Browser Node rate limit failed to clear.")
        optimized_query = user_query 
    else:
        optimized_query = ai_response.content.strip().replace('"', '')

    print(f"[Browser Agent] Generated Query: '{optimized_query}'")
    scraped_urls = []
    scraped_contents = []
    #Tavily Search 
    try:
        for attempt in range(3):
            try: 
                response = client.search(query=optimized_query, search_depth="advanced", max_results=5, timeout=60)
                
                if not response.get("results"):
                    print("[Browser Agent] No links discovered.")
                    return {"scraped_urls": [], "raw_research": ["No data found."]}

                for result in response["results"]:
                    scraped_urls.append(result["url"])
                break
            
            except Exception as e:
                if attempt < 2:
                    print(f"   [Network hiccup, retrying in 2 seconds... (Attempt {attempt+1}/3)]")
                    time.sleep(2)  
                else:
                    raise e 

    except Exception as network_error:
        print(f"\n[⚠️ Network/API Warning] Tavily Search completely failed: {network_error}")
        print("[Browser Agent] Proceeding with a local placeholder to keep the graph alive...")
        scraped_contents.append(f"Note: Web results could not be fully updated for tracking '{optimized_query}'.")

    #FireCrawl Scraping
    for url in scraped_urls:
        try:
            
            print(f"[Browser Agent] Firecrawl scraping: {url}")
            scrape_result = firecrawl.scrape(url=url, formats=['markdown'], timeout=30000)
            scraped_contents.append(scrape_result)
        except Exception as e:
            print(f"[Browser Agent] Failed to scrape {url}: {e}")
    
    cleaned_materials = []
    for material in scraped_contents:
        text_content = str(material)
        
        lines = [line.strip() for line in text_content.split("\n") if len(line.strip()) > 10]
        compact_text = "\n".join(lines)
 
        if len(compact_text) > 20000:
            print(f"   [Browser Agent] Compacting massive text down to safe data size...")
            compact_text = compact_text[:20000] + "\n\n... [Content compacted at source for model performance safety] ..."
            
        cleaned_materials.append(compact_text)

    return {
        "search_queries": state.get("search_queries", []) + [optimized_query],
        "scraped_urls": state.get("scraped_urls", []) + scraped_urls,
        "raw_research_materials": state.get("raw_research_materials", []) + cleaned_materials
    }

        
    





    