"""Quick test of split_into_rules."""
from pathlib import Path
import build_index

# Read and clean the handbook
handbook_path = Path("handbook/finance-policy.md")
raw_text = handbook_path.read_text(encoding="utf-8")
cleaned_text = build_index.clean_markdown(raw_text)

# Split into rules
rules = build_index.split_into_rules(cleaned_text)

print(f"Found {len(rules)} rules:")
for rule in rules:
    print(f"  - {rule['rule_id']}: {rule['title']}")

# Test specific rule
fin001 = next(r for r in rules if r["rule_id"] == "FIN-001")
print(f"\nFIN-001 text preview: {fin001['text'][:100]}...")
print(f"Contains '2,500': {'2,500' in fin001['text']}")
print(f"Contains 'FIN-003': {'FIN-003' in fin001['text']}")
print(f"Full content starts with: {fin001['full_content'][:30]}")
