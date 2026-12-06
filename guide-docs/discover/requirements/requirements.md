# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON, sorted newest first. The tool protects privacy: an employee sees only their own claims, never another employee's data, no matter how the AI model phrases the question.

## Functional Requirements

### FR1: Return the asker's claims only
The tool filters `data/expense_claims.csv` by the asker's employee ID and returns only matching rows as a JSON list. Each claim is a dictionary with eight fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (as a number, in rupees), `status`, `submitted_on` (YYYY-MM-DD).

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes, confirming E017 sees only EXP-0033.

### FR2: Sort newest first
Claims are sorted by `submitted_on` date in descending order, so the most recent submission appears first.

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes, confirming E012's claims are ordered EXP-0031 (2026-12-02) before EXP-0027 (2026-11-21).

### FR3: Include all CSV fields
Every claim returned includes all eight fields from the CSV, with `amount` converted to a number and both dates in YYYY-MM-DD format.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes, checking all fields are present and `expense_date` has the correct format.

### FR4: Accept no inputs
The tool has zero input parameters, enforced by a Pydantic model with no fields. The AI model has no way to request another employee's claims.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes, verifying the tool's input schema has no properties.

### FR5: Read the asker from request metadata
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The desk sets this; the model never sees or controls it.

**Test:** `uv run tools_check.py --as E012` and `--as E017` each return only that employee's claims, confirming the asker comes from the runtime, not from the model.

### FR6: Handle unknown employees gracefully
If the asker_id doesn't match any employee in the CSV, the tool returns an empty list `[]`. This is a valid result: the employee has zero claims.

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` passes, confirming E999 gets `[]`.

### FR7: Refuse calls with no asker
If `asker_id` is missing from the request metadata, the tool raises an error with a message that includes the word "asker".

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes, confirming the tool fails with an appropriate error.

## Guardrails

**G1: The model cannot choose whose claims to retrieve.** The tool accepts zero inputs. The asker comes from `_meta`, which the desk sets based on authentication, not from anything the AI model writes. Even if the model is compromised or misled, it has no mechanism to request another employee's data. This is enforced by the Pydantic input model and checked by the test that verifies no input schema properties exist.

**G2: Sensitive data stays in the data files.** The tool reads `expense_claims.csv` on every call; it never caches claims in memory or logs their contents to standard output (which would break the MCP protocol). Logging goes to standard error only, and logs record the asker's ID, not claim details.

**G3: Bad data doesn't break the tool.** If a CSV row has a missing or malformed field, the tool skips that row, logs a warning to stderr, and continues processing good rows. This prevents one bad line from breaking the entire tool. The tool assumes the CSV files exist and are readable; if not, it raises a clear error.

## How Requirements Are Tested

| Requirement | Test Method |
|-------------|-------------|
| FR1 | `test_an_employee_sees_only_their_own_claims`: E017 gets only EXP-0033 |
| FR2 | `test_claims_come_newest_first`: E012's claims are ordered by `submitted_on` descending |
| FR3 | `test_each_claim_has_the_described_fields`: all eight fields present, correct format |
| FR4 | `test_the_tool_takes_no_inputs`: input schema has no properties |
| FR5 | Manual test via `tools_check.py --as E012` and `--as E017` |
| FR6 | `test_an_unknown_employee_gets_no_claims`: E999 returns `[]` |
| FR7 | `test_a_call_with_no_asker_is_refused`: error contains "asker" |
| G1 | FR4 test confirms no inputs; FR5 test confirms asker comes from meta |
| G2 | Code review: no caching, no stdout writes, logging uses stderr |
| G3 | Code review: CSV reading has try/except for missing fields |

All tests are in the locked file `tests/test_module3a.py` except FR5, which uses the given `tools_check.py` script. When all tests pass and `uv run check.py` passes, the module is complete.
