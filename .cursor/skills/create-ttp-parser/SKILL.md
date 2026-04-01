---
name: create-ttp-parser
description: Create TTP parser templates for CLI command output. Use when parsing CLI output, creating TTP templates, adding parsers for new commands, or when the user mentions TTP, parsing, or template creation.
---

# Create TTP Parser Template

## TDD Workflow

1. **Save fixture:** `tests/fixtures/<vendor>/<command>.txt`
2. **Write failing test:** `tests/unit/test_parsers/test_<vendor>_parsers.py`
3. **Create template:** `src/drivers/<vendor>/templates/<command>.ttp`
4. **Run test → GREEN**
5. **Add edge cases:** `_empty.txt`, `_single.txt`

## TTP Patterns

### Tabular Output
```
<group name="interfaces">
{{ name | re("\\S+") }} {{ oper_status }} {{ protocol_status }}
</group>
```

### Key-Value Output
```
<group name="device">
Hostname: {{ hostname }}
Model: {{ model }}
Version: {{ version }}
</group>
```

### Nested Sections
```
<group name="interfaces">
interface {{ name }}
 <group name="config">
 description {{ description | ORPHRASE }}
 ip address {{ ip_address }} {{ subnet_mask }}
 </group>
</group>
```

### Tabular with Header Skip
```
<group name="neighbors">
{{ router_id | IP }} {{ priority | to_int }} {{ state }} {{ address | IP }} {{ interface }}
</group>
```

## Useful TTP Functions
- `re("pattern")` — regex match
- `ORPHRASE` — match rest of line including spaces
- `to_int` — convert to integer
- `IP` — match IP address
- `MAC` — match MAC address
- `exclude("pattern")` — skip lines matching pattern

## Test Template

```python
FIXTURES = Path(__file__).parent.parent.parent / "fixtures" / "<vendor>"

class TestCommandParser:
    def test_parse_normal(self, parser):
        output = (FIXTURES / "<command>.txt").read_text()
        result = parser.parse_<command>(output)
        assert len(result) > 0

    def test_parse_empty(self, parser):
        output = (FIXTURES / "<command>_empty.txt").read_text()
        result = parser.parse_<command>(output)
        assert result == []
```

## Reference
- See `docs/architecture/tdd-strategy.md` for full TDD strategy
