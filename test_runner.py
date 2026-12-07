"""Simple test runner to bypass PowerShell issues."""
import sys
sys.path.insert(0, '.')

# Import and run the tests directly
from tests.test_module5 import *

passed = 0
failed = 0

print("Running test_the_signature_is_hmac_sha256_in_hex...")
try:
    test_the_signature_is_hmac_sha256_in_hex()
    print("PASSED")
    passed += 1
except Exception as e:
    print(f"FAILED: {e}")
    failed += 1

print("\nRunning test_a_good_link_works...")
try:
    test_a_good_link_works()
    print("PASSED")
    passed += 1
except Exception as e:
    print(f"FAILED: {e}")
    failed += 1

print("\nRunning test_a_changed_letter_is_refused...")
try:
    test_a_changed_letter_is_refused()
    print("PASSED")
    passed += 1
except Exception as e:
    print(f"FAILED: {e}")
    failed += 1

print("\nRunning test_a_link_signed_with_another_key_is_refused...")
try:
    test_a_link_signed_with_another_key_is_refused()
    print("PASSED")
    passed += 1
except Exception as e:
    print(f"FAILED: {e}")
    failed += 1

print("\nRunning test_a_badly_formed_token_is_refused...")
try:
    test_a_badly_formed_token_is_refused()
    print("PASSED")
    passed += 1
except Exception as e:
    print(f"FAILED: {e}")
    failed += 1

print("\nRunning test_an_expired_link_is_refused...")
try:
    test_an_expired_link_is_refused()
    print("PASSED")
    passed += 1
except Exception as e:
    print(f"FAILED: {e}")
    failed += 1

print("\nRunning test_the_first_click_records_the_decision...")
try:
    test_the_first_click_records_the_decision()
    print("PASSED")
    passed += 1
except Exception as e:
    print(f"FAILED: {e}")
    failed += 1

print("\nRunning test_a_second_click_changes_nothing...")
try:
    test_a_second_click_changes_nothing()
    print("PASSED")
    passed += 1
except Exception as e:
    print(f"FAILED: {e}")
    failed += 1

print("\nRunning test_a_claim_that_is_not_waiting_is_never_changed...")
try:
    test_a_claim_that_is_not_waiting_is_never_changed()
    print("PASSED")
    passed += 1
except Exception as e:
    print(f"FAILED: {e}")
    failed += 1

print("\n" + "="*50)
print(f"Results: {passed} passed, {failed} failed out of 9 tests")
