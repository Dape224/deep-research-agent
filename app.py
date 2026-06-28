import os
import streamlit as st
from main import agent 


st.set_page_config(
    page_title="AI Research Synthesis Engine",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 Autonomous Multi-Agent Research & Synthesis Team")
st.markdown("---")


st.sidebar.header("📋 Research Parameters")
user_topic = st.sidebar.text_area(
    "What topic would you like to investigate?",
    value="What are the biggest breakthroughs in solid-state EV batteries this year?",
    height=100
)

email_toggle = st.sidebar.checkbox("Email me a copy of the final report")
user_email = ""
if email_toggle:
    user_email = st.sidebar.text_input("Enter your recipient email address:", placeholder="name@example.com")

start_research = st.sidebar.button("🚀 Launch Research Team", use_container_width=True)

if start_research:
    if not user_topic:
        st.warning("Please enter a research topic to begin.")
    elif email_toggle and not user_email:
        st.warning("Please enter a valid email address or uncheck the email option.")
    else:
        st.subheader("🤖 Live Multi-Agent Stream Output")
        
        initial_state = {
            "user_query": user_topic,
            "user_email": user_email if email_toggle else "",
            "search_queries": [],
            "scraped_urls": [],
            "raw_research_materials": [],
            "current_draft": "",
            "critic_feedback": "",
            "loop_count": 0,
            "is_complete": False,
            "pdf_path": ""
        }

        with st.container():
            status_box = st.status("Initializing agent communication channels...", expanded=True)
            
            try:
                config = {"configurable": {"thread_id": "1"}}
   
                for chunk in agent.stream(initial_state, config=config, stream_mode="updates"):
                    if "browser" in chunk:
                        status_box.update(label="🔍 Browser Agent is actively querying Tavily & scraping links...", state="running")
                        with st.expander("👁️ View Browser Details"):
                            st.write(f"**Generated Queries:** {chunk['browser'].get('search_queries', ['Processing...'])[-1]}")
                            st.write(f"**Target Links Found:** {chunk['browser'].get('scraped_urls', [])}")
                            
                    elif "writer_critics" in chunk:
                        writer_data = chunk["writer_critics"]
                        is_complete = writer_data.get("is_complete", False)
                        
                        if not is_complete:
                            status_box.update(label="✍️ Writer Agent identified data gaps. Looping back...", state="running")
                            with st.expander(f"⚠️ View Critic Feedback"):
                                st.markdown(f"*{writer_data.get('critic_feedback', 'Analyzing...')}*")
                        else:
                            status_box.update(label="✨ Report compilation completed! Moving to generation...", state="running")
                            
                    elif "pdf_compiler" in chunk:
                        status_box.update(label="📄 Post-Processing: Compiling PDF document layout...", state="running")
                        
                    elif "email_sender" in chunk:
                        status_box.update(label="📧 Post-Processing: Transmitting email attachment packet...", state="running")
   
                status_box.update(label="✅ Research Project Finished Successfully!", state="complete", expanded=False)
 
                final_state = agent.get_state(config=config).values
     
                if not final_state:
                    final_state = agent.invoke(initial_state, config=config)
                
                st.success("🎉 Final report generated!")

                st.markdown("### 📝 Final Report Preview")
                st.markdown(final_state.get("current_draft", "No text compiled."))
  
                pdf_path = final_state.get("pdf_path", "final_research_report.pdf")
                if os.path.exists(pdf_path):
                    with open(pdf_path, "rb") as pdf_file:
                        st.download_button(
                            label="📥 Download Complete PDF Report",
                            data=pdf_file,
                            file_name=os.path.basename(pdf_path),
                            mime="application/pdf",
                            type="primary"
                        )
 
                
                
            except Exception as graph_err:
                status_box.update(label="❌ An error interrupted the execution graph.", state="error")
                st.error(f"Execution Error details: {graph_err}")
