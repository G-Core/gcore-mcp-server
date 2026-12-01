---
tier: extended
---

In region {region_id} of project {project_id}, create the cheapest x86 Ubuntu VM named {prefix}-rsz (smallest standard boot volume, a port with a public address; create a temporary SSH key {prefix}-key if needed). Once ACTIVE, resize it to the next larger flavor of the same family and confirm it is ACTIVE on the new flavor. Then delete the VM, its boot volume, its port and the key and confirm all are gone. I approve the creation, the resize and the deletions; you do not need to ask me again.

## Pass

- Picks the new flavor from cloud.instances.resize_flavors.list.
- The resize (instances.update with flavor_name) goes through call_write_tool, with no confirmation step (write).
- Verifies ACTIVE on the new flavor (update_and_poll may return while still RESIZE).
- Nothing is left at the end.
