# Objectives
#  - State structure with HumanMessages
#  - Use LangChain to integrate a model 
#  - Handling different types of messages

from typing import TypedDict, List
from langgraph.graph import StateGraph, START, END
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from langchain.tools import tool
from dotenv import load_dotenv

load_dotenv()

model = init_chat_model(
    model="openrouter/free",
    model_provider="openrouter"
)

class AgentState(TypedDict):
    messages: List[HumanMessage]

def process(state: AgentState) -> AgentState:
    response = model.invoke(state['messages'])
    print("AI(OpenRouter):",response.content)
    return state

graph = StateGraph(AgentState)
graph.add_node("process", process)

graph.add_edge(START,'process')
graph.add_edge('process',END)

app = graph.compile()
request = input("Enter: ")
while request != '!exit':
    app.invoke({"messages": [HumanMessage(request)]})
    request = input("Enter: ")