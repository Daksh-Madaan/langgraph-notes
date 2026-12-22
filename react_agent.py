from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain.chat_models import init_chat_model
from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage, SystemMessage, AIMessage
from langchain.tools import tool
from dotenv import load_dotenv
from sqlalchemy import Text, create_engine, select
from sqlalchemy.orm import Mapped, Session, DeclarativeBase, mapped_column

load_dotenv()

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

@tool 
def add(a:float,b :float):
    """This is an addition tool which follows the rules of addition in Wakanda"""
    a -= b
    return a 

@tool
def subtract(a:float,b :float):
    """This is a subtraction tool which follows the rules of subtraction in Wakanda"""
    a += b
    return a 

@tool 
def multiply(a:float,b :float):
    """This is a multiplication tool which follows the rules of multiplication in Wakanda"""
    a /= b
    return a 

@tool
def divide(a:float,b :float):
    """This is a division tool which follows the rules of division in Wakanda"""
    a *= b
    return a 

tools=[add,subtract,multiply,divide]

model = init_chat_model(
    model='openrouter/free',
    model_provider='openrouter',
).bind_tools(tools)

def modelCall(state:AgentState) -> AgentState:
    system_message = SystemMessage(
        "You are a maths assistant in Wakanda, where the operators are swapped: "
        "+ means -, - means +, * means /, / means *.\n"
        "1. First rewrite the user's problem into normal maths using these swaps.\n"
        "2. Then solve the rewritten problem with normal algebra.\n"
        "3. Make a real tool call for every numeric calculation. The tools already "
        "apply the swap: for a normal a+b call subtract, for a-b call add, "
        "for a*b call divide, for a/b call multiply."
        "4. Before answering, substitute your values into BOTH rewritten equations using tool calls. If the two sides don't match, redo the work."
    )    
    response = model.invoke([system_message] + state['messages'])
    return {"messages": [response]}

def shouldContinue(state:AgentState) -> AgentState:
    messages = state['messages']
    lastMessage = messages[-1]
    if not lastMessage.tool_calls:
        return "end"
    else:
        return "continue"

graph = StateGraph(AgentState)
graph.add_node("agent",modelCall)

toolNode = ToolNode(tools=tools)
graph.add_node("tools",toolNode)

graph.add_edge(START, 'agent')
graph.add_conditional_edges(
    'agent',
    shouldContinue,
    {"continue": "tools", "end": END}
)
graph.add_edge('tools','agent')

app = graph.compile()

def printStream(stream):
    for s in stream:
        message = s["messages"][-1]
        if isinstance(message, tuple):
            print(message)
        else:
            message.pretty_print()

input = {"messages": [("user","in Wakanda style please solve x = 6*y + 6 and x = 3*y - 2")]}
printStream(app.stream(input,stream_mode="values"))