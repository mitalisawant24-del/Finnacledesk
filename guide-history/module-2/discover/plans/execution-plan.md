# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()` implementation
**What changes:** Fill in the `split_into_rules(text)` function (currently raises `NotImplementedError`).

**What it does:** Parse the cleaned handbook text using the given `RULE_ID_PATTERN` regex to find all rule headings. For each match, extract the rule_id (group 1) and title (group 2). Extract the text content from the end of the heading to the start of the next heading (or end of document). Return a list of dicts with keys: `rule_id`, `title`, `text` (trimmed), and `full_content` (formatted as "{rule_id} {title}\n\n{text}").

**Lines affected:** Approximately lines 55-66 (the function body).

### 2. `handbook_search.py` - Add `search()` implementation  
**What changes:** Fill in the `search(question)` function (currently raises `NotImplementedError`).

**What it does:** Call `embed_question(question)` to get the question vector. Call `open_collection()` to get the ChromaDB collection. Query the collection with `query_embeddings=[vector]` and `n_results=TOP_K`. For each result, build a passage dict with rule_id, title, text, source (from metadata), and score (calculated as `max(0, min(1, 1 - distance))`). Return the list of passages.

**Lines affected:** Approximately lines 60-67 (the function body).

### 3. `handbook_search.py` - Add `found_rule_ids()` implementation
**What changes:** Fill in the `found_rule_ids(reply, passages)` function (currently raises `NotImplementedError`).

**What it does:** Use the `RULE_ID` regex to find all rule IDs mentioned in the reply text (via `findall()`). Build a set of rule IDs from the passages list (extract `passage["rule_id"]` for each). Filter the reply's rule IDs to keep only those in the found set. Remove duplicates while preserving first-occurrence order. Return the filtered list.

**Lines affected:** Approximately lines 71-77 (the function body).

## Tests to Write

No new test files planned. The locked `tests/test_module2.py` already provides comprehensive coverage:
- `test_the_handbook_splits_into_its_12_rules()` - validates split_into_rules returns 12 rules
- `test_each_rule_has_its_id_title_and_text()` - validates text boundaries  
- `test_the_closest_rule_comes_first()` - validates search ranking
- `test_passages_are_best_first_with_all_their_fields()` - validates search output format
- `test_only_rule_ids_the_search_found_are_kept()` - validates found_rule_ids filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` - validates end-to-end integration

If needed, I can add extra tests in a new file, but the existing tests cover all requirements.

## What Will NOT Change

**No changes to:**
- `build_index.py`: download_handbook(), clean_markdown(), embed_passages(), build_index(), main()
- `handbook_search.py`: open_collection(), embed_question(), imports, constants (TOP_K, RULE_ID pattern)
- `handler.py`: entire file (already integrates the three functions)
- `gemini_client.py`: entire file
- `main.py`, `ask.py`, `check.py`: entire file
- `ui/`: entire directory
- `tests/test_module2.py`: locked test file
- `pyproject.toml`: dependencies (chromadb==1.5.9 stays pinned)
- `.env`: API keys

## Order of Work

1. **Implement `split_into_rules()`** in `build_index.py` - This is independent and can be tested immediately
2. **Implement `search()`** in `handbook_search.py` - Depends on having rules split (need to build index first)
3. **Implement `found_rule_ids()`** in `handbook_search.py` - Independent, pure Python function
4. **Run tests** - `uv run pytest tests/test_module2.py`
5. **Build index** - `uv run build_index.py` (should output "Rules indexed: 12")
6. **Test via CLI** - `uv run ask.py` with example questions
7. **Run check.py** - `uv run check.py` for code quality

## Success Criteria

All five success criteria from the module prompt must pass:
1. `uv run pytest tests/test_module2.py` - all tests pass (live test skipped)
2. `uv run build_index.py` - ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - shows no citation for FIN-099
5. `uv run check.py` - all checks pass
