# personal-skills

Each skill lives in `skills/<name>/`. Keep its `SKILL.md`, optional
`agents/openai.yaml`, scripts and references together.

In the project's `flake.nix`, declare the skills repository as a source.

```nix
inputs.personal-skills = {
  url = "github:SpreadZhao/personal-skills";
  flake = false;
};
```

With `inputs` in scope, add links for the clients that use each skill.
This entry in `naw.lib.mkWorkspace` makes `computer-use` available to Codex.

```nix
links.".agents/skills/computer-use" = "${inputs.personal-skills}/skills/computer-use";
```

After publishing a change, run `nix flake update personal-skills` in the
consuming project and reload its development shell to refresh the links.
