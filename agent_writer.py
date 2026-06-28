import os
import time
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_mistralai import ChatMistralAI
from state import GraphState

class WriterOutput(BaseModel):
    report_draft: str = Field(
        default="",
        description="The complete, detailed research report compiled from the raw materials, styled beautifully in Markdown format. When compiling all the raw materials, let them just be pure text, no emojis or anything, just texts and punctuation, because they would later be converted into pdfs and the pdf compiler those not recognises emojis. Also consider using a Unicode font, because I'm using fpdf as the pdf compiler and i don't want it returning error because of  Characters like '⁻' for the font I'm using which is Helvetica"
    )
    is_complete: bool = Field(
        default="",
        description="Set to True if the materials were sufficient to answer the prompt. Set to False if there are glaring information gaps."
    )
    critic_feedback: str = Field(
        default="",
        description="If is_complete is False, write clear details outlining what exact information is still missing. Otherwise, leave empty."
    )

load_dotenv()
llm = ChatMistralAI(model= "mistral-medium-3.5")
structured_llm = llm.with_structured_output(WriterOutput)

def writer_and_critics(state: GraphState) -> dict:
    print("\n=== [Writer & Critic Agent] Analyzing Materials & Drafting ===")

    user_query= state["user_query"]
    raw_materials = state.get("raw_research", [])
    current_loop = state.get("loop_count", 0)

    if current_loop >= 3:
        print("[Writer & Critic Agent] Loop limit reached. Forcing completion.")
        prompt = f"We have reached the time limit. Compile the absolute best final report possible for: '{user_query}' using these materials: {raw_materials}"

        final_response = llm.invoke(prompt)
        return {
        "current_draft": final_response.content,                            
        "loop_count": current_loop + 1 ,                  
        "is_complete":True
        }
    
    processed_materials = []
    for item in raw_materials:
        if isinstance(item, dict):
            if "markdown" in item:
                processed_materials.append(item["markdown"])
            elif "data" in item and isinstance(item["data"], dict) and "markdown" in item["data"]:
                processed_materials.append(item["data"]["markdown"])
            else:
                processed_materials.append(str(item))
        else:
            processed_materials.append(str(item))

    combined_materials = "\n\n---\n\n".join(processed_materials)

    system_instruction = (
        "You are a dual-role elite Technical Writer and a ruthless Fact-Checking Editor.\n"
        f"Your task is to create a comprehensive, deeply structured research report on: '{user_query}'.\n\n"
        "MANDATORY REPORT STRUCTURE CONSTRAINTS:\n"
        "You must structure the report using the exact section flow below, separated by standard markdown section titles:\n"
        "1. # MAIN TITLE: A prominent, authoritative report title.\n"
        "2. ## EXECUTIVE SUMMARY: A high-level overview summarizing the core breakthroughs and implications.\n"
        "3. ## TABLE OF CONTENTS: A numbered list outlining the sections of the report (Do NOT use links or brackets, just plain numbered text lines).\n"
        "4. ## INTRODUCTION: Establish the technical background, current market landscape, and why this topic matters.\n"
        "5. ## CORE TECHNICAL FINDINGS: Break down the raw research data, performance metrics, and breakthroughs chronologically.\n"
        "6. ## MANUFACTURING & SCALABILITY: Detail production bottlenecks, supply chain inputs, or processing challenges discovered.\n"
        "7. ## CONCLUSION: A closing technical summary outlining next steps or future trajectories.\n\n"
        "INSTRUCTIONS:\n"
        "1. Read the provided raw research materials collected from the web.\n"
        "2. Synthesize them into an authoritative, beautifully structured Markdown report following the layout structure above.\n"
        "3. Ensure every section contains rich, deep technical data. Do NOT use emojis.\n"
        "4. Act as your own critic: inspect your draft. If complete and structured perfectly, set is_complete to True."
    )



    
    user_content = f"RAW RESEARCH MATERIALS GATHERED:\n{combined_materials}"

    print("[Writer & Critic Agent] Invoking structured model (with rate-limit protection)...")

    structured_output = None
    for attempt in range(4): 
        try:
            structured_output = structured_llm.invoke([
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_content}
            ])
            break 
            
        except Exception as llm_error:
            error_message = str(llm_error)
            
            if "429" in error_message or "rate_limited" in error_message.lower():
                wait_time = (attempt + 1) * 15 
                print(f"\n[⚠️ Rate Limited] Mistral requested a pause. Waiting {wait_time} seconds for token budget reset... (Attempt {attempt+1}/4)")
                time.sleep(wait_time)
            else:
                raise llm_error

    if structured_output is None:
        print("\n[❌ Critical Error] Mistral API rate limits could not resolve after multiple attempts.")
        print("[Writer & Critic Agent] Activating emergency local saving routine to exit safely...")
        return {
            "current_draft": f"# Emergency Saved Draft\n\nResearch compilation interrupted due to API rate throttling. Raw scraped data is saved securely in your graph state dictionary memory history.",
            "is_complete": True,
            "critic_feedback": "Rate limit failure fallback.",
            "loop_count": current_loop + 1
        }

    report_draft = getattr(structured_output, 'report_draft', "")
    is_complete = getattr(structured_output, 'is_complete', True)
    critic_feedback = getattr(structured_output, 'critic_feedback', "")

    if not is_complete:
        print("\n[Writer & Critic Agent] Gaps identified in current draft.")
        print("--> [Writer & Critic Agent] Redirecting workflow back to Browser Agent for more in-depth research...")
    else:
        print(f"\n✨ [Writer & Critic Agent] Evaluation Result -> Is Complete: {is_complete}")
        print("==========================================================")
        print("            🔥 FINAL COMPLETED REPORT GENERATED 🔥         ")
        print("==========================================================")

    return {
        "current_draft": report_draft,
        "is_complete": is_complete,
        "critic_feedback": critic_feedback,
        "loop_count": current_loop + 1
    }