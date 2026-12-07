"""Quick test of module 5 functions and a sample from other modules."""
import sys
sys.path.insert(0, '.')

# Test module 5
from tests.test_module5 import *

print("Module 5 tests:")
try:
    test_the_signature_is_hmac_sha256_in_hex()
    test_a_good_link_works()
    test_a_changed_letter_is_refused()
    test_the_first_click_records_the_decision()
    test_a_second_click_changes_nothing()
    print("Module 5: ALL PASSED")
except Exception as e:
    print(f"Module 5: FAILED - {e}")
    sys.exit(1)

# Test a sample from earlier modules
from tests.test_module4 import test_a_claim_that_passes_all_three_rules_is_approved

print("\nModule 4 sample test:")
try:
    test_a_claim_that_passes_all_three_rules_is_approved()
    print("Module 4 sample: PASSED")
except Exception as e:
    print(f"Module 4 sample: FAILED - {e}")
    sys.exit(1)

print("\nAll sampled tests passed!")

