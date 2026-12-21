# Elements of LangGraph

## State
Shared data structure that holds context, keeps track of variables/data that can be accessed and modified by **nodes**.

## Nodes
Individual functions/operations/callables that can do specific tasks within the graph. Each node takes in *Input*, *Processes* it and gives an *Output (Updated State)*
> like a Assembly Line

## Graph
Overarching structure of how these nodes function together and maps out different tasks to different nodes.

Visual representation of workflow (Sequential and Conditional elements forming a path of operations)

## Edges
Connections between nodes and they determine the flow of execution.

> **Conditional Edge**
> Decide which node will be invoked next based on some logic and conditions applied to the current state.

## Start Node
Virtual entry for the workflow but doesn't actually do something of its own.

## End Node
Conclusion of the workflow, graph's execution completely stops

## Tools
Special callables that can be used by Nodes on the decision of the Model powering the workflow, These are functionalities within nodes whereas nodes are considered functionalities of the workflow. 
> Nodes != Tools

## ToolNode
Special node that runs a tool, it connects the Tool's output back to the State and that information can be used by other nodes.

## StateGraph
Builds and compiles the graph structure, manages the nodes, edges and overall state ensuring unified operations and data flow in the workflow.

> like a Blueprint

## Runnable
Standardized executable component that performs a specific task within the workflow, It is the fundamental buidling block.

## Messages

1. HumanMessage - Input from User

2. AIMessage - Response from the model

3. ToolMessage - Results from Tools

4. SystemMessage - Behaviour definition and instructions for the model.

5. FunctionMessage - Function call results