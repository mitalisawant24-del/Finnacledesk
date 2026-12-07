# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.The architecture uses separate components for handling chat requests, processing messages, and retrieving information. In Module 3b, I use a LangGraph agent with a model node, a tool node, and a routing edge to control how the agent works.

2.
3. The system prevents employees from accessing other employees' expense claims. In Module 3b, handler.py uses guard.refusal_for() before calling the AI agent, and the agent has a maximum limit of 4 AI calls. In Module 4, claim_rules.py makes the actual claim decision using three rules: FIN-001 (meal limit), FIN-003 (submission deadline), and FIN-008 (duplicate claim). A duplicate claim is refused, while claims that need further checking go to manager review. In Module 5, approvals.py handles the manager's decision through signed approval and rejection links. The system records only the first decision and refuses reused or modified links.
4. The call_gemini() function in gemini_client.py wraps the Gemini API call with tenacity's retry decorator, configured for 3 attempts with exponential backoff (1s, 2s, 4s waits). If all attempts fail, it raises GeminiAPIError which handler.py converts to a friendly apology message shown to the employee. This prevents temporary network issues or API overloads from breaking the desk.
5. The submitted_on field uses the YYYY-MM-DD date format, the same as expense_date. For example, claim EXP-0031 has a submission date of 2026-12-02, which keeps both date fields consistent.
6. Module 4 uses a decision table from the rules configuration and a set of (vendor, date) pairs to identify duplicate claims efficiently. The duplicate check uses normalized vendor names, so differences in capitalization or extra spaces do not hide duplicates. In Module 5, a state machine controls the claim's status: waiting, approved, or rejected. Signed links allow the manager to approve or reject a claim, and the system ensures that only the first decision is recorded.
7. Each answer's cost comes from the token counts returned in the response's usage_metadata field (input, output, and total tokens), which the @traceable decorator sends to LangSmith for cost tracking. A typical simple question uses around 15-30 total tokens and completes in under 2 seconds, though the exact numbers depend on question length and answer complexity.
8. I worked on Modules 4, 5, and 6 of FinnacleDesk. In Module 4, I implemented claim decision logic in claim_rules.py, including meal limits, submission deadlines, and duplicate checks. In Module 5, I implemented the manager approval workflow, where claims can be approved or rejected using secure, signed links. The system records the first decision only, prevents duplicate decisions, and refuses tampered links. In Module 6, I added two test cases to the evals suite: receipt-normal (testing automatic approval) and receipt-hidden-instruction (testing manager review for poisoned receipts). The evals run in replay mode using pre-recorded Gemini responses, so they give consistent results without API costs. I verified the project using 62 passing tests, 14 of 14 evals passing in replay mode, and all check.py validations passed.

