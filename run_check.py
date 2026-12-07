"""Run check.py and capture the result."""
import sys
import subprocess

result = subprocess.run([sys.executable, "check.py"], capture_output=True, text=True, cwd=".")
print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr, file=sys.stderr)
sys.exit(result.returncode)
