---
name: create-config-template
description: Create Jinja2 configuration templates for network device configuration. Use when generating device configs, creating interface/VLAN/OSPF/BGP configuration templates, or automating configuration changes.
---

# Create Jinja2 Config Template

## Steps

1. **Create template file** — `src/drivers/<vendor>/config_templates/<resource>.j2`

2. **Use Jinja2 variables** for all configurable parameters.

3. **Use conditionals** for optional fields.

4. **Test rendering** with sample data.

## Huawei Config Template Example

File: `src/drivers/huawei/config_templates/interface.j2`
```jinja2
system-view
interface {{ interface }}
{% if description %}
 description {{ description }}
{% endif %}
{% if ip_address %}
 ip address {{ ip_address }} {{ subnet_mask }}
{% endif %}
{% if mtu %}
 mtu {{ mtu }}
{% endif %}
{% if shutdown %}
 shutdown
{% else %}
 undo shutdown
{% endif %}
return
```

## Datacom Config Template Example

File: `src/drivers/datacom/config_templates/interface.j2`
```jinja2
interface {{ interface_type }} {{ interface_id }}
{% if description %}
 description {{ description }}
{% endif %}
{% if mtu %}
 mtu {{ mtu }}
{% endif %}
{% if shutdown %}
 shutdown
{% else %}
 no shutdown
{% endif %}
```

## Key Differences
| Aspect | Huawei | Datacom |
|--------|--------|---------|
| Config entry | `system-view` | (already in config mode) |
| Shutdown undo | `undo shutdown` | `no shutdown` |
| After config | `return` + `save` | `commit` |

## Rules
- Never mix vendor syntax in one template
- All parameters must be variables (no hardcoded values)
- Template must be idempotent (safe to apply multiple times)
