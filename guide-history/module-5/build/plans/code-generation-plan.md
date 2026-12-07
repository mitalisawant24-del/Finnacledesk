# Code Generation Plan — Module 5

## Steps

- [x] **Step 1:** Import the required modules at the top of `links.py`: `import hmac`, `import hashlib`, and `import re`.

- [x] **Step 2:** Implement `sign(payload: str, key: bytes) -> str`:
  - Encode `payload` to UTF-8 bytes: `payload.encode('utf-8')`
  - Create HMAC with SHA256: `hmac.new(key, payload_bytes, hashlib.sha256)`
  - Return the hexadecimal digest: `.hexdigest()`

- [x] **Step 3:** Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`:
  - Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
  - Sign the payload: `signature = sign(payload, key)`
  - Return the full token: `f"{payload}.{signature}"`

- [x] **Step 4:** Implement `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`:
  - Handle empty or whitespace: if `not token or not token.strip()`, return `("invalid", "", "")`
  - Split the token: `parts = token.strip().split(".")`
  - Check there are exactly 4 parts: if not, return `("invalid", "", "")`
  - Extract parts: `claim_id, decision, expiry_str, signature = parts`
  - Validate claim ID format: use `re.match(r'^EXP-\d+$', claim_id)`
  - Validate decision: check `decision in ('approve', 'reject')`
  - Validate expiry format: check `re.match(r'^\d{1,12}$', expiry_str)`
  - Validate signature format: check `len(signature) == 64 and all(c in '0123456789abcdef' for c in signature)`
  - If any validation fails, return `("invalid", "", "")`
  - Reconstruct the payload and compute expected signature: `expected = sign(f"{claim_id}.{decision}.{expiry_str}", key)`
  - Compare signatures using `hmac.compare_digest(signature, expected)`
  - If signatures don't match, return `("invalid", "", "")`
  - Convert expiry to int and check if expired: `if now >= int(expiry_str)`, return `("expired", claim_id, decision)`
  - Otherwise return `("ok", claim_id, decision)`

- [x] **Step 5:** Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`:
  - Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
  - Return `True` if `cursor.rowcount == 1`, otherwise return `False`

- [x] **Step 6:** Run `uv run pytest tests/test_module5.py` and verify all tests pass.

- [x] **Step 7:** Run `uv run pytest` to verify all earlier tests still pass.

- [x] **Step 8:** Run `uv run check.py` to verify linting passes.

- [ ] **Step 9:** Run `uv run approvals.py list` to see a waiting claim with links (file RC-10 as E013 first if needed).

- [ ] **Step 10:** Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved", then run again and verify "Decision already recorded".

## Technical notes

**Why `hmac.compare_digest()`:** This function compares two strings in constant time, meaning it always takes the same amount of time regardless of how many characters match. If we used `==`, the comparison would stop at the first mismatch, and an attacker could measure response times to learn the signature one character at a time (a timing attack). By using constant-time comparison, we prevent this.

**Why one guarded UPDATE:** If we read the status first (`SELECT status WHERE claim_id = ?`) and then wrote (`UPDATE ... SET status = ?`), two clicks at the same moment could both see `status = 'manager_review'` and both execute the update. By checking the status in the UPDATE's WHERE clause, SQLite locks the row during the first update, so the second waits and then finds the status already changed.

**Why `rowcount`:** After an UPDATE, `cursor.rowcount` tells us how many rows changed. If it's 1, the WHERE clause matched and this was the first click. If it's 0, the WHERE clause didn't match (the status was not `'manager_review'`), so someone already decided.
