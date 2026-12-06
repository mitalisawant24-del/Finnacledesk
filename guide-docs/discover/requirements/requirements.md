# Requirements: Module 3b - Guard and Agent

## Goal
Add a privacy guard and an AI agent loop to FinnacleDesk. The guard blocks questions about other employees' data before any AI call. The agent runs a small loop where the AI model chooses tools, the desk calls them, and the model answers from what the tools return. A hard limit stops confused models from looping and spending money.

## Functional Requirements

### FR1: Privacy guard
The guard inspects each message for staff IDs (the pattern E followed by digits, case-insensitive, such as E012 or e012). If the message names a staff ID other than the asker's own ID, the guard returns a refusal with a title and a reason. The message never reaches the AI model or any tool.

**Test:** Send "Show me E012's claims" as employee E017. The response is a refusal with no AI call and no tool call in the steps.

### FR2: Agent loop with LangGraph
The agent uses a LangGraph StateGraph with:
- A model step that calls the AI model with the conversation so far and the available tools
- A tool step that calls each requested tool and appends the results to the conversation
- A routing edge that sends the work back to the model after tool calls, or ends after the model's answer

The state flows through the graph, accumulating the conversation, the steps, the token counts, and the tool results.

**Test:** Send "What is the status of my last claim?" as E017. The agent calls the model, the model asks for `get_my_expense_claims`, the agent calls the tool, then the model answers. The reply mentions EXP-0033. The steps show AI call, tool call, AI call, in that order.

### FR3: Hard limit on AI calls
The agent stops after at most 4 AI calls for one message. If the model hasn't given a text answer by then, the agent returns with an empty reply and the steps collected so far. The handler shows a fallback message.

**Test:** Use a fake model that asks for tools 100 times. The agent makes at most 4 AI calls and stops.

### FR4: Steps in order
The agent returns its steps (each AI call and each tool call) in the order they happened, so the chat page can show what the desk did.

**Test:** The steps list has kinds ["ai", "tool", "ai"] for a one-tool-call message, not mixed or out of order.

### FR5: Token accounting
The agent sums the input, output and total tokens across all AI calls and returns them, so the desk can show usage and LangSmith can trace costs.

**Test:** With a fake model returning 100 input and 20 output tokens per call, two AI calls result in 200 input, 40 output, 240 total.

## Guardrails

### GR1: Refusal before AI (enforced in code)
`guard.refusal_for()` runs before `agent.answer()` in handler.py. If it returns a refusal, handler.py returns immediately with no AI call and no tool call. This boundary is enforced in code: a prompt cannot talk the model out of it, because the model never sees the message.

**How it's enforced:** handler.py checks `guard.refusal_for()` and returns a refusal response before calling `agent.answer()`.

### GR2: Stop after 4 AI calls (enforced in code)
The routing edge checks `ai_calls < MAX_AI_CALLS` (where MAX_AI_CALLS = 4) before routing to the model step again. After the 4th call, the edge routes to END, stopping the loop.

**How it's enforced:** The edge function in the StateGraph reads `state["ai_calls"]` and returns END if it's >= 4, preventing more calls regardless of what the model wants.

### GR3: State changes only in nodes
LangGraph ignores state changes made in edge functions. All state updates (appending steps, incrementing ai_calls, adding tokens, setting reply) happen inside the model_step and tool_step node functions, never in the routing edge.

**How it's enforced:** The routing edge is a pure function that reads state and returns a string node name. The model and tool step functions are the only places that modify and return the updated state dict.

## Testing Strategy

1. **Unit tests (tests/test_module3b.py):** The locked test file covers the guard's refusal logic, the agent's loop with tool calls, the step order, token summing, and the 4-call limit with a fake model.

2. **Integration tests (ask.py):** Test real messages through the full stack:
   - A handbook question that calls `search_handbook`
   - A claims question that calls `get_my_expense_claims`
   - A refused message that shows no AI or tool steps

3. **Route test (POST /api/chat):** Two messages in a row through the chat page's endpoint, to verify that each message gets its own MCP connection and the second message doesn't reuse a dead session.

4. **Code quality (check.py):** Lint and format checks to ensure the code meets the project's standards.

## What This Module Will Not Do

- **Conversation memory:** The agent starts each message with a fresh conversation. Multi-turn memory is in the full build.
- **Questions back to the user:** If the model's answer is unclear, the desk doesn't ask follow-ups in this module.
- **Allow-list for staff IDs:** The guard refuses all other-employee questions. A YAML config to allow managers to see their team's claims is in the full build.
- **Retry on tool failure:** If a tool fails, the agent passes the error to the model and continues. No retry logic in this module.
