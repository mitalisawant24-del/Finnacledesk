# Execution Plan: Module 3b - Guard and Agent

## Files to Change

### 1. guard.py
**What:** Fill in `refusal_for(text, asker_id)` to detect staff IDs in the message.

**How:** Use a regex to find all staff IDs (pattern `E\d+`, case-insensitive). If any ID found doesn't match the asker's ID (case-insensitive comparison), return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`. Otherwise return None.

**Why this order:** The guard must work first, before the agent runs.

### 2. agent.py
**What:** Fill in `answer(session, text, asker_id)` as a LangGraph StateGraph.

**How:**
- Define the state structure (TypedDict or dict annotations for conversation, ai_calls, steps, tool_results, tokens, reply)
- Create a `model_step(state)` node: call `call_model()` with the conversation and tools, append the AI step, increment ai_calls, add tokens, append the model's Content to conversation, set reply if the model gave text, return updated state
- Create a `tool_step(state)` node: for each tool call from the last model reply, call `call_tool()`, append the tool step, save the result, build the tool_reply() Content and append it to conversation, return updated state
- Create a routing edge: if the last Content has tool_calls and ai_calls < MAX_AI_CALLS, route to "tool_step", else route to END
- Build the StateGraph with START → model_step, model_step → (routing edge) → tool_step or END, tool_step → model_step
- Compile and invoke the graph with the initial state (conversation starting with the user's message, all counters at 0)
- Return the final state with reply, steps, ai_calls, tokens, tool_results

**Why this order:** The agent depends on the guard having run first (handler.py enforces this).

## Tests

### Unit tests (tests/test_module3b.py)
- Guard refuses E012 when asker is E017
- Guard allows no ID or the asker's own ID
- Refused message makes no AI call
- Agent calls tool then answers
- Steps are in order
- Tokens sum correctly
- Agent stops after 4 calls
- Two messages through the chat route

### Integration tests (ask.py)
- Handbook question cites FIN-001
- Claims question mentions EXP-0033
- Refused message shows refusal step only

### Code quality (check.py)
- Passes all lint and format checks

## What Will Not Be Done

- **No changes to handler.py, model_tools.py, mcp_runtime.py, or tests/test_module3b.py:** These files are given and locked.
- **No conversation memory:** Each message starts fresh.
- **No allow-list configuration:** All other-employee IDs are refused.
- **No retry logic:** Tool failures are passed to the model as errors.
- **No extra abstraction:** Keep the agent simple and direct, using the helpers from model_tools.py.

## Unit of Work

This module is one unit: the guard and the agent together make one working privacy boundary and agent loop. Both must be complete for the tests to pass.
