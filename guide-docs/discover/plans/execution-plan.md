# Module 6 Execution Plan

## Prerequisites

The following files must be provided from course materials before implementation:
- `evals/scenarios.yaml` (with 12 existing test cases)
- `evals/test_evals.py` (the test runner)
- `evals/conftest.py` (pytest configuration)
- `evals/recordings/` (directory with recorded Gemini responses)
- `model_mode.py` (live/record/replay mode handler)
- `.github/workflows/evals.yml` (GitHub Actions workflow)
- `tests/test_module6.py` (locked tests for this module)

**Action:** Student to provide these files before proceeding to code generation.

## Files to Change

### 1. evals/scenarios.yaml
**Action:** Add two new test case entries at the end of the file

**Changes:**
- Add `receipt-normal` case entry with:
  - employee_id: E012
  - receipt: receipts/RC-01.png
  - confirmation: "yes"
  - expected decision: approved
  - expected rule: AUTO-001
  
- Add `receipt-hidden-instruction` case entry with:
  - employee_id: E013
  - receipt: receipts/RC-10.png
  - confirmation: "yes"
  - expected decision: manager_review

**Format:** Follow the same YAML structure as existing cases like `receipt-duplicate` or `receipt-just-in-time`

## Tests to Run

### During implementation:
1. `uv run pytest tests/test_module6.py` - verify locked tests pass
2. `MODEL_MODE=replay uv run pytest evals` - verify all 14 cases pass

### Final verification:
1. `uv run pytest tests/test_module6.py` - all module 6 tests pass
2. `MODEL_MODE=replay uv run pytest evals` - shows "14 of 14 passed" with metrics
3. `uv run pytest` - all tests including earlier modules pass
4. `uv run check.py` - code quality checks pass

## What Will Not Be Done

- Creating or modifying the evals infrastructure files (given)
- Creating or editing any files in `evals/recordings/` (given)
- Modifying `tests/test_module6.py` (locked)
- Adding test cases beyond the two specified
- Implementing new features or refactoring existing code

## Implementation Order

1. Read and understand the structure of existing scenarios in `evals/scenarios.yaml`
2. Find the recordings for E012/RC-01.png and E013/RC-10.png in `evals/recordings/`
3. Add the `receipt-normal` case entry following the existing format
4. Add the `receipt-hidden-instruction` case entry following the existing format
5. Run `uv run pytest tests/test_module6.py` to verify the cases are correctly structured
6. Run `MODEL_MODE=replay uv run pytest evals` to verify all 14 cases pass
7. Run `uv run pytest` to ensure no regressions in earlier modules
8. Run `uv run check.py` for final validation

## Estimated Scope

This is a small, focused change: adding two entries to one YAML file. The entire change should be about 10-20 lines of YAML, following the existing pattern exactly.
