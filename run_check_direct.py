"""Run check.py by importing it."""
import sys
import importlib.util

# Load check.py as a module
spec = importlib.util.spec_from_file_location("check", "check.py")
check_module = importlib.util.module_from_spec(spec)

try:
    spec.loader.exec_module(check_module)
    print("\n========================================")
    print("check.py completed successfully!")
except SystemExit as e:
    if e.code == 0:
        print("\n========================================")
        print("check.py completed successfully!")
    else:
        print(f"\n========================================")
        print(f"check.py exited with code {e.code}")
        sys.exit(e.code)
except Exception as e:
    print(f"\n========================================")
    print(f"check.py failed: {e}")
    sys.exit(1)
