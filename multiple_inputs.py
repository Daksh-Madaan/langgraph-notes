# Objectives
#  - a more complex AgentState
#  - creating a processing node 
#  - setting up a LangGraph that processes and outputs computed results
#  - invoke the graph with structures inputs and retrieve outputs

from typing import TypedDict, List
from langgraph.graph import StateGraph

class AgentState(TypedDict):
    values : List[int]
    name : str
    op: str
    results: int

graph = StateGraph(AgentState)

def firstNode(x: AgentState) -> AgentState:
    """This function handles muiltiple different inputs"""

    if x['op'] == '*':
        temp = 1
        for i in x['values']:
            temp = temp*i

        x['results'] = temp

    elif x['op'] == '+':
            temp = 0
            for i in x['values']:
                temp = temp+i
    
            x['results'] = temp

    return x

graph.add_node('processor', firstNode)
graph.set_entry_point('processor')
graph.set_finish_point('processor')

application = graph.compile()

request = application.invoke({'values': [0,1,4,9,16,25,36,49,64,81], 'name': 'Magnus','op': '*'})
print(request['results'])