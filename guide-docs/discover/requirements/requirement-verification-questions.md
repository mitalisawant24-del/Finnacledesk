# Module 6 Requirements Verification Questions

## Question 1: Evals infrastructure location
The task states that `evals/scenarios.yaml`, `evals/test_evals.py`, `evals/conftest.py`, `model_mode.py`, `evals/recordings/`, `.github/workflows/evals.yml`, and `tests/test_module6.py` are "given and already work". However, these files don't currently exist in the workspace. 

**Options:**
A. These files need to be provided/copied from course materials before starting (recommended - follows "given" statement)
B. I should create all the evals infrastructure from scratch based on the four_ways.py pattern
C. The files exist but in a different location that I haven't found yet
D. Other (please describe)

**Recommendation:** A - The task explicitly says these are "given", so they should be provided first.

**[Answer]:** A

## Question 2: Understanding employee contexts
The task mentions adding cases for E012 and E013. Looking at the four_ways.py file, E013 is Sneha Patil (grade 2).

**Options:**
A. E012 and E013 employee details are already defined in data/employees.csv (recommended)
B. I need to create these employee entries
C. The employee IDs are just placeholders and don't need actual employee records
D. Other (please describe)

**Recommendation:** A - The handler.py reads from data/employees.csv, so employees should be pre-defined there.

**[Answer]:** A

## Question 3: Receipt RC-01.png characteristics
The task says receipt-normal from E012 with RC-01.png should be "approved" with rule "AUTO-001". 

**Options:**
A. This is a simple meal receipt under the auto-approval limit (recommended based on "normal" description)
B. This is a larger expense that happens to match AUTO-001 criteria
C. I should examine the actual receipt image to understand what it contains
D. Other (please describe)

**Recommendation:** A - Called "normal" and expects automatic approval, suggesting a standard small meal expense.

**[Answer]:** A

## Question 4: Confirmation flow
The task mentions "confirmed 'yes'" for both cases. This refers to the two-step claim flow from Module 4.

**Options:**
A. Each case includes both the receipt upload message and the confirmation reply "yes" (recommended)
B. Only the confirmation step needs to be in the scenario
C. The confirmation is implied and doesn't need to be in the scenario
D. Other (please describe)

**Recommendation:** A - The handler.py shows a two-step process: upload receipt, then confirm/correct/cancel.

**[Answer]:** A

## Question 5: Recording format and location
The recordings in `evals/recordings/` should contain Gemini's responses for replay mode.

**Options:**
A. Each scenario has its own JSON file in evals/recordings/ with the recorded responses (recommended - matches labs pattern)
B. All recordings are in a single file
C. Recordings are embedded in scenarios.yaml
D. Other (please describe)

**Recommendation:** A - Similar to labs/recordings/four_ways.json pattern.

**[Answer]:** A

## Question 6: Expected AUTO-001 rule
The task expects rule AUTO-001 for the normal receipt.

**Options:**
A. AUTO-001 is the automatic meal approval rule defined in claim_rules.py from Module 4 (recommended)
B. AUTO-001 needs to be created as part of this module
C. The rule ID is just for the test and doesn't need to match actual code
D. Other (please describe)

**Recommendation:** A - Module 4 built the claim rules, so AUTO-001 should already exist.

**[Answer]:** A

---

## Assumptions

1. The evals infrastructure files will be provided before I begin implementation
2. MODEL_MODE=replay will read from pre-recorded responses to avoid Gemini API calls
3. The test expects exactly 14 total scenarios (12 existing + 2 new)
4. Scenarios follow a YAML structure similar to pytest parametrization
5. Each scenario tests end-to-end behavior: receipt upload → confirmation → decision
6. The hallucination rate, cost, and latency metrics are calculated by test_evals.py from the recorded responses
