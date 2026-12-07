# Execution Plan — Module 5

## Files to change

### `links.py` (modify)
Fill in the four functions:

1. **`sign(payload, key)`** — Use `hmac.new()` with `hashlib.sha256` to create the HMAC, then call `.hexdigest()` to get 64 hex characters. Encode the payload as UTF-8.

2. **`make_token(claim_id, decision, expires_at, key)`** — Join the first three parts with dots, sign that string, and append the signature as the fourth part.

3. **`check_token(token, key, now)`** — Parse the token (split by dots, expecting exactly four parts). Validate the format: claim ID matches `EXP-\d+`, decision is `approve` or `reject`, expiry is 1-12 digits, signature is 64 hex characters. Reconstruct the payload (first three parts joined), sign it, and compare with `hmac.compare_digest()`. If the signature matches, check if `now >= expires_at`. Return the appropriate outcome tuple.

4. **`record_decision(conn, claim_id, new_status)`** — Execute `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters `(new_status, claim_id)`. Return `True` if `cursor.rowcount == 1`, otherwise `False`. Do not commit.

## Tests to run

1. **`uv run pytest tests/test_module5.py`** — The locked tests for this module. All must pass.

2. **`uv run pytest`** — All tests from earlier modules must still pass.

3. **`uv run check.py`** — Linting and style checks.

4. **Manual test with `approvals.py list`** — Show that a waiting claim has valid Approve and Reject links.

5. **Manual test with `approvals.py decide`** — Execute a decision link and verify "Decision recorded", then run the same link again and verify "Decision already recorded".

## What we will not do

- We will not change any of the given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`).
- We will not add web routes or change the database schema.
- We will not add logging or configuration for the secret key (that's already in `approvals.py`).
- We will not write additional test files (unless we find a gap in coverage during development, but the locked tests look comprehensive).

## Order of work

1. Implement `sign()` first — it's the foundation for the other functions.
2. Implement `make_token()` next — it uses `sign()`.
3. Implement `check_token()` — the most complex, with format validation and signature comparison.
4. Implement `record_decision()` last — straightforward SQL UPDATE with row count check.
5. Run tests after all four are complete.
