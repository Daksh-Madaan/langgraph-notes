from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain.chat_models import init_chat_model
from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage, SystemMessage, AIMessage
from langchain.tools import tool
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.embeddings import init_embeddings
from operator import add as add_messages
from dotenv import load_dotenv
import os

load_dotenv()

model = init_chat_model(
    model="openrouter/free",
    model_provider="openrouter",
    temperature=0
)

embeddings = init_embeddings(
    model="sentence-transformers/all-MiniLM-L6-v2",
    provider="huggingface",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"batch_size": 8}
)

pdfPath = "Stock_Market_Performance_2024.pdf"

if not os.path.exists(pdfPath):
    raise FileNotFoundError(f"PDF file not found: {pdfPath}")

loader = PyPDFLoader(pdfPath)

try:
    pages = loader.load()
    print(f"PDF has been loaded successfully, and has {len((pages))} pages")
except Exception as e:
    print(f"Couldn't load PDF, Details: {str(e)}")
    raise

textSplitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
)

pageSpitter = textSplitter.split_documents(pages)

persistDirectory = r"C:\Users\LENOVO\OneDrive\Desktop\LangGraph"
collectionName="stock_market"

if not os.path.exists(persistDirectory):
    os.makedirs(persistDirectory)


try:
     vectordb = Chroma.from_documents(
         documents=pageSpitter,
         embedding=embeddings,
         persist_directory=persistDirectory,
         collection_name=collectionName
     )
     print(f"Created ChromaDB vector store")
except Exception as e:
    print(f"Error setting up ChromaDB {str(e)}")
    raise

retriever = vectordb.as_retriever(
    search_type="similarity",
    search_kwargs={"k":5}
)

@tool
def retrieverTool(query: str) -> str:
    """
    This is tool which searches and returns the information from the Stock Market Performance 2024 document.
    """
    docs = retriever.invoke(query)
    if not docs:
        return "I found no revelant information in the document."

    results = []
    for i, doc in enumerate(docs):
        results.append(f"Document {i+1}:\n{doc.page_content}")

    return "\n\n".join(results)

tools = [retrieverTool]

model = model.bind_tools(tools)

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

def shouldContinue(x: AgentState) -> str:
    """Checks if last message called any tools or not"""
    lastMsg = x['messages'][-1]
    if lastMsg.tool_calls:
        return "continue"
    return "end"

system_prompt = """
You are an intelligent AI assistant who answers questions about Stock Market Performance in 2024 based on the PDF document loaded into your knowledge base.
Use the retriever tool available to answer questions about the stock market performance data. You can make multiple calls if needed.
If you need to look up some information before asking a follow up question, you are allowed to do that!
Please always cite the specific parts of the documents you use in your answers.
"""

toolDict = {
    ourTool.name: ourTool for ourTool in tools
}

def callModel(state: AgentState) -> AgentState:
    """Calls the Model with the current state"""
    messages = list(state["messages"]) + [system_prompt]
    message = model.invoke(messages)

    return {"messages": [message]}


def takeAction(state:AgentState) -> AgentState:
    """Execute tool calls from the LLM's response"""
    tool_calls = state['messages'][-1].tool_calls
    results = []
    for t in tool_calls:
        print(f"Calling Tool: {t['name']} with query: {t['args'].get('query','No Query Provided')}")

        if not t['name'] in toolDict:
            print(f'\n Tool does not exist: {t['name']}')
            result = "Incorrect Tool Name, Please Retry!"

        else:
            result = toolDict[t['name']].invoke(t['args'])
            print(f"Result Length: {len(str(results))}")

        results.append(ToolMessage(tool_call_id=t['id'],name=t['name'],content=str(result)))
    print("Tools Execution Complete!")
    return {'messages': results}

graph = StateGraph(AgentState)
graph.add_node('agent', callModel)
graph.add_node('tools', takeAction)

graph.add_edge(START,'agent')
graph.add_edge('tools','agent')
graph.add_conditional_edges(
    'agent',
    shouldContinue,
    {'continue':'tools', 'end':END}
)

app = graph.compile()

def running_agent():
    print("\n=== RAG AGENT===")
    
    while True:
        user_input = input("\nWhat is your question: ")
        if user_input.lower() in ['exit', 'quit']:
            break
            
        messages = [HumanMessage(content=user_input)]

        result = app.invoke({"messages": messages})
        
        print("\n=== ANSWER ===")
        print(result['messages'][-1].content)


running_agent()