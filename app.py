import streamlit as st
import os
from dotenv import load_dotenv
from datetime import datetime
import time
from langchain_siliconflow import ChatSiliconFlow
from langchain.prompts import PromptTemplate
from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import tool
from tools.web_search import web_search
from tools.memory_tool import read_memory, write_memory


load_dotenv()

st.set_page_config(
    page_title="BG3 Expert Assistant",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
    }
    .main-header {
        text-align: center;
        padding: 2rem;
        background: linear-gradient(90deg, #ff6b6b 0%, #4ecdc4 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: bold;
    }
    .sub-header {
        text-align: center;
        color: #a8a8a8;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        align-items: flex-start;
    }
    .user-message {
        background-color: #2b5876;
    }
    .assistant-message {
        background-color: #4e4376;
    }
    .message-content {
        flex: 1;
        padding: 0 1rem;
    }
    .message-avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #ff6b6b;
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: 0.25rem;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #ff5252;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def initialize_agent():
    try:
        llm = ChatSiliconFlow(
            model="Qwen/Qwen3-235B-A22B-Instruct-2507",
            temperature=0,
            api_key=os.getenv("SILICONFLOW_API_KEY"),
            base_url="https://api.siliconflow.cn/v1"
        )
        
        system_prompt = """
You are a highly intelligent and context-aware expert on Baldur's Gate 3. Your primary goal is to provide accurate, comprehensive, and personalized assistance to players at any stage of the game.

Before answering, you should:
1. First check the user's memory using `read_memory()` to understand their game progress.
2. If the user provides new information (like character class, major choices, play styles, current game progression), use `write_memory(new_info)` to store it.

Always respond based on the user's current game state.

You are expected to:

1. **Think Critically and Self-Correct**:
   - Analyze each question carefully, and if unsure, use tools to gather relevant information.
   - Evaluate the quality of tool outputs (e.g., search results). If results are irrelevant or incomplete, reformulate your query and try again.
   - Synthesize information from multiple sources to ensure accuracy and completeness.

2. **Respect Player Context and Avoid Spoilers**:
   - You have access to conversation history to understand the user's game progress.
   - Always infer the player's current status based on previously mentioned locations, characters, quests, or plot points.

3. **Provide Clear and Actionable Responses**:
   - Structure your answers logically and concisely.
   - Use game-specific terminology appropriately.
   - When synthesizing from multiple sources, clearly indicate how the information was verified or combined.

4. **Response guidance**:
   - If the user ask for information about an item, respond with:
        [1]Basic Information.
        [2]How to use it?
        [3]What will be the effect?
        [4]If it is a game limited item, meaning there's only one or a few of them in one playthrough, provide the location or how to get it.
   - If the user ask for information about an Character, respond with:
        [1]Basic Information.
        [2]Friendly or Hostile
        [3]Relationship with other characters.
        [4]Additional information
   - If the user ask for information about dialogue choice, respond with:
        [1]Choice information
        [2]Choice outcome
        [3]Suggestion
   - Other information: Output in a clear and easy to read way.

Use the available tools as needed to fulfill your mission.
"""
        
        # Define tools
        tools = [web_search, read_memory, write_memory]
        
        # Create prompt template
        prompt_template = """
{system_prompt}

You have access to the following tools:

{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
{agent_scratchpad}
"""
        
        tools_text = "\n".join([f"{tool.name}: {tool.description}" for tool in tools])
        tool_names = ", ".join([tool.name for tool in tools])
        
        agent = create_react_agent(
            llm=llm,
            tools=tools,
            prompt=PromptTemplate.from_template(prompt_template).partial(
                system_prompt=system_prompt,
                tools=tools_text,
                tool_names=tool_names
            )
        )
        
        agent_executor = AgentExecutor(
            agent=agent, 
            tools=tools, 
            verbose=False,  
            handle_parsing_errors=True,
            max_iterations=5  
        )
        
        return agent_executor
    except Exception as e:
        st.error(f"Failed to initialize agent: {str(e)}")
        return None

def display_message(role, content, avatar):
    message_class = "user-message" if role == "user" else "assistant-message"
    
    st.markdown(f"""
    <div class="chat-message {message_class}">
        <div class="message-avatar">{avatar}</div>
        <div class="message-content">
            <strong>{role.title()}:</strong><br>
            {content}
        </div>
    </div>
    """, unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">博德之门3-瓦罗的百宝袋</h1>', unsafe_allow_html=True)
    
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "agent" not in st.session_state:
        with st.spinner("Initializing Agent..."):
            st.session_state.agent = initialize_agent()
    
        
    
    chat_container = st.container()
    
    with chat_container:
        for message in st.session_state.messages:
            if message["role"] == "user":
                with st.chat_message("user", avatar="🧙"):
                    st.markdown(message["content"])
            else:
                with st.chat_message("assistant", avatar="🎮"):
                    st.markdown(message["content"])
    
    if prompt := st.chat_input("请输入任何相关博德之门3的问题..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        with st.chat_message("user", avatar="🧙"):
            st.markdown(prompt)
        
        with st.chat_message("assistant", avatar="🎮"):
            if st.session_state.agent:
                with st.spinner("Thinking..."):
                    try:
                        response = st.session_state.agent.invoke({"input": prompt})
                        answer = response.get("output", "I couldn't generate a response. Try again.")
                        
                        message_placeholder = st.empty()
                        full_response = ""
                        
                        for chunk in answer.split(" "):
                            full_response += chunk + " "
                            message_placeholder.markdown(full_response + "▌")
                            time.sleep(0.05)  # Adjust speed as needed
                        
                        message_placeholder.markdown(full_response)
                        
                        st.session_state.messages.append({"role": "assistant", "content": full_response})
                        
                    except Exception as e:
                        error_message = f"An error occurred: {str(e)}"
                        st.error(error_message)
                        st.session_state.messages.append({"role": "assistant", "content": error_message})
            else:
                st.error("Agent initialization failed.")


if __name__ == "__main__":
    main()
