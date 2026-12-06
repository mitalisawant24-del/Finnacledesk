# Requirements - Module 2: RAG over the Finance Handbook

## Goal

Enable FinnacleDesk to answer questions using the company's Finance handbook instead of Gemini's general knowledge. The desk must show only real handbook rules as sources, never made-up rule IDs.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** `split_into_rules()` extracts 12 individual rules from the handbook text, each with its rule ID (e.g., FIN-001), title (e.g., "Meals"), the rule's content text, and a combined full_content string formatted as "{rule_id} {title}\n\n{text}".

**How it works:** The function uses the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Each rule's text starts after its heading and ends at the next rule's heading (or end of document). Whitespace is trimmed from the beginning and end of each rule's text.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that exactly 12 rules are returned with valid IDs, and `test_each_rule_has_its_id_title_and_text()` verifies that FIN-001's text contains "2,500" but not "FIN-003", proving the text boundaries are correct.

### FR2: Find relevant passages by semantic similarity
**What:** `search()` takes a question string and returns up to TOP_K (5) handbook passages, ordered by relevance from best to worst match. Each passage includes the rule_id, title, text, source, and a similarity score between 0.0 and 1.0.

**How it works:** The question is converted to a vector using `embed_question()` (Gemini embeddings with RETRIEVAL_QUERY task type). The function queries ChromaDB's collection (opened via `open_collection()`) using cosine distance. The score is calculated as `max(0, min(1, 1 - distance))` to ensure it stays in the valid range.

**Test:** `test_the_closest_rule_comes_first()` verifies that FIN-003 ranks first with a score > 0.99 when the fake embedder points directly at it, and `test_passages_are_best_first_with_all_their_fields()` confirms scores are sorted descending and all required fields are present.

### FR3: Filter out hallucinated rule IDs
**What:** `found_rule_ids()` takes the AI's reply text and the list of passages from the search, and returns only the rule IDs that both (a) appear in the reply and (b) were actually found by the search, in the order they first appear in the reply.

**How it works:** Use the `RULE_ID` regex pattern from `handbook_search.py` to extract all rule IDs mentioned in the reply. Build a set of rule IDs from the passages. Return rule IDs that exist in both, preserving order and removing duplicates (each ID appears only once, at its first mention).

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 (hallucinated) is filtered out while FIN-001 (real) is kept, and `test_a_made_up_rule_is_never_shown_as_a_source()` verifies the full integration where handler.py uses `found_rule_ids()` to build citations.

## Guardrails

### G1: Never show fake sources
**Risk:** If the AI invents a rule ID like FIN-099 that doesn't exist in the handbook, showing it as a source would mislead the Finance team.

**Prevention:** `found_rule_ids()` acts as a filter, removing any rule ID from the citations list that wasn't in the search results. Only IDs present in the `passages` parameter are eligible to become citations.

**Verification:** The test `test_a_made_up_rule_is_never_shown_as_a_source()` confirms that when Gemini's reply mentions FIN-099, it doesn't appear in the response's citations list.

### G2: No rule text overlap
**Risk:** If `split_into_rules()` extracts text incorrectly, one rule might include the next rule's content, causing the wrong information to be retrieved.

**Prevention:** Each rule's text extraction stops at the start of the next heading (the next match of `RULE_ID_PATTERN`), ensuring clean boundaries.

**Verification:** The test `test_each_rule_has_its_id_title_and_text()` verifies that FIN-001's text contains its own content ("2,500") but does not contain "FIN-003", which would indicate it captured the next rule.

### G3: Valid similarity scores
**Risk:** Floating-point arithmetic or unexpected ChromaDB behavior could produce scores outside [0, 1], breaking the confidence calculation in handler.py.

**Prevention:** The score calculation uses `max(0, min(1, 1 - distance))` to clamp values into the valid range.

**Verification:** The test `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

## Implementation Notes

- **No changes to given code:** The download, cleaning, embedding, ChromaDB storage, `open_collection()`, `embed_question()`, `handler.py`, and `tests/test_module2.py` remain untouched.

- **ChromaDB version:** Pinned at 1.5.9 (don't change this).

- **Embedding model:** Gemini's `gemini-embedding-2` with task types RETRIEVAL_DOCUMENT (for passages) and RETRIEVAL_QUERY (for questions).

- **Distance metric:** Cosine distance (already configured in ChromaDB collection metadata as `"hnsw:space": "cosine"`).

- **Return format:** `search()` returns a list of dicts, `found_rule_ids()` returns a list of strings.
