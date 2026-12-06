# Requirements Verification Questions: Module 3b

## Question 1: Staff ID detection pattern
When detecting staff IDs in the message, should the guard:

**A. Match only the exact pattern E followed by digits (E012, E017), case-insensitive** ✓ Recommended  
This matches the format shown in employees.csv and test cases.

B. Also match variations like "employee 012" or "staff 012"  
This catches more variations but could have false positives.

C. Only match uppercase (E012) and reject lowercase (e012)  
This is stricter but the tests expect case-insensitive matching.

D. Other (please describe)

**Why A:** The tests use "E012" and "e012", and employees.csv shows the standard format is E followed by digits.

[Answer]: A

---

## Question 2: Refusal message wording
When refusing a message that asks about another employee's claims, the title and reason should be:

**A. Title: "Access denied", Reason: "You can only view your own expense claims."** ✓ Recommended  
Clear and matches the security boundary.

B. Title: "Invalid request", Reason: "Cannot access other employees' data."  
More technical but less friendly.

C. Title: "Not allowed", Reason: "Staff ID [ID] belongs to another employee."  
Explicitly names the ID but might be too revealing.

D. Other (please describe)

**Why A:** It's clear, friendly, and focuses on what the user can do rather than what they can't.

[Answer]: A

---

## Question 3: LangGraph state structure
The state dict that flows through the graph should contain:

**A. conversation (list of Content), ai_calls (int), steps (list), tool_results (list), input_tokens, output_tokens, total_tokens, reply (str)** ✓ Recommended  
This matches what the agent needs to track and what must be returned.

B. Only conversation and reply, computing the rest at the end  
Simpler but harder to enforce the 4-call limit mid-loop.

C. Add a "stopped_early" flag to show when the limit was hit  
More detail but not required by the tests.

D. Other (please describe)

**Why A:** The state needs to accumulate all the data the function must return, and the ai_calls counter is needed to enforce the limit in the routing edge.

[Answer]: A

---

## Question 4: When the agent hits the 4-call limit
If the model hasn't given a text answer after 4 AI calls:

**A. Return with reply="" and the steps collected so far** ✓ Recommended  
The tests expect ai_calls <= 4, and the handler shows a fallback message if reply is empty.

B. Add one more call to force an answer  
This exceeds the limit.

C. Return an error message as the reply  
The agent shouldn't write its own error; handler.py has FINANCE_TEAM_REPLY for empty replies.

D. Other (please describe)

**Why A:** The test checks that ai_calls <= 4 and that the agent stops without an answer if the model keeps asking for tools.

[Answer]: A

---

## Question 5: Tool step order in the results
When the model asks for multiple tools in one call, the tool step should:

**A. Call them one by one and add each tool_step() to the steps list in order** ✓ Recommended  
This matches the "steps in the order they happened" requirement.

B. Call them in parallel and add all steps at once  
Faster but the MCP library's call_tool is async, and parallel calls would need gathering.

C. Only show one combined "Called N tools" step  
Simpler but loses the detail the tests expect.

D. Other (please describe)

**Why A:** The requirement says "steps in the order they happened", and model_tools.py provides tool_step() for each call.

[Answer]: A

---

## Question 6: Where the routing edge logic goes
The edge that decides whether to continue to the tool step or end should:

**A. Check if tool_calls is non-empty and ai_calls < MAX_AI_CALLS** ✓ Recommended  
This enforces the limit and routes based on what the model asked for.

B. Only check if tool_calls is non-empty  
This doesn't enforce the 4-call limit.

C. Check ai_calls first, then tool_calls  
Same logic, different order; either works.

D. Other (please describe)

**Why A:** The edge must enforce the limit and route to tools only if the model asked for them.

[Answer]: A

---

## Assumptions

1. **Staff ID format:** The pattern is `E` followed by digits (like E012, E017), case-insensitive, as shown in employees.csv and the test cases.

2. **Guard runs first:** handler.py already calls guard.refusal_for() before agent.answer(), so the guard doesn't need to check again inside the agent.

3. **MCP session lifecycle:** mcp_runtime.py manages the session lifecycle, and agent.answer() receives an open session to use.

4. **LangGraph version:** Using langgraph 1.2.16 as pinned in pyproject.toml.

5. **State changes in edges:** LangGraph ignores state changes in edges, so all state updates (appending to steps, incrementing counters, updating tokens) happen inside the node functions.

6. **Conversation starts with user message:** The agent starts the conversation list with one Content: the user's text message.

7. **Tool results format:** Each tool result is stored as {"name": tool_name, "data": result_data} to match what handler.py expects for _add_citations().

8. **Empty reply handling:** If the agent returns reply="", handler.py shows FINANCE_TEAM_REPLY ("I couldn't answer that here. Please contact the Finance team.").
