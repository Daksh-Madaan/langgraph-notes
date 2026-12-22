# Objectives
#  - Implement conditional logic
#  - Make a route node 
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class AgentState(TypedDict):
    num1: int
    num2: int
    op: str
    result : int

def multiply(x: AgentState) -> AgentState:
    """Multiplies 2 numbers"""
    x['result'] = x['num1'] * x['num2']
    return x

def add(x: AgentState) -> AgentState:
    """Adds 2 numbers"""
    x['result'] = x['num1'] + x['num2']
    return x

def decision(x:AgentState) -> AgentState:
    """Takes decision for the next step in flow"""
    if x['op'] == '+':
        return "addition"
    elif x['op'] == '*':
        return "multiplication"

graph = StateGraph(AgentState)
graph.add_node('adder',add)
graph.add_node('multiplier', multiply)
graph.add_node('router', lambda state:state)

graph.add_edge(START,'router')
graph.add_conditional_edges(
    'router',
    decision,
    {'addition':'adder', 'multiplication':'multiplier'}
)
graph.add_edge('adder', END)
graph.add_edge('multiplier', END)

app = graph.compile()
request = app.invoke({'num1': 1, 'num2': 2, 'op': '*'})
print(request['result'])