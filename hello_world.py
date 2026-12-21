# Objectives
#  - Define AgentState
#  - Make Node Functions and update state 
#  - Set up a basic LagnGraph structure
#  - Compile and invoke the structure
#  - Understand Data Flow

# Start -> Node -> End

from typing import Dict, TypedDict
from langgraph.graph import StateGraph


# State Schema
class AgentState(TypedDict):
    message : str

# i/p and o/p both have to be the state
def firstNode(x: AgentState) -> AgentState:
    """This function returns personalised greeting messages."""

    x['message'] = "Greetings!, " + x['message']

    return x

graph = StateGraph(AgentState)

graph.add_node("greetings", firstNode)

graph.set_entry_point("greetings")
graph.set_finish_point("greetings")

application = graph.compile()

# For Visualizing the Graph
# from IPython.display import Image, display
# display(Image(application.get_graph().draw_mermaid_png()))

result = application.invoke({"message":"Sam Altman"})
print(result["message"])