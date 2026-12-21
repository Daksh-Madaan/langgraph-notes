# Objectives
#  - Create mutliple nodes
#  - Connect different nodes together

from typing import TypedDict, List
from langgraph.graph import StateGraph

class AgentState(TypedDict):
    values: List[int]
    user: str
    result: str

def firstNode(x:AgentState) -> AgentState:
    """This function takes in a List of Integers and gives out the list with their absolute values"""

    for i,val in enumerate(x['values']):
        x['values'][i] = abs(val)    
    return x

def secondNode(x:AgentState) -> AgentState:
    """This funtion returns the sum values given in an Integer List"""
    temp = 0
    for i in x['values']:
        temp += i

    x['result'] = f"Dear {x['user']}, Your sum of absolute values is {temp}"
    return x

graph = StateGraph(AgentState)

graph.add_node('absolute', firstNode)
graph.add_node('sum', secondNode)

graph.set_entry_point('absolute')
graph.add_edge('absolute','sum')
graph.set_finish_point('sum')

app = graph.compile()

request = app.invoke({'user':'Einstein Chacha', 'values': [-1,55,26,-84,85,-93]})
print(request['result'])