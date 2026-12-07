# Requirements — Module 5: Signed Links and First Click Wins

## Goal

Fill in four functions in `links.py` so that manager approval links cannot be forged or altered, and only the first decision counts when the manager clicks Approve or Reject.

## Functional Requirements

### FR1: Sign a payload with HMAC-SHA256
`sign(payload, key)` creates a signature using HMAC-SHA256. The payload is encoded as UTF-8, and the result is 64 lowercase hexadecimal characters.

**Test:** Call `sign("EXP-0035.approve.1800172800", KEY)` and verify it returns `"c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"`. Check that signing different payloads or using different keys produces different signatures.

### FR2: Make a signed token
`make_token(claim_id, decision, expires_at, key)` creates a token in the form `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots.

**Test:** Create a token for `EXP-0035`, decision `approve`, expiry `LATER`, and verify it starts with `"EXP-0035.approve."` and has exactly three dots. Verify that `check_token()` returns `("ok", "EXP-0035", "approve")` for this token.

### FR3: Validate a token
`check_token(token, key, now)` validates a token's format, signature, and expiry. It returns `(outcome, claim_id, decision)`:
- `outcome` is `"ok"` if valid and not expired, `"expired"` if the signature is good but `now >= expires_at`, or `"invalid"` for any other problem (wrong format, bad signature, wrong key).
- For `"invalid"`, return empty strings for `claim_id` and `decision`.
- Claim IDs match the pattern `EXP-` followed by digits. Decisions are `approve` or `reject`. Expiry is 1 to 12 digits. The signature is exactly 64 hexadecimal characters.
- Compare signatures using `hmac.compare_digest()` to prevent timing attacks that could reveal the signature one character at a time.

**Test:** Create a good token and verify it returns `("ok", ...)`. Change one character in any part (signature, decision, claim ID, expiry) and verify it returns `("invalid", "", "")`. Sign with a different key and verify `"invalid"`. Use an expiry of `NOW - 1` or `NOW` and verify `("expired", claim_id, decision)`.

### FR4: Record the manager's decision (first click wins)
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` (either `"approved"` or `"rejected"`) and sets `decided_by` to `"manager"`, but only if the claim's current status is `"manager_review"`. It returns `True` if the update changed a row (this click was first) or `False` if the status was already something else (someone decided already).

The WHERE clause is `WHERE claim_id = ? AND status = 'manager_review'`, so two clicks at the same moment cannot both succeed: SQLite's row-level locking ensures one waits for the other, and the second sees the status is no longer `"manager_review"`.

The function does not commit; `approvals.py` manages the transaction.

**Test:** Insert a claim with status `"manager_review"`. Call `record_decision(conn, claim_id, "approved")` and verify it returns `True` and the status is now `"approved"` with `decided_by = "manager"`. Call it again with `"rejected"` and verify it returns `False` and the status is still `"approved"`. Test with a claim that has status `"refused"` and verify it returns `False` and the status does not change.

## Guardrails

### G1: Links cannot be forged or altered
**What must never happen:** An attacker changes the claim ID, decision, or expiry in a link, and the system accepts it.

**How code enforces it:** Every token carries an HMAC-SHA256 signature made with a secret key (32 random bytes in `data/approval.key`, readable only by the desk). Changing a single character in the token breaks the signature, and `check_token()` returns `"invalid"`. The key never leaves `approvals.py` and is never logged or printed. Signatures are compared with `hmac.compare_digest()`, which takes constant time regardless of how many characters match, so an attacker cannot learn the signature one byte at a time by measuring response times.

### G2: Only the first decision counts
**What must never happen:** The manager clicks Approve twice, or clicks Approve and then Reject, and the second click changes the claim's status.

**How code enforces it:** `record_decision()` uses one guarded UPDATE: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause checks that the status is still `"manager_review"`, so the update changes a row only if no one has decided yet. The function returns the update's row count (1 if this click was first, 0 otherwise). Two clicks at the same moment cannot both succeed because SQLite locks the row during the first UPDATE, so the second waits, then sees the status is no longer `"manager_review"` and changes nothing. We do not read the status and then write: that would create a race condition where both clicks pass the read.

## Summary

The four functions work together: `sign()` and `make_token()` create a link the manager can open, `check_token()` validates it on every request (the GET to show the confirm page, and the POST when Confirm is pressed), and `record_decision()` updates the database only once. The secret key and the guarded UPDATE are what keep the desk secure: no forged links, no double decisions.
