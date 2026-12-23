from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain.chat_models import init_chat_model
from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage, SystemMessage, AIMessage
from langchain.tools import tool
from dotenv import load_dotenv

load_dotenv()

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

@tool
def get_headings(filename:str)->list[str]:
    """Returns all the headings in a document.

    Call this first to see which topics the document covers.

    Args:
        filename: Name of the text file to read, e.g. 'ragDocument.txt'.
    """
    headingsList = []
    file = open(filename,'r', encoding='utf-8')
    searchPointer = file.readline()
    while searchPointer != '':
        if "###" in searchPointer:
            headingsList.append(searchPointer)
        searchPointer = file.readline()
    file.close()
    return headingsList


@tool
def read_heading_content(filename: str,searchMaterial:str)->list[str]:
    """Returns the content under one heading of the document.

    Args:
        searchMaterial: The heading text exactly as listed, without '###'.
        filename: Name of the text file to read, e.g. 'ragDocument.txt'.
    """
    results = []
    with open(filename,'r', encoding='utf-8') as file:
        searchPointer = file.readline()
        while searchMaterial not in searchPointer and  searchPointer != "": searchPointer = file.readline()

        searchPointer = file.readline()
        while searchPointer != "" and not searchPointer.startswith("##"):
            results.append(searchPointer)
            searchPointer = file.readline()

    return results

tools=[get_headings,read_heading_content]

model = init_chat_model(
    model = "openrouter/free",
    model_provider="openrouter"
).bind_tools(tools)

system_message = SystemMessage(content="""
Answer only from the document 'ragDocument.txt'.
First call get_headings, then call read_heading_content with the most relevant heading.
If none is relevant, say you don't know.
""")

def modelCall(x:AgentState) -> AgentState:
    if len(x['messages']) ==0 or isinstance(x['messages'][-1],HumanMessage):
        userInput = input("Enter: ")
        response = model.invoke([system_message] + x['messages'] + [userInput])
    else: 
        response = model.invoke([system_message] + x['messages'])
    
    print(f"\nAI: {response.content}")
    return {"messages": [response]}

def shouldContinue(x:AgentState) -> str:
    messages = x['messages']
    last = messages[-1]
    if last.tool_calls:
        return "continue"
    return "end"

graph = StateGraph(AgentState)
graph.add_node('agent', modelCall)
graph.add_node('tools', ToolNode(tools))

graph.add_edge(START,'agent')
graph.add_edge('tools','agent')

graph.add_conditional_edges(
    'agent',
    shouldContinue,
    {'continue':'tools','end':END}
)

app = graph.compile()
app.invoke(AgentState(messages=[]))