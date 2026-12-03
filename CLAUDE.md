# CLAUDE.md

单页静态网站（`index.html`），部署在 GitHub Pages：https://universesboy.github.io/universal-nav-2027/ 。推到 main 约 1–2 分钟后生效，所以 main 上的每次提交都是上线。

## 提交前必跑

1. 用手机宽度（375px）打开 `index.html`，确认页面能加载、控制台没有报错，地图和等待时间能显示（ThemeParks.wiki 不通时应切到 Queue-Times.com 并显示 Powered by Queue-Times.com）。
2. 运行 `/code-review`。审查最多 3 轮（审查 → 修复 = 1 轮）；第 2 轮起只审新改动；3 轮后仍有 Important 没解决就停下，说明剩余问题交给 Colin 决定。

这个仓库没有 PR 模板和敏感路径门禁：改动都在一个页面里，没有登录、收费或数据库。需要开 PR 时，说明里写清「做了什么 / 测试 / 风险 / 回滚 / 审查：轮次=…；Important=…（已修 …）；Nit=…」。审查规则见 `REVIEW.md`。

## 合并后跟进（确认上线）

PR 合并不等于上线（经验库 EXP-0051）。你开的 PR 由你跟到上线：
1. 开 PR 后订阅它的动态；CI 失败、冲突自己修；带 needs-colin 的告诉 Colin 在等他做什么。
2. 合并后 30 分钟内确认上线：运行 `python ../experience-hub/tools/ship_watch.py --repo universal-nav-2027 --no-branches`（没有 `../experience-hub` 就先 clone），要看到一次成功的部署 run 包含合并提交。推到 main 后 GitHub Pages 自动发布（pages build and deployment），等它跑完。
3. 部署后打开 https://universesboy.github.io/universal-nav-2027/ 冒烟；能测的改动实际点一遍。
4. 在线程里回报一行：「已上线：部署 run 链接 + 提交短号」，或「未上线：卡在哪 + Colin 要做的一步（附链接）」。确认上线之前不说「完成」。

兜底：每天早上 experience-hub 的「上线状态看板」issue 汇总所有仓库的未合并、未上线、部署失败和定时任务失败，新问题会 @Colin（`tools/ship_watch.py`）。
