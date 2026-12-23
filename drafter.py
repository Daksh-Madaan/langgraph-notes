from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain.chat_models import init_chat_model
from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage, SystemMessage, AIMessage
from langchain.tools import tool
from dotenv import load_dotenv

load_dotenv()

document_content = ""

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

@tool
def update(content:str) -> str:
    """This tool is used for updating the document with relevant content"""
    global document_content
    document_content = content
    return f"The document has been updated with :  {document_content}"

@tool 
def save(filename:str) -> str:
    """
    Saves the document to a text file with a suitable and short filename and finishes the process.
    Args:
        filename: Name for the text file.
    """

    global document_content
    if not filename.endswith('.txt'):
        filename = f"{filename}.txt"

    try:
        with open(filename,'w') as file:
            file.write(document_content)
        return f"{filename} document has been created and saved"
    except Exception as e:
        return f"Error saving the document, Details: {str(e)}"

tools = [update,save]

model = init_chat_model(
    model="openrouter/free",
    model_provider="openrouter",
).bind_tools(tools)

def modelCall(x:AgentState) -> AgentState:
    system_message = SystemMessage(content=f"""
    You are Drafter, a helpful writing assistant. You are going to help the user update and modify documents.
    
    - If the user wants to update or modify content, use the 'update' tool with the complete updated content.
    - If the user wants to save and finish, you need to use the 'save' tool.
    - Make sure to always show the current document state after modifications.
    
    The current document content is:{document_content}
    """)

    if not x['messages']:
        userInput = "I'm ready to help draft documents. What would you like to create today?"
        userMessage = HumanMessage(userInput)

    else:
        userInput = input("\nWhat would you like to do to this document?")
        print(f"\nHuman: {userInput}")
        userMessage = HumanMessage(userInput)

    response = model.invoke([system_message] + list(x['messages']) + [userMessage])
    print(f"\nAgent: {response.content}")
    if hasattr(response, "tool_calls") and response.tool_calls:
        print(f"\nTool: {[tc['name'] for tc in response.tool_calls]}")

    return {'messages': list(x['messages'])+[userMessage,response]}

def shouldContinue(x:AgentState) -> AgentState:
    """Determines whether to end or continue the conversation"""
    messages = x['messages']

    
    if not messages:
        return "CONTINUE"
    for msg in reversed(messages):
        if (isinstance(msg, ToolMessage) and "saved" in msg.content.lower() and "document" in msg.content.lower()):
            return "END"
    return "CONTINUE"

def printStream(messages):
    if not messages:
        return

    for msg in messages[-3:]:
            if (isinstance(msg, ToolMessage)):
                print(f"\nTool Result: {msg.content}")


graph = StateGraph(AgentState)
graph.add_node('agent',modelCall)
graph.add_node('tools',ToolNode(tools))
graph.add_edge(START,'agent')

graph.add_conditional_edges(
    'agent',
    shouldContinue,
    {'END': END, 'CONTINUE': 'tools'}
)

graph.add_edge('tools','agent')

app = graph.compile()

def runAgent():
    state = {"messages": []}
    print("========= Drafter =========")
    for s in app.stream(state, stream_mode="values"):
        if "messages" in s:
            printStream(s['messages'])
    print("========= Drafter =========")

if __name__ == '__main__':
    runAgent()