# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Add the empty Pydantic input model `GetMyExpenseClaimsInput` after `SearchHandbookInput`, inheriting from `BaseModel` with no fields

- [x] **Step 2:** Write the helper function `_load_expense_claims(asker_id: str) -> list[dict]` that:
  - Opens and reads `data/expense_claims.csv` with Python's `csv.DictReader`
  - Filters rows where `employee_id` matches `asker_id`
  - Converts `amount` from string to int
  - Keeps dates as strings in YYYY-MM-DD format (they're already in that format in the CSV)
  - Sorts the filtered claims by `submitted_on` in descending order (newest first)
  - Returns the list of claim dictionaries
  - Logs a warning to stderr and skips any row with missing required fields

- [x] **Step 3:** Write the `get_my_expense_claims` tool function with:
  - The `@mcp.tool()` decorator (no parameters)
  - Signature: `def get_my_expense_claims(ctx: Context) -> str:`
  - A comprehensive docstring for the AI model describing:
    - What the tool does (returns the asker's expense claims)
    - That it takes no input
    - What it returns: a JSON list of claims, newest first
    - All 8 fields and their types (dates as YYYY-MM-DD, amount as number in rupees)
  - Function body that:
    - Reads `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)`
    - Raises `ValueError("No asker_id in request metadata")` if `asker_id` is None
    - Logs the call with `logger.info("get_my_expense_claims called by %s", asker_id)`
    - Calls `_load_expense_claims(asker_id)` to get the claims
    - Returns `json.dumps(claims, ensure_ascii=False)`

- [x] **Step 4:** Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass

- [ ] **Step 5:** Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033

- [ ] **Step 6:** Run `uv run tools_check.py --as E012` and verify it shows EXP-0031 and EXP-0027 in that order

- [ ] **Step 7:** Run `uv run check.py` and verify all 8 checks pass

## Implementation Notes

**Why this order:** The Pydantic model goes with the other models at the top. The helper function comes before the tool so the tool can call it. The tool function goes at the end where the comment says "Module 3a: add the get_my_expense_claims tool below this line."

**CSV reading:** I'll use Python's standard `csv` module with `DictReader`, which gives each row as a dictionary with the CSV headers as keys. This matches how `expense_claims.csv` is structured.

**Error handling:** I'll wrap the CSV reading in try/except to handle FileNotFoundError (if the CSV doesn't exist) and catch any rows with missing fields by checking if each required field is present and non-empty before adding the claim to the result list.

**Sorting:** Python's `sorted()` with `key=lambda c: c["submitted_on"]` and `reverse=True` will sort newest first. Since the dates are in YYYY-MM-DD format, string sorting gives the correct chronological order.

**Logging:** Following the existing `search_handbook` pattern, I'll log at `logger.info()` level with the asker's ID. Warnings for bad CSV rows will use `logger.warning()`. Both write to stderr.

**Type conversion:** The `amount` field needs to be converted from string to int. I'll use `int(row["amount"])` and catch ValueError if the amount isn't a valid number.
