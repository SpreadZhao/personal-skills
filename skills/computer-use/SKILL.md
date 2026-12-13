---
name: computer-use
description: Inspect or operate desktop windows on spread-dwl, including applications on hidden tags. Use for GUI interaction, window screenshots, and desktop state. Route web tasks to Playwright.
---

# Computer Use

## Choose the tool

Use Playwright for web pages, the shell for command-line work, tmux for its
sessions, Neovim RPC for editor operations, and the Android Waydroid Control
skill for Waydroid. Use the desktop workflow for tasks that need a Linux GUI.
If a required tool or protocol is missing, report it and stop that operation.

## Identify the window

- Run `wlr-randr --json` for outputs, positions, and scales.
- Run `lswt --json` for titles, app IDs, and identifiers. Use `lswt --watch`
  to follow changes.
- Match window IDs in `dwlctl state` to the identifiers in `lswt`. Each
  `window` line names the output and lists the tag mask, focus, XWayland
  status, and private seat status. Compare `tags` with `visible` on the
  corresponding `output` line. A shared bit means the window is on a visible
  tag. Tag 1 has mask 1 and tag 9 has mask 256.
- When the user says "this window", save the ID marked `focused=1` in `id`.
  Keep using that ID if the user changes focus or works in the same window.
  Resolve ambiguous targets before sending input.

Reuse an existing target in place. To open a new native Wayland instance,
run `id=$(dwlctl spawn PROGRAM ARGS...)` and check its exit status. Across
all outputs, `dwlctl` chooses a hidden tag with the fewest windows. It prints
the ID of the first window the application maps. Use the application's
independent-instance mode when needed. Single-instance launchers can forward
requests to an existing process and bypass placement. If a launch times out,
check the window list before continuing.

## Operate and verify

Capture just the target with `grim -T "$id" "$image"`. Use a temporary PNG
and delete it after inspection unless the user requested the image. For
an explicit display screenshot use `grim -o "$output" "$image"`.

```sh
dwlctl key "$id" -- 'Hello 世界'
dwlctl key "$id" -k Return
dwlctl key "$id" -M ctrl -k s -m ctrl
dwlctl pointer "$id" 120 80 click
dwlctl pointer "$id" 120 80 click right
dwlctl pointer "$id" 120 80 scroll 5
```

Pass `wtype` arguments to `dwlctl key`. For `dwlctl pointer`, give coordinates
in logical units relative to the target surface, followed by the `wlrctl pointer`
action. Check scaling and decorations before clicking. Run the input helpers
only through `dwlctl`. Do not switch tags, raise windows, or use the user's
clipboard to type.

Inspect the result after an action. A hidden window may redraw only after a
capture, so capture again if the frame looks stale. Check for a separate
dialog ID after a command opens a new window. If a target disappears or an
action has an uncertain outcome, recheck the state before continuing.
Leave the user's windows open.

## Input limits

XWayland windows (`x11=1`) can accept ordinary desktop input, but the shared
X keyboard and pointer do not guarantee isolation. Inspect them with
`lswt` and `grim`. Report that `dwlctl` cannot send isolated input to them.

Some running Wayland apps ignore newly advertised seats. If binding fails,
report the limitation. A fresh instance started with `dwlctl spawn` receives
its seat at startup. Do not restart the user's app or replay actions on the
foreground seat.
