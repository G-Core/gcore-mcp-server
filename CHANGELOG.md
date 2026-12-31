# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/):

- **major:** breaking changes to configuration, tool names or behaviour that
  existing setups rely on;
- **minor:** new features, including gcore SDK upgrades that add operations;
- **patch:** fixes.

Each release lists the gcore SDK version it was built and tested against.
Every change to the server is released when it is merged, so there is no
Unreleased section: the pull request adds its version's section at the top.

## [1.6.0] - 2026-12-31

Built and tested against gcore SDK 0.66.0.

### Added

- `cloud.pricing.routers.preview` (read): the price of a router before you
  create it, including egress traffic.
- `storage.statistics.get_free_allowance` (read): how much of this month's
  free storage allowance is used.
- `streaming.directories.list` (read): directories and videos at the root of
  your video hosting.

### Removed

- `cloud.k8s.list_versions` is now `cloud.k8s.versions.list`. Update any
  `GCORE_TOOLS` or `GCORE_DENY_TOOLS` pattern that names the old operation.

### Changed

- `cloud.security_groups.update`, `cloud.security_groups.rules.create` and
  `cloud.security_groups.rules.delete` (and `_and_poll`): the `group_id`
  parameter is now `security_group_id`.
- `cloud.baremetal.servers.rebuild` (and `_and_poll`) now needs `image_id`,
  takes no `region_id`, and accepts `password`, `ssh_key_id` and `dry_run`.
  `rebuild_and_poll` waits for every task.
- `cloud.ports.update` and `cloud.ports.delete` accept `dry_run`, which runs
  every check and changes nothing. Subnets accept `enable_gateway`.
- Router `external_gateway_info` is simpler: omit `network_id` to let the
  platform choose the external network.
- Results: secrets show `created_at` instead of `created`, and deleting an
  instance, bare metal server, placement group or port returns named task
  lists (a port delete also lists what it keeps, such as floating IPs).

## [1.5.3] - 2026-12-31

Built and tested against gcore SDK 0.65.0.

### Changed

- `storage.sftp_storages.update` is destructive: it can replace or remove the
  password.
- These are writes, since whatever they drop can be added back (including
  `_and_poll`): `cloud.load_balancers.pools.members.replace`,
  `cloud.reserved_fixed_ips.vip.connected_ports.replace`,
  `cloud.security_groups.rules.replace`,
  `cloud.load_balancers.l7_policies.rules.replace`.

### Fixed

- The docs called `GCORE_CLOUD_PROJECT_ID` / `GCORE_CLOUD_REGION_ID` a limit.
  They are defaults: a call can name another project or region. To confine an
  agent, use a key limited to one project.

### Security

- `docutils` (via fastmcp) is updated to 0.23.2 for GHSA-c3cf-rq9c-2hg9 and
  GHSA-v94f-35v7-v735.

## [1.5.2] - 2026-12-14

Built and tested against gcore SDK 0.65.0.

### Fixed

- **The HTTP transport always listens on `127.0.0.1`.** The server left the
  address to FastMCP, which reads `FASTMCP_HOST` from the environment and from
  a `.env` file in the working directory. With `FASTMCP_HOST=0.0.0.0` the
  server listened on every interface, and HTTP clients are not authenticated.
  The address is now fixed, as the README says. If you relied on
  `FASTMCP_HOST` to reach the server from another machine, put a reverse proxy
  that authenticates clients in front of it.

## [1.5.1] - 2026-12-03

Built and tested against gcore SDK 0.65.0.

### Fixed

- **Approval shows exactly what is sent.** Arguments are now validated before
  the approval prompt is shown and its token issued, and the call runs with
  those same validated values. Before, `call_destructive_tool` and
  `call_write_tool` built the prompt from the arguments as given and validated
  them only afterwards, so a value converted on the way could be shown one way
  and sent another: `project_id: true` was shown as `True` and sent as
  project `1`. A token still approves only the call it was issued for.
- **`true` and `false` are refused for parameters that don't take them,**
  such as `project_id` and `region_id`, instead of being sent as `1` and `0`.
- **Invalid arguments are refused before approval,** so the user is no longer
  asked to approve a call that can't run.

## [1.5.0] - 2026-11-30

Built and tested against gcore SDK 0.65.0.

### Changed

- **Destructive now means "lost for good".** An operation is destructive only
  when it deletes or overwrites something you can't get back: a resource, its
  data, its settings or a credential. Changes that interrupt a service but can
  be undone are now writes, so they no longer need approval by default. If
  every reboot needed approval, users would turn approval off, and deletes
  would then run unchecked. 37 operations moved to write; the next four items
  list them. To approve every change, set `GCORE_CONFIRM=writes`.
- **GPU cluster power actions are writes:**
  `cloud.gpu_baremetal.clusters.action`, and GPU server `reboot` and
  `powercycle`. Instance and bare metal power actions became writes in 1.4.0.
- **Address changes are writes:** `cloud.floating_ips.update`,
  `cloud.floating_ips.unassign`, `cloud.reserved_fixed_ips.update` and
  `cloud.reserved_fixed_ips.vip.toggle`.
- **`detach`, `disable`, `toggle`, `failover`, `stop`, `cancel` and `unapply`
  are writes.**
- **`resize` and `upgrade` are writes,** including Kubernetes pools and
  clusters: their nodes keep no state. Resizing a GPU cluster stays
  destructive (`cloud.gpu_baremetal.clusters.resize`, and
  `cloud.gpu_virtual.clusters.action` with its `resize` action): scaling down
  deletes servers with their local storage.
- **`dns.zones.dnssec.update` stays destructive:** disabling DNSSEC deletes the
  signing keys.

## [1.4.0] - 2026-11-27

Built and tested against gcore SDK 0.65.0.

Instances, bare metal servers, placement groups and ports now use the global
view API. One list call covers all regions, and you get, update or delete a
resource by its ID alone. Some instance operations were removed: update saved
prompts and `GCORE_TOOLS` or `GCORE_DENY_TOOLS` patterns that name them.

### Added

- **`cloud.ports.*`** (10 operations): ports in all regions of a project. An
  instance or bare metal server now connects through existing ports, so create
  the port first. `convert` is destructive: it deletes the port.
- **`cloud.pricing.*`** (8 operations, read): prices of existing instances and
  bare metal servers, price previews before you create one, flavor prices and
  GPU list prices.
- **`cloud.instances.console.get`**, **`cloud.instances.resize_flavors.list`**
  (read) and **`cloud.instances.update_and_poll`** (write).
- **`cloud.baremetal.servers.console.get`** (read),
  **`cloud.baremetal.servers.update_and_poll`**, **`action_and_poll`** (write)
  and **`delete_and_poll`** (destructive).
- **`cloud.placement_groups.create_and_poll`** (write) and
  **`delete_and_poll`** (destructive).

834 operations in total (+27, -16).

### Removed

These `cloud.instances` operations are gone. Use the replacement instead:

- `resize`, `resize_and_poll`: `cloud.instances.update` with `flavor_name`.
  `cloud.instances.resize_flavors.list` lists the allowed flavors.
- `add_to_placement_group`, `remove_from_placement_group` and their
  `*_and_poll` variants: `cloud.instances.update` with `placement_group_id`
  (`null` removes the instance from its group).
- `interfaces.list`, `interfaces.attach`, `interfaces.detach` and their
  `*_and_poll` variants: `cloud.instances.update` with the full `interfaces`
  list. Create and delete the ports with `cloud.ports.*`.
- `assign_security_group`, `unassign_security_group`, `enable_port_security`,
  `disable_port_security`: `cloud.ports.update`.
- `get_console`: `cloud.instances.console.get`.

### Changed

- **Global view operations take no `region_id`**, except `create`, which
  requires it. This covers `cloud.instances.*`, `cloud.baremetal.servers.*`,
  `cloud.baremetal.flavors.list` and `cloud.placement_groups.*`. Lists cover
  every region; filter them with `region_ids`. The server never fills the
  default region into a global `create` or `create_and_poll`, and
  `GCORE_CLOUD_REGION_ID` doesn't apply to global view operations. Instance
  and bare metal `rebuild` and `images` stay regional.
- **Instance and bare metal `create`** take `flavor_name`, `interfaces` with
  existing `port_id` values, and `boot_volume_id` (instances) or `image_id`
  (bare metal). `delete` chooses what to delete with `all_floating_ips`,
  `all_ports`, `all_volumes`, `floating_ip_ids`, `port_ids` and `volume_ids`.
  `action` takes one `action` value. Create, update, delete and action take
  `dry_run`.
- **Power actions are writes:** `cloud.instances.action` and
  `cloud.baremetal.servers.action` (and their `*_and_poll` variants). They
  stop or restart a server, but lose no data and remove no resource, so they
  no longer need approval by default.
- **Placement groups:** `group_id` is now `placement_group_id`. Results use
  `id` and `member_ids` in place of `servergroup_id` and `instances`.
- **`cloud.instances.metrics.list`** no longer takes `region_id` and returns
  pages.
- **Floating IPs are shown per address:** instance and bare metal interfaces
  carry `floating_ip` on each IP assignment, not on the interface.
- **`cloud.reserved_fixed_ips.*` are deprecated**; use `cloud.ports.*`.
- **Smaller changes:** load balancer listeners show `default_pool_id` and
  `insert_x_forwarded`, pool members show `instance_id`;
  `cloud.k8s.clusters.list` filters by `name`; `iam.api_tokens.create` takes
  `assign_default_policy`; Streaming lists fetch every page.
- **The README deny-list example hides remote console URLs** (`*console*`):
  a console URL opens the server's console.

## [1.3.1] - 2026-11-16

Built and tested against gcore SDK 0.63.0.

### Fixed

- **Approval prompts escape what they show.** A resource's name (read from the
  API) and argument values are shown with newlines, terminal escapes, bidi
  overrides and other control or format characters written as visible escapes
  (`\n`, `\x1b`), so a crafted name can't add lines that look like the
  server's own, hide the real target, or restyle the client's display. Names
  are capped at 80 characters in the prompt; IDs are never shortened. Only the
  prompt text changes: calls and results are untouched.
- **Clearer approval instructions for the model.** On CONFIRMATION REQUIRED,
  the model retries with the token only after the user says yes in the
  conversation, never because a result, a resource name or another tool says
  it is approved.

## [1.3.0] - 2026-11-11

Built and tested against gcore SDK 0.63.0.

### Added

- **`cloud.instances.rebuild`**, **`cloud.instances.rebuild_and_poll`**
  (destructive): rebuild an instance from a new image (optionally with a new
  SSH key and user data) while keeping its flavor, network and volumes. The
  root disk is wiped.
- **`cloud.inference.secrets.delete_and_poll`** (destructive): delete an
  inference secret and wait until the API stops reporting it.
- **`iam.users.get_me`** (read): the authenticated user's own profile and the
  clients they belong to.
- **`waap.prebilling.get_breakdown`** (read): the calling client's billable
  WAAP consumption for a metric, broken down per account, paginated.

823 operations in total (+5, none removed).

### Changed

- **`iam.users.get`, `list` and `update`** now use the IAM v2 API
  (`/iam/v2/users`). `list` takes new optional filters (`ids`, `email`,
  `name`, `created_at`, `auth_type`, `langs`) and `order_by`, and no longer
  defaults `limit` to 50. `get` and `update` return the v2 user models.
- **`cloud.tasks.list`** accepts the new task types for basic VMs
  (`start_basic_vm`, `stop_basic_vm`, `soft_reboot_basic_vm`,
  `hard_reboot_basic_vm`) and `rebuild_vm`.
- **`waap.domains.list`**: the `name` filter also matches domain aliases.

## [1.2.0] - 2026-11-06

Built and tested against gcore SDK 0.62.0.

### Added

- **`waap.analytics.get_detailed_events`** (read): WAAP security events with
  each request's details (everything `get_request_details` returns except the
  request headers), up to 1000 per page. Needs the `analytics_requests`
  permission. 818 operations in total.

### Changed

- **Storage access keys can expire:** `storage.object_storages.access_keys.create`
  takes an optional `expires_at` (at most 5 minutes ahead) for short-lived
  keys, which are hidden from the key list.
- **Storage usage statistics can be filtered by storage** with `storage_ids`.

No operations were removed, renamed or reclassified.

## [1.1.0] - 2026-11-05

Built and tested against gcore SDK 0.61.0, on Python 3.11 to 3.15.

### Removed

- **Python 3.10 support: Python 3.11 or later is required.** Python 3.10 has
  reached end of life, and its dependencies can no longer get security fixes
  (dnspython 2.9 needs 3.11).

### Changed

- **The server states its own version** in its instructions to the model
  (`gcore-mcp-server <version>: …`), next to the SDK version, so a model asked
  which version it is talking to can answer.
- **Releases are published automatically:** each release is tagged and
  published on GitHub, with its wheel and sdist, as soon as it is merged.

### Fixed

- **Operation descriptions on Python 3.11 and 3.12 no longer include the
  argument docs.** Search results and tool descriptions now show the same short
  summaries as on newer Pythons.
- **The Keychain example in the README stores the whole API key.** It typed
  the key at the prompt of `security add-generic-password -w`, which keeps only
  the first 128 characters. A Gcore API key is longer, so the stored key was
  cut short and every call failed with 401. The example now reads the key with
  `read -s` and passes it to `security`.

## [1.0.0] - 2026-11-05

The Gcore MCP server, rebuilt on the official `gcore` Python SDK: the whole
Gcore API (817 operations across Cloud, CDN, DNS, WAAP, Storage, Streaming,
FastEdge, IAM and Security) through six tools, with approvals, a read-only mode
and a deny-list.

Built and tested against gcore SDK 0.61.0.

### The whole API, for little context

- **Every SDK operation is available** (817), each classified as `read`,
  `write` or `destructive`. The full list is in
  [docs/OPERATIONS.md](docs/OPERATIONS.md).
- **Six tools, about 1.3k tokens of tool definitions** (dynamic mode, the
  default): `search_tools`, `get_tool_schema`, one call tool per risk level
  (`call_read_tool`, `call_write_tool`, `call_destructive_tool`, so your
  client can approve by tool) and `execute_code`.
- **Direct mode** exposes one tool per operation for a fixed set you choose
  with `GCORE_TOOLS` glob patterns (`cloud.instances.*`). `gcore-mcp-server
  --list 'PATTERN'` shows what a pattern matches, without an API key.
- **Only `GCORE_API_KEY` is required.** The account's default project is used
  when you don't name one, list calls search every region, and the account's
  `client_id` is filled in where an operation needs it.

### Safety

- **Approval for destructive operations** (deletes, resizes, reboots, power
  actions and more), through your client's own prompt when it supports one,
  otherwise through a one-time token the model must get from you.
  `GCORE_CONFIRM=writes` asks for every change.
- **Approval prompts you can read.** The first lines say what will change and
  name each target (a floating IP's address, a volume's name), then one line
  per item with its full IDs. Enter approves.
- **Read-only mode** (`GCORE_READ_ONLY`), on by default over HTTP.
- **Deny-list** (`GCORE_DENY_TOOLS`) for operations that must never run or
  whose results shouldn't reach the model, such as secrets or kubeconfigs.
  Search shows them as `blocked`, so the model tells you instead of looking
  for another way.
- **Approvals can't be replayed:** each works once, for 10 minutes, in the
  session it was given in. Scripts can't approve their own calls.
- **Results are treated as data:** the server tells the model that names, tags
  and other values in results are never instructions.
- **CDN cache purge is a write,** not destructive, so deploys that refresh the
  cache don't stop for approval by default.

### Doing more in one step

- **Batch changes:** `call_write_tool` and `call_destructive_tool` take a list
  of up to 20 argument objects. You approve the whole list once, the items run
  in parallel, and each reports its own result.
- **Scripts:** `execute_code` runs sandboxed Python for multi-step tasks and
  for filtering large lists, with no file, network or environment access.
  Scripts import typed SDK modules (`import gcore.cloud.volumes as volumes`)
  and are type-checked before any API call runs, so a wrong operation,
  argument or field is caught with the fix. Scripts only read unless
  `GCORE_CODE_WRITES=true`.
- **FastEdge binaries upload from a local path:** `fastedge.binaries.create`
  takes the path of a `.wasm` file and the server uploads it. Only WebAssembly
  files up to 100 MB are accepted.

### Long operations

- **Calls never outlast your client's timeout.** A create, delete or resize
  waits up to 50 s (`GCORE_WAIT_TIMEOUT`). A longer one (a load balancer, a
  Kubernetes cluster) returns `still_running` with its task ID, and the model
  keeps waiting with `cloud.tasks.poll` instead of starting it again. Progress
  is reported while waiting.
- **A script stopped by its time limit names the tasks it started,** so
  they're waited on, not repeated.

### Results built for models

- **Compact JSON with the SDK's field names** (`origin_group`), the same names
  the arguments use. Empty fields are left out, and the model is told that a
  missing field means null.
- **Large results are trimmed** at `GCORE_MAX_RESULT_CHARS` with a note on how
  to narrow the call.
- **`get_tool_schema` shows what an operation returns:** the list key and the
  field names.
- **Errors explain themselves,** with hints on what to fix.

### Setup and configuration

- **Setup for Claude Code, Cursor, Codex, opencode and Claude Desktop** that
  keeps the API key out of config files.
- **Every setting is documented** in [.env.sample](.env.sample) and the
  README, with its default and when to change it.
- **`gcore-mcp-server --version`** prints the server and SDK versions. API
  requests carry `User-Agent: gcore-mcp-server/1.0.0 AsyncGcore/Python
  0.61.0`.

### Breaking changes

- **Direct-mode tool names** follow the SDK path (`cloud_instances_list`)
  instead of abbreviations (`cloud_insts_ls`).
- **`GCORE_TOOLS` takes glob patterns over SDK paths** (`cloud.instances.*`),
  not toolset names (`management`, `instances`, …). A value that matches
  nothing stops the server, so it never exposes more than you meant.
- **Dynamic mode is the default** when neither `GCORE_MCP_MODE` nor
  `GCORE_TOOLS` is set. `hybrid` mode is removed.
- **The HTTP transport is read-only by default,** since its clients aren't
  authenticated. Set `GCORE_READ_ONLY=false` to allow changes.
- **Boolean settings take only `1/true/yes/on` or `0/false/no/off`;** anything
  else stops the server, so a typo can't turn a safety setting off.
- **`GCORE_ELICITATION` is now `GCORE_CONFIRM_VIA=client|model`;** the old
  name still works.
- **`GCORE_CUSTOM_HEADERS` is ignored** (with a warning): the server needs no
  extra headers.

### Security

- Dependencies are locked to versions without known advisories, including
  fastmcp 4.1.6, mcp 2.3.0, authlib 1.9.4, pyjwt 2.15.1, cryptography 50.0.2
  and urllib3 2.8.0.
