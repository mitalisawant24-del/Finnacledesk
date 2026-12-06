# Requirements Verification Questions - Module 3a

## Questions

### 1. What should the tool return when the employee has no claims?
An employee might have zero claims in the CSV. Should the tool return an empty list `[]` or raise an error?

**Options:**
- A. Return an empty list `[]` (recommended - it's valid data: the employee has zero claims)
- B. Return an error message
- C. Return null
- D. Other (please describe)

**Why A is recommended:** An empty list is a valid result that the AI model can describe to the user ("You have no expense claims"). An error would falsely suggest something went wrong.

**[Answer]:** A

---

### 2. What should the tool return for the employee_id field in each claim?
The CSV has employee_id already. Should we include it in every claim returned, or omit it since the tool already knows who is asking?

**Options:**
- A. Include employee_id in every claim (recommended - matches the test expectation and makes each claim self-contained)
- B. Omit employee_id since the asker is already known
- C. Include it only once at the top level
- D. Other (please describe)

**Why A is recommended:** The test checks for `employee_id` in each claim. Including it makes the data self-documenting and matches the CSV structure exactly.

**[Answer]:** A

---

### 3. How should the tool handle missing or malformed data in the CSV?
If a row in expense_claims.csv has a missing field (like no amount or no date), what should happen?

**Options:**
- A. Skip that row and log a warning to stderr (recommended - protects the user from bad data)
- B. Return the row with the missing field as null or empty string
- C. Raise an error and stop
- D. Other (please describe)

**Why A is recommended:** The tool should be defensive. Returning partial data might mislead the AI model; raising an error would break the tool entirely. Skipping bad rows and logging lets the tool work with good data while recording the problem.

**[Answer]:** A

---

### 4. Should the amount field be a number or a string?
The CSV has amounts like `650` and `4200`. Should the JSON return them as numbers (`650`) or strings (`"650"`)?

**Options:**
- A. Return as numbers (recommended - easier for the model to reason about amounts)
- B. Return as strings to preserve exact CSV format
- C. Return as formatted strings with currency symbol like "₹650"
- D. Other (please describe)

**Why A is recommended:** Numbers let the model compare amounts or sum them if needed in future features. The description will say "amounts in rupees" so the model knows the currency.

**[Answer]:** A

---

### 5. What date format should submitted_on use?
The CSV has `submitted_on` dates. The tool description will say dates are YYYY-MM-DD. Should `submitted_on` follow the same format, or should it be different (like a timestamp)?

**Options:**
- A. YYYY-MM-DD format, same as expense_date (recommended - consistency and matches test expectations)
- B. ISO 8601 timestamp with time (YYYY-MM-DDTHH:MM:SSZ)
- C. Leave as-is from CSV
- D. Other (please describe)

**Why A is recommended:** The test checks that `expense_date` equals "2026-12-07". Using the same format for both date fields keeps the data consistent and simple.

**[Answer]:** A

---

### 6. Should the tool validate that the asker_id exists in employees.csv?
The tool reads asker_id from the request meta. If that ID isn't in employees.csv, should we check and raise an error, or just return an empty list?

**Options:**
- A. Don't validate; just filter expense_claims.csv by asker_id and return what matches, even if empty (recommended - simpler and faster)
- B. Validate the asker_id against employees.csv and raise an error if unknown
- C. Validate and log a warning but still return results
- D. Other (please describe)

**Why A is recommended:** The test expects unknown employee E999 to get an empty list, not an error. The desk's authentication already ensures the asker_id is real; the tool doesn't need to check again.

**[Answer]:** A

---

## Assumptions

Based on the given files and the test requirements, I'm assuming:

1. **The CSV files are trusted and well-formed.** I'll add defensive checks for missing fields, but I assume the files exist and are readable.

2. **The tool reads the CSV on every call.** This is a learning project running on a laptop, so I won't add caching. The CSV is small (6 claims), so reading it each time is fast and always up-to-date.

3. **The tool never modifies the CSV files.** This is a read-only tool. Creating or updating claims would be a separate tool.

4. **The sorting "newest first" means by `submitted_on` date.** The test shows E012's claims come back as EXP-0031 (submitted 2026-12-02) before EXP-0027 (submitted 2026-11-21), so I'll sort descending by `submitted_on`.

5. **All eight fields from the CSV go into each claim.** The test checks for `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, and `submitted_on`. I'll return all of them in that order.

6. **The tool description is written for the AI model, not for a human developer.** I'll describe what the tool returns, the field meanings, and date formats, so the model knows how to interpret the data when answering a user's question.

7. **Errors are raised as Python exceptions.** If there's no asker_id, I'll raise a ValueError with a clear message. The MCP library will catch it and return an error result.

8. **Standard error (stderr) is for logging.** I'll use Python's `logging` module with a logger, which writes to stderr by default. The existing `search_handbook` tool logs to `logger.info`, so I'll follow that pattern.
