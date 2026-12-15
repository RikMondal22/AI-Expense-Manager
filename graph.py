from langgraph.graph import StateGraph, START, END
from langchain.chat_models import init_chat_model
from langchain.messages import SystemMessage, AnyMessage,HumanMessage
import operator
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import ToolNode, tools_condition
from pydantic import BaseModel
from dotenv import load_dotenv
from tools import tools,Context
from typing import Annotated

load_dotenv()
# Initialize the model
llm = init_chat_model(
    "gemini-3.1-flash-lite", model_provider="google_genai", temperature=0
)
model = llm.bind_tools(
    tools
)  # Binding the tools to the model so that it can use them during inference.
checkpointer=InMemorySaver()

# System prompt
SYSTEM_PROMPT = """
You are a helpful expense management assistant.

You can:
1. Get currency conversion rates.
2. Convert currencies.
3. Add expenses.

Use the appropriate tool when necessary.

Never claim an expense was saved unless the tool
confirms successful execution.

If a tool returns an error, understand it and
respond appropriately.
"""


# Intialize the state
class MessagesState(BaseModel):
    messages: Annotated[list[AnyMessage], operator.add]
    llm_calls: int = 0


def chat_node(state: MessagesState) -> MessagesState:
    """This function takes a state as input, invokes the model with the messages in the state, and returns a new state with the updated messages and llm_calls count."""
    messages = [SystemMessage(content=SYSTEM_PROMPT)]+ state.messages

    response = model.invoke(messages)

    return {"messages": [response], "llm_calls": state.llm_calls+ 1}


# 5. Create ToolNode
tool_node = ToolNode(tools, handle_tool_errors=True)

# Define the graph
agent_graph = StateGraph(MessagesState,context_schema=Context)
agent_graph.add_node(chat_node, "chat_node")
agent_graph.add_node(tool_node, "tools")

agent_graph.add_edge(START, "chat_node")
agent_graph.add_edge("tools", "chat_node")
agent_graph.add_conditional_edges(
    "chat_node", tools_condition, {"tools": "tools", END: END}
)



graph=agent_graph.compile(checkpointer=checkpointer)

config = {
    "configurable": {
        "thread_id": "thread_1",
    }
}

if __name__ == "__main__":
    # png_data = graph.get_graph().draw_mermaid_png()

    # with open("graph.png", "wb") as f:
    #     f.write(png_data)
    
    
    response=graph.invoke({"messages": [HumanMessage(content="convert 10 Australian dollar to USD and save as travel expense for going home to kolkata")],"llm_calls": 0},config,context=Context(user_id="user_102"))
    # print(response)
    # print("=="*20)
    print(response["messages"])
    # print(response["messages"][-1].content[0]['text'])
    