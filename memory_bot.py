# Objectives
#  - use HumanMessages and AIMessages
#  - create a form of memory for the 'agent'

from typing import TypedDict, List, Union
from langgraph.graph import StateGraph, START, END
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from langchain.tools import tool
from dotenv import load_dotenv
from sqlalchemy import Text, create_engine, select
from sqlalchemy.orm import Mapped, Session, DeclarativeBase, mapped_column

load_dotenv()

class Base(DeclarativeBase):
    pass

class dbMessages(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    role: Mapped[str] = mapped_column(Text)
    message: Mapped[str] = mapped_column(Text)

engine = create_engine('sqlite:///messages.db')
Base.metadata.create_all(engine)

model = init_chat_model(
    model="openrouter/free",
    model_provider="openrouter"
)

class AgentState(TypedDict):
    messages: List[Union[HumanMessage, AIMessage]]

def process(state: AgentState) -> AgentState:

    with Session(engine) as session:
        statement = select(dbMessages).order_by(dbMessages.id)
        for msg in session.scalars(statement):
            if msg.role == 'AI':
                state['messages'].append(AIMessage(msg.message))
            else:
                state['messages'].append(HumanMessage(msg.message))

        session.commit()

    response = model.invoke(state['messages'])
    with Session(engine) as session:
        session.add(dbMessages(role="AI",message=response.content))
        session.commit()
    print(response.content)
    return state

graph = StateGraph(AgentState)
graph.add_node("process", process)

graph.add_edge(START,'process')
graph.add_edge('process',END)

app = graph.compile()

request = input("Enter: ")
while request != '!exit':
    with Session(engine) as session:
            session.add(dbMessages(role="Human",message=request))
            session.commit()
    app.invoke({"messages": []})
    request = input("Enter: ")