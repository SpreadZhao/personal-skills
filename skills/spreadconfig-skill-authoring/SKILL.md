---
name: spreadconfig-skill-authoring
description: Create or update skills in the spreadconfig catalog. Use when the user asks to author, register, expose, or select skills in personal-skills or skills/sources.nix, configure a workspace flake's skills, or maintain Home Manager global skill links.
---

# Spreadconfig Skill Authoring

Use this skill with `$skill-creator` for skill design and validation. This skill
covers the central catalog and project-local declarative selection.

## Source and Workspace

Locate the personal-skills content checkout and the consuming spreadconfig
checkout independently from the user's request or current Git context. Confirm
the content repository contains `skills/` and the consuming repository contains
`skills/sources.nix`. The installed skill may reside in the Nix store; its source
ancestry does not identify either writable checkout. Ask for missing locations.

- Edit personal content at `<personal-skills-repository>/skills/<skill-name>/`.
- Register sources in `<spreadconfig-repository>/skills/sources.nix`.
- Every catalog record uses a Nix path or derivation. Personal and upstream content
  are ordinary locked inputs; personal records use `personalSkillSource`.
- A workspace selects names through `spreadconfig.lib.mkWorkspace`, or declares
  its own catalog through the independent `agent-workspace.lib.mkWorkspace`.
- `extraSkills` automatically selects additional explicitly declared sources.
- `globalSkills` remains spreadconfig's Home Manager selection.

## Creating or Updating a Skill

1. Read the existing catalog and nearby skill structure. Choose a lowercase hyphenated name of at most 64 characters.
2. For a new skill, use the loaded `$skill-creator` initializer when available:

   ```bash
   CREATOR_DIR="<loaded skill-creator directory>"
   SKILLS_REPO="<personal-skills repository>"
   CONFIG_REPO="<spreadconfig repository>"
   python3 "$CREATOR_DIR/scripts/init_skill.py" <skill-name> --path "$SKILLS_REPO/skills"
   ```

3. Keep `SKILL.md` concise, preserve an existing skill's behavior unless requested otherwise, and add scripts or references only when needed. Keep `agents/openai.yaml` aligned with its name and trigger; the default prompt should mention `$<skill-name>`.
4. Register the skill in `skills/sources.nix`, following an adjacent catalog entry. Personal skills use `personalSkillSource "<skill-name>"`; upstream skills use an explicit flake input. Do not add checkout environment variables or `relativePath`. Include any new set in `skillSets`, whose entries form the catalog. `globalSkills` selects skills exposed at home level.
5. Select project skills in that workspace's flake, for example:

   ```nix
   outputs = { spreadconfig, ... }: spreadconfig.lib.mkWorkspace {
     systems = [ "x86_64-linux" ];
     skills = [ "my-skill" "spreadconfig-nix" ];
   };
   ```

   Workspace options include `catalog`, `skills`, `extraSkills`, `targets`, `mode`, `onConflict`, `cleanup`, `systems`, `packages`, `claude`, `instructions`, `manageInstructions`, `manageGitignore`, `workspaceRoot`, `autoActivate`, and `shellHook`. Consult agent-workspace for defaults and constraints.
6. When renaming or moving a skill, update the directory, frontmatter name, interface metadata, catalog source, and affected selectors together.

## Applying and Validating

- Content edits need an input update: run `nix flake update personal-skills` in spreadconfig, then update the consuming workspace's spreadconfig input where applicable. Personal and third-party sources follow the same process. A changed source conflicts with an existing old link; remove only the specific old entry before re-entering `nix develop`. Do not overwrite or remove user content without authorization.
- Workspace selections do not require a Home Manager or NixOS switch. Changes to `globalSkills` still require the user's Home Manager application step. Do not apply a system or global configuration unless the user requests it.
- Validate each changed skill with the loaded creator's `scripts/quick_validate.py`, and test any changed helper behavior with temporary fixtures.

   ```bash
   python3 "$CREATOR_DIR/scripts/quick_validate.py" "$SKILLS_REPO/skills/<skill-name>"
   nixfmt "$CONFIG_REPO/skills/sources.nix"
   git -C "$SKILLS_REPO" diff --check
   git -C "$CONFIG_REPO" diff --check
   ```

For work in progress, use a `path:` flake reference and `--no-write-lock-file`
when evaluating untracked files. Preserve the user's index; do not stage files
merely to make them visible to a Git-backed flake.
