---
name: create-vendor-driver
description: Create a new vendor driver for the Network Digital Twin Platform. Use when adding support for a new network vendor (e.g., Cisco, Juniper, Nokia), creating driver modules, or when the user mentions adding a new vendor.
---

# Create Vendor Driver

## Steps

1. Create directory structure:
   ```
   src/drivers/<vendor>/
   ├── __init__.py
   ├── driver.py          # <Vendor>Driver(BaseDriver)
   ├── commands.py         # VENDOR_COMMANDS map
   ├── parsers.py          # Parser dispatcher
   ├── capabilities.py     # VENDOR_CAPABILITIES dict
   ├── templates/           # TTP templates
   └── config_templates/    # Jinja2 config templates
   ```

2. Implement `driver.py` — extend `BaseDriver`:
   ```python
   from src.drivers.base.base_driver import BaseDriver

   class NewVendorDriver(BaseDriver):
       vendor = "newvendor"
       platform = "VendorOS"
       init_commands = ["terminal length 0"]  # Pager disable
       prompt_pattern = r"[\w\-]+[#>]\s*$"
       config_mode_command = "configure terminal"
       commit_command = None  # or "commit" if commit-based

       async def get_interfaces(self) -> list[Interface]:
           output = await self._execute("interfaces_brief")
           return self._parse("interfaces_brief", output)
   ```

3. Define `commands.py` — every CLI command the driver needs:
   ```python
   VENDOR_COMMANDS = {
       "interfaces_brief": "show interface brief",
       "interface_detail": "show interface {interface}",
       "ospf_neighbors":   "show ospf neighbor",
   }
   ```

4. Define `capabilities.py`:
   ```python
   VENDOR_CAPABILITIES = {
       "interfaces": True,
       "ospf": True,
       "bgp": True,
       "mpls": False,  # Not supported
   }
   ```

5. Register in `src/drivers/factory.py`:
   ```python
   DRIVER_REGISTRY["newvendor"] = NewVendorDriver
   ```

6. Create test fixtures in `tests/fixtures/<vendor>/`
7. Write TDD tests for all parsers
8. Create TTP templates to pass tests

## Reference
- See `docs/architecture/vendor-drivers.md` for full architecture
- See existing drivers in `src/drivers/huawei/` and `src/drivers/datacom/` as examples
