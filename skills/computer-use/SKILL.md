---
name: computer-use
description: Inspect or operate windows on spread-dwl, including native Wayland apps and isolated X11 instances. Use for desktop interaction, screenshots, and desktop state. Route web tasks to Playwright.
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
  tag. Tag 1 has mask 1 and tag 9 has mask 256. With `xwayland-satellite`,
  shared desktop X11 windows on `:0` also appear as `x11=0 private=0`.
- When the user says "this window", save the ID marked `focused=1` in `id`.
  Keep using that ID if the user changes focus or works in the same window.
  Resolve ambiguous targets before sending input.

For X11 apps, follow [XWayland](#xwayland). For native Wayland, reuse
an existing target in place. To open a new native Wayland instance,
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

For native Wayland input, use `dwlctl` with the target window ID.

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

## XWayland

Check `dwlctl state` first. X11 windows already running in a private
`xwayland-satellite` session appear as `x11=0 private=1`, including visible
windows launched with `dwl-x11 spawn --visible`. Reuse them in place with
`dwlctl pointer`, `dwlctl xkey`, `grim -T`, and `x11 clip`.

Shared X11 windows use one X server (built-in XWayland with `x11=1`, or the
desktop `xwayland-satellite` on `:0` with `x11=0 private=0`). Inspect them with
`lswt` and `grim`. `dwlctl` cannot isolate input to them. If the task needs
that exact window, report the limitation and leave running instances alone.

For a new X11 instance, use `dwl-x11` if installed, or
[scripts/xwayland](scripts/xwayland). By default `spawn` starts a private
rootless `xwayland-satellite` on a hidden tag with a private seat through
`dwlctl spawn`. Add `--visible` for normal desktop placement with the same
private seat, so the user can interact with the app before handing it off. The
`xwayland-satellite` binary on `PATH` must be patched to clear `WAYLAND_SOCKET`
before starting `Xwayland` and keep Wayland clipboard sync bound to the primary
seat. Check for single-instance processes first, including clients running in
the tray. They can forward a launch to the user's desktop. Use a foreground
command that stays alive for the whole session. Skip the Steam launch below if
`pgrep -x steam` finds a running client. Set `skill` to the directory containing
this SKILL.md.

```bash
x11() {
    if command -v dwl-x11 >/dev/null; then
        dwl-x11 "$@"
    else
        nix shell nixpkgs#xauth nixpkgs#xclip -c "$skill/scripts/xwayland" "$@"
    fi
}
id=$(x11 spawn steam -cef-disable-gpu)
```

Because `xwayland-satellite` runs rootless, each X11 window and dialog gets
its own native Wayland window ID (`x11=0 private=1`).
Capture each window individually with `grim -T "$id"` and confirm the app has
loaded. Check `lswt` and `dwlctl state` for separate dialog IDs. Input
isolation does not separate the application's profile or account.

Use `dwlctl pointer` for mouse input. Move before clicking to let menus
respond to hover. Use `dwlctl xkey` for keys, shortcuts, and text in the
default XKB/evdev keymap. It sends non-synthetic key events over the private
seat; `dwlctl key` uses `wtype`'s custom keymap and produces wrong characters
in XWayland. For text outside the default keymap (such as CJK), load the
session's isolated clipboard with `x11 clip` and paste into the target window.
Never run X11 tools against the desktop display (`:0`).

```bash
dwlctl pointer "$id" "$x" "$y" move 1 1
dwlctl pointer "$id" "$x" "$y" click
dwlctl xkey "$id" -- 'Hello'
dwlctl xkey "$id" -k Return
dwlctl xkey "$id" -M ctrl -k s -m ctrl
x11 clip "$id" 'Hello 世界'
dwlctl xkey "$id" -M ctrl -k v -m ctrl
```

Pass any window or dialog ID from that isolated session to `x11 clip`. While
the user's primary seat is focused elsewhere, the private `xwayland-satellite`
clipboard stays isolated from the desktop clipboard.

When finished, quit temporary apps that you launched through their UI, and leave
user-launched windows open. In Steam, choose **Exit** from the Steam menu. The
helper stops `xwayland-satellite` and removes the session files. If the
connection closes during exit, check `dwlctl state` to confirm the window ID has
disappeared.
