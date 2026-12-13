---
name: spreadconfig-nix
description: Maintain spreadconfig's multi-host NixOS and Home Manager configuration. Use for application and host changes, flake updates, build failures, generation cleanup and the repository's Nix maintenance scripts.
---

# Spreadconfig Nix

## Select the checkout and host

Use the requested checkout or `SPREADCONFIG_REPO`. Otherwise find the
checkout containing `flake.nix` and `hosts/` from the working directory,
Git root or skill location. Run `git status --short` there and inspect
existing changes to files you need to edit. Keep unrelated edits and the
user's index intact.

Use the requested host, `SPREADCONFIG_HOST` or `hostname -s` and verify
`hosts/<host>/host.nix`. For work on another checkout or host, set both
`SPREADCONFIG_REPO` and `SPREADCONFIG_HOST` on maintenance commands to
override the installed context in `~/.config/spreadconfig/host.sh`.

**Never execute `switch`, including through wrapper defaults.** Give the
user any activation command to run manually. Use evaluation and builds
for validation. `nixos-rebuild test` changes the running system.

## Locate the change

Read `docs/application-layout.md` in the selected checkout for application
layout, host setup and validation. Use `docs/install.md` for installation
and generated hardware configuration.

- `lib/host-context.nix` constructs the `host` argument for both module systems from `hosts/<host>/host.nix`. Check GPU and CPU facts independently. A `null` capability is unknown. Put host policy in the profiles imported by the declaration.
- `modules/home/default.nix` imports top-level Nix files and direct child directories with `default.nix`. Choose one form per application. `modules/nixos/default.nix` imports top-level Nix files. Import host-specific modules explicitly from the host's configuration or Home Manager entry point.
- Prefer application and module options for launch flags, desktop entries and services. Check options against the locked inputs. For package changes, check supported `override` arguments before patching a derivation.
- With `home-manager.useGlobalPkgs = true`, set `nixpkgs.overlays` in a NixOS module. Home Manager shares that package set and rejects user-level overlays. Pass NixOS module arguments through `specialArgs` and Home Manager arguments through `home-manager.extraSpecialArgs`.
- Keep native files and scripts under the owning application. Use `repoLink`, `repoEntries` and `repoTree` from `lib/mutable-files.nix` for editable checkout links. Use `appSource` or `appEntries` for host overrides. Register script maps with `spreadconfig.scriptFiles` to preserve installed paths under `~/scripts`.
- Configure displays in `hosts/<host>/home/kanshi/files/config`. For dwl and slstatus, use the `spreadless` Home Manager options under `wayland.windowManager.dwl` and `programs.slstatus`.
- The workspace's `links` in `flake.nix` select the skill and instruction paths. Edit the skill in `personal-skills/skills/spreadconfig-nix/`. To use a published revision, run `nix flake update personal-skills` in spreadconfig and reload the development shell.

## Validate the working tree

Use a path flake to include untracked files without staging them. Run
`nixfmt` on changed Nix files and `git diff --check`. Set `host` to the
selected host before running these checks.

```sh
nix eval --raw --no-write-lock-file \
  "path:$PWD#nixosConfigurations.$host.config.home-manager.users.spreadzhao.home.activationPackage.drvPath"
nix eval --raw --no-write-lock-file \
  "path:$PWD#nixosConfigurations.$host.config.system.build.toplevel.drvPath"
```

Evaluate the affected output for each host that imports a changed module.
Check both outputs for host declarations or constructor changes. Build
affected asset trees, dwl or slstatus packages with `nix build --no-link`.
Inspect link destinations and executable modes. Check changed shell scripts
with their parser and ShellCheck.

For workspace changes, build the bundle with
`nix build --no-link --no-write-lock-file "path:$PWD#checks.x86_64-linux.workspace-skills"`.
Verify the installed links separately.

For a hash mismatch, identify the failing fetcher and the revision and
hash it expects. Check whether the repository or a locked input owns the
hash. Verify the source before changing a pin or hash. Keep input updates
scoped to the requested change.

## Maintenance commands

The installed scripts under `~/scripts/nix/` come from
`modules/home/nix-tools/scripts/nix/`. To locate one in a checkout, set
`SKILL_DIR` to the directory containing this file and run
`"$SKILL_DIR/scripts/resolve-nix-script" --repo "$PWD" --host "$host" sns_until`.
The resolver prints a path. Its flags apply only to the lookup.

- `sns` and `sns_until` default to `switch`. Pass `build` explicitly. The user can activate with `~/scripts/nix/sns_until switch`.
- `nix_update build` updates the lock file and builds. `nix_update` defaults to `boot`, which changes the next boot configuration. Use `boot` only when requested. Check `nix_update.exclude` and use `--non-core` or `--exclude` to limit updates. For one input, use `nix flake update <input>`.
- `nix_clean` takes no arguments. Run it only for an explicit cleanup request. It removes unselected generations, refreshes the boot menu and runs garbage collection.
