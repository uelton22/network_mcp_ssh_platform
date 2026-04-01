---
name: debug-parser
description: Debug and fix TTP parser issues when CLI output fails to parse correctly. Use when parsers return wrong data, templates don't match output, or when troubleshooting parsing failures.
---

# Debug Parser Issues

## Diagnostic Steps

1. **Get the actual CLI output** that's failing:
   ```python
   raw_output = await driver.run_command("display interface brief")
   print(repr(raw_output))  # Check for hidden characters
   ```

2. **Compare against TTP template** — look for:
   - Whitespace mismatches (tabs vs spaces)
   - Missing/extra fields in output
   - Changed column alignment
   - Header lines not being skipped
   - Special characters in output

3. **Test template in isolation:**
   ```python
   from ttp import ttp
   from pathlib import Path

   template = Path("src/drivers/huawei/templates/display_interface_brief.ttp").read_text()
   parser = ttp(data=raw_output, template=template)
   parser.parse()
   result = parser.result()
   print(result)
   ```

4. **Fix the TTP template** to handle the variation.

5. **Add the problematic output as a new fixture:**
   ```
   tests/fixtures/<vendor>/<command>_variant.txt
   ```

6. **Add test for the new fixture** and verify.

## Common Issues

| Problem | Cause | Fix |
|---------|-------|-----|
| Empty result | Template doesn't match output format | Check spacing and field patterns |
| Partial data | Some lines have different format | Add `{{ _ignore_ }}` or conditional groups |
| Wrong field values | Regex too greedy or too narrow | Adjust `re()` pattern |
| Header parsed as data | No header skip | Add header line before group |
| Multiline values | Field spans lines | Use `ORPHRASE` or multiline groups |

## TTP Debugging Tips
- Use `{{ _ignore_ }}` to skip variable parts
- Use `re("\\S+")` for single-word fields
- Use `ORPHRASE` for fields with spaces
- Use `to_int` / `to_float` for numeric conversion
- Print `repr()` of output to see hidden characters
