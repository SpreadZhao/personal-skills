# personal-skills

个人维护的 agent skills 内容仓库。每个技能位于 `skills/<名称>/`，
目录中的 SKILL.md、scripts、references、assets 与 agents 元数据一起发布。
本仓库不提供安装引擎或 flake outputs，使用方按普通 `flake = false` input 锁定。

```nix
inputs.personal-skills = {
  url = "github:SpreadZhao/personal-skills";
  flake = false;
};

# spreadconfig 的 NAW 工作区在 flake.nix 中声明技能链接。
links.".agents/skills/spreadconfig-nix" = "${inputs.personal-skills}/skills/spreadconfig-nix";
```

推送内容后，在使用该技能的仓库中运行 `nix flake update personal-skills`，
然后重新加载开发环境。新增或改名时同步目录、frontmatter name 和 agents/openai.yaml。

`spreadconfig-nix` 通过 `--repo`、`SPREADCONFIG_REPO` 或当前工作目录定位
spreadconfig 仓库，从该仓库的 `scripts/nix/` 查找维护脚本。
