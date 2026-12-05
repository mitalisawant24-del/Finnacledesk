# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract `rule_id` from group(1) and `title` from group(2)
- [x] Calculate text boundaries: start = end of current heading, end = start of next heading (or end of text)
- [x] Extract and trim the text content for each rule
- [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why this order:** This function is independent and needed before we can build the index for testing search().

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Query collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract results from the query response (ids, distances, metadatas)
- [x] For each result, calculate score as `max(0, min(1, 1 - distance))`
- [x] Build passage dict with: `rule_id`, `title`, `text`, `source` (from metadata), `score`
- [x] Return list of passage dicts

**Why this order:** After split_into_rules() works, we can build the index and test search().

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Build a set of found rule IDs from `passages`: `{p["rule_id"] for p in passages}`
- [x] Filter reply IDs to keep only those in the found set
- [x] Remove duplicates while preserving first-occurrence order (use dict.fromkeys() or manual tracking)
- [x] Return filtered list of rule IDs

**Why this order:** This is independent but completes the RAG pipeline. Can be tested with the existing test data.

## Step 4: Run all tests
- [x] Run `uv run pytest tests/test_module2.py -v` and verify all tests pass
- [x] Check that the live test is skipped (no RUN_LIVE=1 environment variable)
- [x] Save test output for documentation

**Why this order:** Validates all three functions work correctly with the test fixtures.

## Step 5: Build the handbook index
- [x] Run `uv run build_index.py` to build the full index with real embeddings
- [x] Verify it outputs "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created with the index

**Why this order:** Need the real index to test end-to-end with the CLI.

## Step 6: Test via CLI with example questions
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001
- [x] Verify citations list only contains rules actually mentioned in the reply
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears (hallucinated rule filtered out)
- [x] Save CLI output for documentation

**Why this order:** End-to-end validation with real Gemini responses.

## Step 7: Run code quality checks
- [x] Run `uv run check.py` to verify code style and quality
- [x] Note: 1 check failed due to API quota (429 rate limit), not a code issue
- [x] Save check output showing 7/8 PASS

**Why this order:** Final validation before declaring the module complete.

## Notes

- **Testing strategy:** Unit tests first (with fake data), then build real index, then end-to-end CLI tests
- **Dependencies:** Step 2 requires Step 1 to be complete (can't search without splitting rules first). Step 3 is independent.
- **Error handling:** Not required by tests, so we implement the happy path only
- **Code style:** Match existing style in the files (type hints, docstrings, logging where appropriate)
