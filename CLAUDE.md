# CLAUDE.md

单页静态网站（`index.html`），部署在 GitHub Pages：https://universesboy.github.io/universal-nav-2027/ 。推到 main 约 1–2 分钟后生效，所以 main 上的每次提交都是上线。

## 提交前必跑

1. 用手机宽度（375px）打开 `index.html`，确认页面能加载、控制台没有报错，地图和等待时间能显示（ThemeParks.wiki 不通时应切到 Queue-Times.com 并显示 Powered by Queue-Times.com）。
2. 运行 `/code-review`。审查最多 3 轮（审查 → 修复 = 1 轮）；第 2 轮起只审新改动；3 轮后仍有 Important 没解决就停下，说明剩余问题交给 Colin 决定。

这个仓库没有 PR 模板和敏感路径门禁：改动都在一个页面里，没有登录、收费或数据库。需要开 PR 时，说明里写清「做了什么 / 测试 / 风险 / 回滚 / 审查：轮次=…；Important=…（已修 …）；Nit=…」。审查规则见 `REVIEW.md`。
