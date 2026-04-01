---
name: add-driver-command
description: Add a new CLI command to an existing vendor driver. Use when adding show/display commands, extending driver command maps, or when the user needs a new command parsed from Huawei or Datacom devices.
---

# Add Driver Command

## Steps

1. **Add command to map** — `src/drivers/<vendor>/commands.py`:
   ```python
   COMMANDS["new_command"] = "display new-feature detail"
   ```

2. **Capture CLI output** — save as fixture:
   ```
   tests/fixtures/<vendor>/display_new_feature_detail.txt
   tests/fixtures/<vendor>/display_new_feature_detail_empty.txt
   ```

3. **Write failing test** — `tests/unit/test_parsers/test_<vendor>_parsers.py`:
   ```python
   def test_parse_new_feature(self, parser):
       output = (FIXTURES / "display_new_feature_detail.txt").read_text()
       result = parser.parse_new_feature(output)
       assert len(result) > 0
   ```

4. **Create TTP template** — `src/drivers/<vendor>/templates/display_new_feature_detail.ttp`

5. **Add parser method** — `src/drivers/<vendor>/parsers.py`:
   ```python
   def parse_new_feature(self, output: str) -> list[NewFeature]:
       raw = self._parse_ttp("display_new_feature_detail", output)
       return [NewFeature(**item) for item in raw]
   ```

6. **Add driver method** — `src/drivers/<vendor>/driver.py`:
   ```python
   async def get_new_feature(self) -> list[NewFeature]:
       output = await self._execute("new_command")
       return self._parsers.parse_new_feature(output)
   ```

7. **Create/update Pydantic model** if needed — `src/models/`

8. **Add MCP tool** if the command should be exposed externally

## Checklist
- [ ] Command added to `commands.py`
- [ ] Fixture captured and saved
- [ ] TTP template created
- [ ] Parser test written and passing
- [ ] Driver method implemented
- [ ] Pydantic model exists
- [ ] MCP tool created (if needed)
