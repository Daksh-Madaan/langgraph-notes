# Objectives
#  - Implement Looping logic 

from typing import TypedDict, List
from langgraph.graph import StateGraph, START, END
import random

class AgentState(TypedDict):
    name: str
    greeting: str
    number: List[int]

def greetings(x:AgentState) -> AgentState:
    """Greets the user with a customized message"""
    x['greeting'] = f"Greetings! {x['name']}"
    return x

def randomNode(x:AgentState) -> AgentState:
    """Generates a random number"""
    x['number'].append(random.randint(1,10))
    return x

def loopDecision(x:AgentState) -> AgentState:
    """Checks for looping logic condition"""
    if len(x['number']) >= 5:
        return 'STOP'
    else:
        return 'CONTINUE'

graph = StateGraph(AgentState)
graph.add_node('greeter', greetings)
graph.add_node('random', randomNode)

graph.add_edge(START,'greeter')
graph.add_edge('greeter','random')

graph.add_conditional_edges(
    'random',
    loopDecision,
    {'STOP':END,'CONTINUE':'random'}
)

application = graph.compile()
request = AgentState(name="Rehman Dakait",number=[])
print(application.invoke(request))