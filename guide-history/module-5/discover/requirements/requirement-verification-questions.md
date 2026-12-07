# Requirements Verification Questions — Module 5

## Assumptions

Based on the given files and tests, I am making these assumptions:

1. **Claim ID format**: Claim IDs follow the pattern `EXP-` followed by digits (like `EXP-0035`), as shown in the tests.
2. **Decision values**: Only `approve` and `reject` are valid decisions, as shown in `approvals.py`.
3. **Expiry format**: Expiry times are Unix timestamps (seconds since 1970 UTC), always integers.
4. **Signature length**: HMAC-SHA256 produces exactly 64 hexadecimal characters.
5. **Token validation**: Each part of the token must be validated independently before accepting it.
6. **Database transaction**: The `record_decision()` function runs inside a transaction controlled by `approvals.py`, so it should not commit or rollback on its own.

## Questions

If any of these assumptions are wrong, or if you have a different preference, please let me know in the `[Answer]:` line.

### Question 1: Token validation strictness
When checking a token's format, should we validate that the claim ID matches the pattern `EXP-` followed by digits?

A. Yes, only accept claim IDs matching `EXP-\d+` (recommended — matches the test examples and prevents garbage tokens)
B. No, accept any non-empty claim ID as long as the signature is valid
C. Other (please describe)

**Recommendation:** A — The tests use `EXP-0035` format, and validating the pattern prevents accepting malformed tokens.

[Answer]: A

### Question 2: Expiry boundary condition
When a token's expiry time equals the current time (now == expires_at), should it be considered expired?

A. Yes, expired (recommended — the test checks `NOW` and `NOW - 1` are both expired; the boundary is "at or after")
B. No, still valid
C. Other (please describe)

**Recommendation:** A — The docstring says "at or after" and the test confirms `NOW` itself is expired.

[Answer]: A

### Question 3: Empty or whitespace-only tokens
How should we handle tokens that are empty strings or contain only whitespace?

A. Return `("invalid", "", "")` immediately (recommended — fastest rejection of junk input)
B. Try to parse them and let them fail signature validation
C. Other (please describe)

**Recommendation:** A — Checking early saves unnecessary processing.

[Answer]: A

### Question 4: Case sensitivity for decisions
Should the decision part of the token be case-sensitive?

A. Yes, only lowercase `approve` and `reject` are valid (recommended — matches the constants in `approvals.py`)
B. No, accept any case (e.g., `Approve`, `REJECT`)
C. Other (please describe)

**Recommendation:** A — The tests and `approvals.py` use lowercase consistently.

[Answer]: A

### Question 5: Signature comparison timing
The rules say to use `hmac.compare_digest` to prevent timing attacks. Should we also use it for comparing other parts of the token?

A. No, only use it for the signature comparison (recommended — that's where timing attacks matter)
B. Yes, use it for all string comparisons in token validation
C. Other (please describe)

**Recommendation:** A — Timing attacks target cryptographic secrets (the signature), not public data like claim IDs or decisions.

[Answer]: A

### Question 6: Record decision return value on database errors
If the UPDATE statement in `record_decision()` raises an exception (not related to foreign key or the WHERE clause), what should happen?

A. Let the exception propagate; `approvals.py` will handle rollback (recommended — clean separation of concerns)
B. Catch it and return False
C. Other (please describe)

**Recommendation:** A — The function's contract is to return True/False based on whether the update changed a row, not to handle database errors.

[Answer]: A
