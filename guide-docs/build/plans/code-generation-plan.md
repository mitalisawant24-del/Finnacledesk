# Code Generation Plan: Module 3b - Guard and Agent

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module for regex pattern matching
- [x] Define the staff ID pattern: `E\d+` (E followed by one or more digits), case-insensitive
- [x] Find all staff IDs in the text using `re.findall()`
- [x] Normalize the asker_id to uppercase for comparison
- [x] For each found ID, normalize it to uppercase and compare with asker_id
- [x] If any found ID doesn't match the asker_id, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- [x] If no other IDs found, return None

## Step 2: Import required LangGraph components in agent.py
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import `TypedDict` from `typing` for state annotation
- [x] Import `types` from `google.genai` for Content objects
- [x] Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

## Step 3: Define the state structure in agent.py
- [x] Create `AgentState` TypedDict with fields: `conversation` (list), `ai_calls` (int), `steps` (list), `tool_results` (list), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `reply` (str), `tools` (list), `session` (ClientSession), `asker_id` (str)

## Step 4: Implement model_step() in agent.py
- [x] Extract conversation, tools from state
- [x] Call `await call_model(conversation, tools)`
- [x] Increment `ai_calls` by 1
- [x] Add `ai_step(ai_calls, result)` to `steps`
- [x] Add tokens: `input_tokens += result["usage_metadata"]["input_tokens"]` (and output, total)
- [x] Append `result["content"]` to conversation
- [x] If `result["text"]` is not empty, set `reply = result["text"]`
- [x] Return updated state

## Step 5: Implement tool_step() in agent.py
- [x] Extract the last Content from conversation (the model's reply with tool calls)
- [x] Get the tool_calls from that Content's parts
- [x] For each tool call: call `await call_tool(session, call.name, call.args, asker_id)`, catching exceptions
- [x] For each tool call result: add `tool_step(call.name, result, seconds)` to steps
- [x] Save each result as `{"name": call.name, "data": result}` in tool_results
- [x] Build the tool_reply Content with `tool_reply(list of (call, result) tuples)`
- [x] Append the tool_reply Content to conversation
- [x] Return updated state

## Step 6: Implement routing_edge() in agent.py
- [x] Extract the last Content from conversation
- [x] Check if it has function_call parts (tool_calls)
- [x] Check if `ai_calls < MAX_AI_CALLS`
- [x] If both true, return "tool_step"
- [x] Otherwise return END

## Step 7: Build the StateGraph in answer()
- [x] Create `StateGraph(AgentState)`
- [x] Add node "model_step" with the model_step function
- [x] Add node "tool_step" with the tool_step function
- [x] Add edge from START to "model_step"
- [x] Add conditional edge from "model_step" using routing_edge
- [x] Add edge from "tool_step" to "model_step"
- [x] Compile the graph

## Step 8: Initialize and invoke the graph in answer()
- [x] Get tools list with `await list_tools(session)`
- [x] Create initial state with:
  - conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - ai_calls: 0
  - steps: []
  - tool_results: []
  - input_tokens, output_tokens, total_tokens: 0
  - reply: ""
  - tools, session, asker_id from parameters
- [x] Invoke the graph with `await graph.ainvoke(initial_state)`
- [x] Extract and return the final state as a dict with keys: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results
