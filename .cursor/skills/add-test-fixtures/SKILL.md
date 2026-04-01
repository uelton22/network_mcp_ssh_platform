---
name: add-test-fixtures
description: Add CLI output test fixtures for parser testing. Use when capturing device output, creating test data, adding fixture files, or setting up TDD for new commands.
---

# Add Test Fixtures

## Steps

1. **Capture output** from a real device or documentation example.

2. **Save to fixture directory:**
   ```
   tests/fixtures/<vendor>/<command_name>.txt
   ```

3. **Create variations:**
   | Suffix | Content | Purpose |
   |--------|---------|---------|
   | (none) | Multiple entries | Happy path |
   | `_empty` | No entries / headers only | Empty handling |
   | `_single` | One entry | Single item |
   | `_many` | 50+ entries | Performance |

4. **Clean the output** before saving:
   - Remove command echo (first line with the command)
   - Remove trailing prompt line
   - Remove ANSI escape codes
   - Keep all data lines intact

## Naming Convention

**Huawei:** use `display_` prefix with underscores
```
display_interface_brief.txt
display_ospf_peer_brief.txt
display_bgp_peer.txt
display_mpls_ldp_session.txt
```

**Datacom:** use `show_` prefix with underscores
```
show_interface_link.txt
show_ip_ospf_neighbor_brief.txt
show_ip_bgp_summary.txt
show_mpls_ldp_neighbor_brief.txt
```

## Rules
- **Real output only** — never fabricate fixture data
- **Complete output** — include all lines, no truncation
- **Never modify** existing fixtures — add new ones for new scenarios
- Every parser must have at least 3 fixtures (normal, empty, single)
