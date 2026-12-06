# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Change:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**What I'll add:**
- An empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- A helper function `_load_expense_claims(asker_id: str) -> list[dict]` that reads the CSV, filters by asker, sorts newest first, and returns the claims as dictionaries
- The `@mcp.tool()` decorated function `get_my_expense_claims(ctx: Context) -> str` that reads the asker from meta, calls the helper, and returns JSON

**Why this order:** The helper function goes before the tool function so it can be called from the tool. The Pydantic model goes at the top with the other input models.

## Tests to Run

### Module 3a tests (locked file)
`uv run pytest tests/test_module3a.py` - all 7 tests must pass:
- `test_the_tool_exists`: confirms the tool is registered
- `test_an_employee_sees_only_their_own_claims`: E017 sees only EXP-0033
- `test_claims_come_newest_first`: E012's claims sorted by submitted_on descending
- `test_each_claim_has_the_described_fields`: all 8 fields present and formatted
- `test_the_tool_takes_no_inputs`: input schema has no properties
- `test_a_call_with_no_asker_is_refused`: error message includes "asker"
- `test_an_unknown_employee_gets_no_claims`: E999 returns empty list

### Manual tool tests
- `uv run tools_check.py --as E017`: should list only EXP-0033
- `uv run tools_check.py --as E012`: should list EXP-0031 and EXP-0027, in that order

### Full system check
`uv run check.py` - all 8 checks must pass (this confirms modules 1 and 2 still work)

## What I Will Not Do

**I will not:**
- Change any file except `finnacle_mcp_server/server.py`
- Modify the locked test file `tests/test_module3a.py`
- Change `mcp_runtime.py`, `handler.py`, or any other given file
- Add caching or optimization beyond what's needed
- Build the agent that decides when to call this tool (that's module 3b)
- Add tools to create or update claims (read-only for now)
- Add input validation beyond checking that asker_id exists in meta
- Change the pinned `mcp` version (stays at 1.30.0)

**Why:** This module has one deliverable: the tool. The given files already work and don't need changes. Module 3b will add the agent that uses this tool.
