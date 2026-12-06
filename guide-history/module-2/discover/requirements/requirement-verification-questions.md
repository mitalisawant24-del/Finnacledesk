# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should it include the rule's own heading line (e.g., "### **FIN-001 Meals**") or only the content that follows it?

**Options:**
- A. Include the heading in the `text` field
- B. Exclude the heading from `text` (only content below it)
- C. Include it in `full_content` but not in `text`
- D. Other (please describe)

**Recommended:** B - The test expects `full_content` to start with "FIN-001 Meals" (formatted without markdown), suggesting `text` holds only the paragraph content after the heading.

[Answer]: B

---

## Question 2: Whitespace handling in rule text
Should the extracted rule text preserve all original whitespace (line breaks, indentation), or should it be normalized?

**Options:**
- A. Preserve all whitespace exactly as in the handbook
- B. Trim leading/trailing whitespace but keep internal formatting
- C. Normalize to single spaces between words
- D. Other (please describe)

**Recommended:** B - The docstring says "with spaces trimmed", and preserving internal structure (like bullet lists) maintains readability.

[Answer]: B

---

## Question 3: Cosine distance to score conversion
Chroma returns a cosine distance where smaller values mean more similar vectors. How should we handle negative distances or values outside [0, 1]?

**Options:**
- A. Use max(0, min(1, 1 - distance)) to clamp the score
- B. Assume distances are always in [0, 1] and just subtract from 1
- C. Raise an error if distance is outside expected range
- D. Other (please describe)

**Recommended:** A - Defensive programming ensures the score is always valid between 0 and 1, even with floating-point quirks.

[Answer]: A

---

## Question 4: Multiple rule mentions in reply
If the AI mentions the same rule ID multiple times in its reply (e.g., "FIN-001... and FIN-001 again"), should it appear once or multiple times in the returned list?

**Options:**
- A. Each rule ID appears only once (deduplicated)
- B. Rule IDs can repeat if mentioned multiple times
- C. Count mentions and return in order of frequency
- D. Other (please describe)

**Recommended:** A - The docstring says "in the order the reply first names them", implying each ID appears once at its first occurrence.

[Answer]: A

---

## Question 5: Rule ID matching strictness
Should `found_rule_ids()` match rule IDs case-sensitively, and should it match partial patterns like "FIN-01" or "fin-001"?

**Options:**
- A. Exact match only: uppercase letters, hyphen, exactly three digits
- B. Case-insensitive matching (FIN-001 and fin-001 both match)
- C. Allow variations like FIN-01 or FIN-1
- D. Other (please describe)

**Recommended:** A - The given `RULE_ID` regex is `\b[A-Z]+-\d{3}\b`, which enforces uppercase and exactly three digits, matching the handbook format.

[Answer]: A

---

## Question 6: Empty search results
If Chroma returns fewer than TOP_K results (or zero results), what should `search()` return?

**Options:**
- A. Return empty list if no results
- B. Return whatever Chroma provides, even if less than TOP_K
- C. Raise an error if results are empty
- D. Other (please describe)

**Recommended:** B - The test checks `len(passages) <= handbook_search.TOP_K`, meaning we return whatever we find, up to TOP_K.

[Answer]: B

---

## Assumptions

Based on the existing code and tests, I'm making these assumptions:

1. **Handbook structure is consistent:** Every rule starts with the pattern `### **[A-Z]+-\d{3} Title**` and there are exactly 12 rules in the saved handbook.

2. **ChromaDB query format:** The collection's `query()` method accepts `query_embeddings` and `n_results` parameters, and returns a dict with `ids`, `distances`, and `metadatas` lists.

3. **Score interpretation:** A score of 1.0 means perfect match (identical vectors), 0.0 means completely dissimilar. The test expects FIN-003 to have a score > 0.99 when the query vector matches it exactly.

4. **Rule ID extraction uses regex:** The `RULE_ID` pattern in `handbook_search.py` already exists and should be used to find rule IDs in the AI's reply text.

5. **No special error handling needed:** Since the tests use fake data and don't test error cases, we implement the happy path only (valid inputs, existing index, successful embeddings).

6. **Passage field names:** Each passage dict must have exactly these keys: `rule_id`, `title`, `text`, `source`, `score` (from the test assertion `set(passages[0]) >= {"rule_id", "title", "text", "source", "score"}`).
