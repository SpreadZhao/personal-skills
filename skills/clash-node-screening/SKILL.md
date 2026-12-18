---
name: clash-node-screening
description: Screen Clash or Mihomo proxy nodes with real Codex and Antigravity CLI (agy) messages. Use to find all working nodes, recheck a proxy group, or keep only nodes where both clients reply without errors or retries.
---

# Clash node screening

Pass a node only when both clients return the requested reply on the first attempt
through that node. A successful retry still disqualifies it. Latency checks and
HTTP probes cannot establish that either client can complete a conversation.

## Define the candidate set

1. Discover the running core, its controller, and the local profile sources.
   Resolve Clash profiles separately from CLI accounts. Use the requested
   accounts or the current login for each client. Clarify ambiguous scope when
   it would change which subscriptions or accounts receive tests.
2. For a full scan, enumerate every concrete proxy in the selected profiles,
   including provider nodes and nodes outside existing groups. To recheck or
   narrow a group, resolve its current members recursively.
   Exclude selectors, built-in actions such as DIRECT and REJECT, and cycles.
   Inspect inactive profiles without activating them.
3. Snapshot each candidate's profile, provider, name, and effective configuration.
   Test each distinct node once per profile. Equal display names can refer to
   different endpoints. Preserve source order and keep results per profile.
   Previous results, region labels, and latency rankings never determine eligibility.

## Run the probes

Use a private temporary directory and check the installed clients' help for
noninteractive output, account selection, and session isolation. Estimate the
number of real requests before a large scan. Start with low concurrency so the
test itself does not exhaust client quotas.

1. Pin each probe to the candidate. With Mihomo, run a separate core with its own
   data directory, loopback listeners, and no TUN or system proxy changes. Map
   each listener to one outbound with an `IN-PORT` rule and end with `MATCH,REJECT`.
   Preserve the node's required transport and upstream dependencies. Validate the
   temporary config with the installed core before starting it.
2. Set the proxy only for the child processes. Cover upper- and lowercase proxy
   variables and ensure bypass rules only exempt local services. Leave the
   desktop selector and existing connections alone. Use a fresh session and an
   empty working directory for each probe. Keep credentials out of command lines,
   reports, and shared logs.
3. Send one short message per client and required account. Generate a fresh random
   token for each message and ask for exactly that token with no tools or other
   text. Use the selected account's normal model. Set a finite deadline for each
   process and capture structured output, diagnostics, and exit status.

   Adapt these examples to the installed clients and account launchers.
   Set `$prompt` separately for each command.

   ```sh
   codex exec --ephemeral --json --sandbox read-only --skip-git-repo-check "$prompt"
   agy --print "$prompt" --output-format json --disable-slash-commands
   ```

4. Use the listener and test window to locate each client's model request in
   the core's connection or routing logs. Verify that both requests used the
   intended outbound. A metadata request alone cannot prove this.

## Decide each result

- **Pass** only if every required probe has a verified route, successful turn,
  clean exit, and exact final assistant reply after trimming outer whitespace.
  Compare the final response field only. A prompt echo or partial stream can
  contain the token even when the turn fails.
- **Fail** on any request or connection problem during a probe, including a
  timeout, disconnect, retry, fallback, access denial, rate limit, or wrong
  reply. Inspect intermediate client events, stderr, client logs, and core
  warnings even when the final reply matches. Ignore unrelated local startup
  messages.
- **Unverified** applies when a probe is incomplete, the route or retry history
  cannot be verified, or a shared problem such as an expired login or broken
  listener prevents testing. Pause affected probes to diagnose shared problems,
  including outages and account limits. Keep earlier failures on record and
  exclude unverified nodes from the passing set.

## Deliver the result

Report the candidate count, passing names, failures by cause, and unverified
nodes for each profile. State any coverage gaps. A screening request alone ends
with this report.

When the user asks to change a group, locate the rule, override, or script
that defines it in each requested profile. If coverage is incomplete, the
source changed during testing, or no nodes passed, report the condition and
leave the affected group intact unless the user specified how to handle it.

Save a temporary copy of the source before editing it. Include only nodes that
passed in that profile. Preserve group behavior, unrelated rules, and manual
selections that remain valid.

Validate the generated configuration and compare the exact group membership
before applying it. Reload only the active profile and read the group back from
the controller. Check inactive profiles by rendering their configurations.
Restore the previous configuration if applying or verifying the change fails.

On every exit, stop probe processes and the temporary core. Remove temporary
credentials, sessions, logs, and configuration files.
