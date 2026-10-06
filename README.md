# personal-skills

个人维护的 agent skills 内容仓库。每个技能位于 `skills/<名称>/`，
目录中的 SKILL.md、scripts、references、assets 与 agents 元数据一起发布。
本仓库不提供安装引擎或 flake outputs，使用方按普通 `flake = false` input 锁定。

```nix
inputs.personal-skills = {
  url = "github:SpreadZhao/personal-skills";
  flake = false;
};
# agent-workspace 的来源记录：
catalog.leetcode-coach = {
  source = inputs.personal-skills;
  subdir = "skills/leetcode-coach";
};
```

内容修改并提交推送后，在使用方运行
`nix flake update personal-skills`；经 spreadconfig 引用的下游 workspace
还需要更新自己的 spreadconfig input。
已有链接不会自动替换为新来源；移除需要更新的旧入口，再进入环境或应用本机配置。

新增或改名时同步目录、frontmatter name 和 agents/openai.yaml。
技能目录、技能管理器与消费仓库的选择分别维护；spreadconfig 的
skills/sources.nix 仍负责其 catalog、第三方来源加工及 globalSkills 选择。
`spreadconfig-nix` 的操作目标从明确 `--repo`、SPREADCONFIG_REPO 或当前 checkout 发现，
不从技能内容仓库推导配置仓库位置。
