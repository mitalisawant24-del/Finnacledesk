"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State that flows through the agent graph."""
    conversation: list[types.Content]
    ai_calls: int
    steps: list[dict]
    tool_results: list[dict]
    input_tokens: int
    output_tokens: int
    total_tokens: int
    reply: str
    tools: list[dict]
    session: ClientSession
    asker_id: str


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Increment AI call counter
    ai_calls = state["ai_calls"] + 1
    
    # Add AI step to the steps list
    steps = state["steps"] + [ai_step(ai_calls, result)]
    
    # Add tokens
    input_tokens = state["input_tokens"] + result["usage_metadata"]["input_tokens"]
    output_tokens = state["output_tokens"] + result["usage_metadata"]["output_tokens"]
    total_tokens = state["total_tokens"] + result["usage_metadata"]["total_tokens"]
    
    # Append the model's Content to conversation
    conversation = state["conversation"] + [result["content"]]
    
    # Set reply if the model gave text
    reply = result["text"] if result["text"] else state["reply"]
    
    return {
        **state,
        "conversation": conversation,
        "ai_calls": ai_calls,
        "steps": steps,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "reply": reply,
    }


async def tool_step(state: AgentState) -> AgentState:
    """Call the tools the model requested and add results to conversation."""
    # Get the last Content from conversation (the model's reply with tool calls)
    last_content = state["conversation"][-1]
    
    # Extract tool calls from the Content's parts
    tool_calls = [part.function_call for part in last_content.parts if part.function_call]
    
    # Call each tool and collect results
    calls_and_results = []
    new_steps = list(state["steps"])
    new_tool_results = list(state["tool_results"])
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        # Add tool step
        new_steps.append(make_tool_step(call.name, result, seconds))        
        # Save result for citations (only if not an error)
        if not isinstance(result, Exception):
            new_tool_results.append({"name": call.name, "data": result})
        
        # Save for tool_reply
        calls_and_results.append((call, result))
    
    # Build the tool_reply Content and append to conversation
    reply_content = tool_reply(calls_and_results)
    conversation = state["conversation"] + [reply_content]
    
    return {
        **state,
        "conversation": conversation,
        "steps": new_steps,
        "tool_results": new_tool_results,
    }


def routing_edge(state: AgentState) -> str:
    """Route to tool_step if model asked for tools and under limit, else END."""
    # Get the last Content from conversation
    last_content = state["conversation"][-1]
    
    # Check if it has tool calls
    has_tool_calls = any(part.function_call for part in last_content.parts)
    
    # Check if we're under the limit
    under_limit = state["ai_calls"] < MAX_AI_CALLS
    
    if has_tool_calls and under_limit:
        return "tool_step"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools
    tools = await list_tools(session)
    
    # Build the StateGraph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    
    # Add edges
    graph.add_edge(START, "model_step")
    graph.add_conditional_edges("model_step", routing_edge)
    graph.add_edge("tool_step", "model_step")
    
    # Compile the graph
    compiled = graph.compile()
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
    }
    
    # Invoke the graph
    final_state = await compiled.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
