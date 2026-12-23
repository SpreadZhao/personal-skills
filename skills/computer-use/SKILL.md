---
name: computer-use
description: Inspect or operate desktop windows on spread-dwl, using dwlctl on an independent seat for native Wayland apps and foreground xdotool + grim for X11/XWayland apps. Use for desktop interaction, screenshots, and desktop state. Route web tasks to Playwright.
---

# Computer Use

## Choose the tool

Use Playwright for web pages, the shell for command-line work, tmux for its
sessions, Neovim RPC for editor operations, and the Android Waydroid Control
skill for Waydroid. When the user requests a desktop client, stay in that
client even if it embeds web content.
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
- With `xwayland-satellite`, desktop X11 windows on `:0` appear as
  `x11=0 private=0` in `dwlctl state`. If a window may be X11, confirm with
  `xdotool search --name "$title"` on `DISPLAY=:0` (see
  [X11 and XWayland](#x11-and-xwayland)).
- When the user says "this window", save the ID marked `focused=1` in `id`.
  Keep using that ID if the user changes focus or works in the same window.
  Resolve ambiguous targets before sending input.

For X11/XWayland apps, follow [X11 and XWayland](#x11-and-xwayland). For native
Wayland, reuse an existing target in place. To open a new native Wayland
instance on a hidden tag, run `id=$(dwlctl spawn PROGRAM ARGS...)` and check
its exit status. Across all outputs, `dwlctl` chooses a hidden tag with the
fewest windows and prints the ID of the first mapped window. Use the
application's independent-instance mode when needed; single-instance launchers
can forward requests to an existing process and bypass placement. If a launch
times out, check the window list before continuing.

## Native Wayland

Capture just the target with `grim -T "$id" "$image"`. Use a temporary PNG
and delete it after inspection unless the user requested the image. For an
explicit display screenshot use `grim -o "$output" "$image"`.

Send native Wayland input through `dwlctl` with the target window ID:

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
action. Run both helpers only through `dwlctl`. Check scaling and decorations
before clicking. Do not switch tags, raise desktop windows, or use the user's
clipboard to type.

Inspect the result after an action. A hidden window may redraw only after a
capture, so capture again if the frame looks stale. Check for a separate
dialog ID after a command opens a new window. If a target disappears or an
action has an uncertain outcome, recheck the state before continuing.
Leave the user's windows open.

Some running Wayland apps ignore newly advertised seats. If binding fails,
report the limitation. A fresh instance started with `dwlctl spawn` receives
its seat at startup. Do not restart the user's app or replay actions on the
foreground seat.

## X11 and XWayland

Operate X11 windows directly in the foreground on the desktop X display
(`DISPLAY=:0`) with `grim` and `xdotool`. Do not start private X servers.

Foreground X11 input uses the shared desktop pointer, focus, and (when pasting)
clipboard. Make sure the target window is visible on the active tag, and inform
the user before taking over foreground input if they may be typing.

Capture the target window with `grim -T "$id" "$image"` (or the visible output
with `grim -o "$output" "$image"`), then locate the X11 window ID and geometry
on `:0`:

```bash
xdo() {
    if command -v xdotool >/dev/null; then
        DISPLAY=:0 xdotool "$@"
    else
        DISPLAY=:0 nix shell nixpkgs#xdotool -c xdotool "$@"
    fi
}
xwin=$(xdo search --onlyvisible --name "$title" | tail -n1)
eval "$(xdo getwindowgeometry --shell "$xwin")"
```

Account for output scaling when translating screenshot pixel coordinates to
logical X11 coordinates `(rx, ry)` relative to the window, then convert to root
coordinates `(X + rx, Y + ry)`:

```bash
xdo windowactivate --sync "$xwin"
xdo mousemove --sync $((X + rx)) $((Y + ry)) click 1
xdo type --clearmodifiers -- 'Hello'
xdo key Return
xdo key ctrl+s
```

For text that `xdotool type` does not input reliably (such as CJK), load the
clipboard on `:0` with `xclip` and paste with `ctrl+v`:

```bash
printf '%s' 'Hello 世界' | DISPLAY=:0 nix shell nixpkgs#xclip -c xclip -selection clipboard -in >/dev/null 2>&1
xdo key ctrl+v
```

Inspect a fresh `grim` screenshot after each action, and check for new dialog
windows after opening menus or prompts. Leave user-launched windows open when
finished.
