# AGENTS.md — Orbit 项目通用 AI Agent 工作规范

无论使用 Claude Code、Codex、Antigravity、Cursor 或其他 AI Agent 在 `E:\地信复习系统`（`bw448/Bw_Orbit`）开发，每次开始前请先遵守本文件。

## 1. 每次开工前必须先同步远端 `main`（多人协作防冲突）

本项目已开启多人协作与 `main` 分支保护，同学的 PR 可能随时已合并到远端 `main`。**开始改代码前必须先执行**：

```bash
git status
git checkout main
git pull origin main
git checkout -b feat/your-topic   # 或 fix/your-topic
```

- 如果当前有未提交的本地修改，先和用户确认去留（或 `git stash`）再切换/拉取，**不要直接丢弃用户本地改动**。
- 禁止直接 `git push origin main`；所有改动提交到功能分支并推送后，在 GitHub 通过 Pull Request 合并。

## 2. 项目文档入口

- 详细架构、课程数据源与待办：先读 `CLAUDE.md` 和 `README.md`
- 协作者流程、分工与版权边界：见 `CONTRIBUTING.md`

## 3. 核心红线（不可违反）

1. **只改源文件**：修改 `src/`、`assets/`、`tools/`，不要只手改根目录生成的 `.html`（已由 GitHub Actions 自动构建并加入 `.gitignore`）。
2. **保护固定题库**：不重排/删减 `src/python_questions.json`（599 题，只修明显 OCR/答案错误）；不改 `src/content.py` 原有七套遥感固定作业题库。
3. **安全与体积红线**：严禁提交任何 API Key / `SecretId` / `SecretKey` / `service_role` / 密码；`assets/cloudbase-config.js` 仅保留 `anon` publishable key；单 PR 禁止新增 >15 MB 大文件。
4. **视觉与移动端基线**：浅色 Apple 风、白底、系统字体、蓝色强调；移动端 390px 无横向溢出。

## 4. 提交前必跑校验

```bash
python build.py
python tools/check_site.py
node --check assets/<改过的>.js
```

PR 合并进 `main` 后，GitHub Actions（`Deploy Orbit to GitHub Pages`）会自动构建并部署到 `https://bw448.github.io/Bw_Orbit/`。
