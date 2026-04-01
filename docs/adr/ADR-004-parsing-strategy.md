# ADR-004: Parsing Strategy

**Status:** Accepted
**Date:** 2026-03-05
**Decision Makers:** Architecture Team

---

## Context

Network devices return CLI output as unstructured text. This text must be converted to structured JSON for the Digital Twin model. The platform supports two vendors with different output formats:

- **Huawei VRP:** All output is text-based. `display` commands with tabular and key-value output.
- **Datacom DmOS:** All output is text-based. `| display json` is **NOT supported**. `| csv` is available for some commands but limited.

The parsing solution must be:
- Reliable with varying output formats
- Maintainable as new commands are added
- Testable via TDD with captured CLI outputs
- Extensible to new vendors

## Decision

### Primary: TTP (Template Text Parser)

TTP is the **primary parsing engine** for both Huawei and Datacom.

**Why TTP:**
- Templates look like the CLI output itself (intuitive to write)
- Native support for groups, nested structures, and conditionals
- Better than TextFSM for complex, multi-section outputs
- Lower learning curve for network engineers
- Active Python library with good documentation

### Secondary: TextFSM (Fallback)

TextFSM is used as fallback for commands where:
- An NTC-templates community template already exists
- TTP template would be overly complex for simple tabular output

### Tertiary: Raw Output

For commands with no template available, return cleaned raw text and log a warning.

### Parsing Priority Chain

```
CLI Output → TTP template exists? → Parse with TTP → Validate with Pydantic
                                ↓
                  TextFSM template exists? → Parse with TextFSM → Validate
                                         ↓
                           Return raw text + log warning
```

### TDD Methodology for Parsers

Every parser is developed with TDD:

1. **Capture** real CLI output from device
2. **Save** as fixture: `tests/fixtures/<vendor>/<command>.txt`
3. **Write** test with expected structured output
4. **Create** TTP template to pass the test
5. **Add** edge cases (empty, single, many, error)

### Template Storage

```
src/drivers/<vendor>/templates/<command_name>.ttp
```

### Datacom: No JSON Output

The `| display json` modifier is NOT supported on Datacom DmOS. Even if future firmware adds it, JSON output for large datasets is unreliable (broken JSON with many records, as stated in requirements). Therefore, **TTP is the only reliable parsing strategy for Datacom**.

## Rationale

- TTP handles both Huawei and Datacom output formats
- TDD ensures templates are validated against real CLI output
- Fixture-based testing makes it easy to add new output variations
- Pydantic validation catches parsing errors early

## Alternatives Considered

1. **TextFSM only:** More complex templates, harder to maintain
2. **Regex only:** Extremely fragile, unmaintainable
3. **AI-based parsing (LLM):** Too slow and expensive for real-time automation
4. **YANG/NETCONF:** Not supported reliably by either vendor
5. **Datacom `| display json`:** Unreliable — JSON breaks with large outputs

## Consequences

- TTP templates must be created for every command/vendor combination
- ~50-100 TTP templates needed for full coverage (both vendors)
- TTP library dependency (well-maintained, MIT licensed)
- Test fixtures grow with the platform (disk space minimal concern)
- Parser development is the primary effort when adding new commands
