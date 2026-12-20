---
name: personal-packages
description: Update, repackage, or add personal packages maintained in SpreadZhao/nix-packages (the personal-packages flake input), then commit, push, and update the consuming repository's flake lock.
---

# Personal Packages

Edit packaging directly in `github:SpreadZhao/nix-packages` (`inputs.personal-packages`) when updating a package, changing how it is built or wrapped, or adding a new personal package. Do not layer local overrides, patches, or workarounds in the consuming repository.

## 1. Locate the `nix-packages` checkout

Checkout paths vary across hosts, so do not hardcode a directory path. Search the parent directory of the current repository and `$HOME` for a Git checkout whose remote points to `SpreadZhao/nix-packages`:

```sh
find "$(dirname "$PWD")" "$HOME" -maxdepth 4 \
  \( -name .cache -o -name .local -o -name .direnv -o -name .naw -o -name node_modules \) -prune \
  -o -name .git -prune -print 2>/dev/null | while IFS= read -r gitpath; do
    repo=${gitpath%/.git}
    if git -C "$repo" remote -v 2>/dev/null | grep -qiE 'github\.com[:/]SpreadZhao/nix-packages(\.git)?([[:space:]]|$)'; then
      printf '%s\n' "$repo"
    fi
  done | awk '!seen[$0]++'
```

Confirm that the checkout contains `flake.nix` and `packages/default.nix`. If multiple checkouts match, use a clean checkout on the default branch or ask the user which one to use. If no local checkout exists, report that and ask where to clone `github:SpreadZhao/nix-packages`.

## 2. Check repository state

In the located checkout (`pkg_repo`), read `$pkg_repo/AGENTS.md` and `$pkg_repo/README.md` for packaging conventions and package-specific notes. Check `git -C "$pkg_repo" status --short` and fetch `origin` (`git -C "$pkg_repo" fetch --quiet`) to verify branch sync.

Preserve unrelated changes. Stop and ask the user before editing if conflicting local changes, a detached `HEAD`, or a diverged branch would block a clean commit and push.

## 3. Update or add the package in `nix-packages`

To update or repackage an existing package, edit `packages/<name>/default.nix` and `packages/<name>/source.json` when present. Replace the packaging approach directly when upstream changes its release format, runtime dependencies, desktop files, or wrapping needs, and update any paired module under `modules/` if shipped paths or service details change.

To add a new package, create `packages/<name>/default.nix` (plus `source.json` when appropriate) matching the existing layout and `meta` conventions, and register it in `packages/default.nix` with `pkgs.callPackage ./<name> { }`. Add a module under `modules/` and export it from `flake.nix` only when NixOS-level integration is needed.

Update the package table and any package-specific notes in `$pkg_repo/README.md` whenever you add, update, or remove a package.

## 4. Validate in `nix-packages`

Format changed Nix files with `nixfmt`, run `git -C "$pkg_repo" diff --check`, and build each changed or added package without leaving `result*` symlinks:

```sh
nix build --no-link --no-write-lock-file "path:$pkg_repo#<package>"
```

Keep any extra runtime or smoke tests outside `$pkg_repo`, and remove temporary files and processes afterward.

## 5. Commit and push `nix-packages`

Because consuming repositories track `github:SpreadZhao/nix-packages`, publish the verified change in `nix-packages` before refreshing the lock file unless the user explicitly asks to keep it local. Review `git -C "$pkg_repo" status --short` and `git -C "$pkg_repo" diff`, stage only the files for this change, commit with a concise message matching the repository's history, and push (`git -C "$pkg_repo" push`). Never force-push or commit unrelated changes.

## 6. Update the lock file and consumer config

Back in the consuming repository, update only the flake input tracking `SpreadZhao/nix-packages` (normally `personal-packages`):

```sh
nix flake update --flake "path:$PWD" personal-packages
```

When adding a package or changing outputs, update the consuming configuration or modules (for example, `inputs.personal-packages.packages.${pkgs.stdenv.hostPlatform.system}.<package>` or `inputs.personal-packages.nixosModules.<module>`), and remove any superseded local overrides or workarounds.

Follow the consuming repository's instructions and validation checks, including `nixfmt`, `git diff --check`, and non-activating builds (`--no-link --no-write-lock-file`). Only run `switch` if the user explicitly requests it and the consuming repository permits it; otherwise give the user the manual activation command.
