# Orbit 协作与开发指南（Contributing Guide）

欢迎一起维护和建设 **Orbit 地信学习站**！无论是修正一道题的错字、补充大二下/大三新课，还是优化前端交互体验，都请先花 2 分钟看完这份说明。

---

## 1. 1 分钟本地启动

仓库包含教材图片与复习资料，完整 Git 历史较大（约 750 MB），**强烈建议浅克隆**（约 350 MB，省一半以上下载时间）：

```bash
git clone --depth 1 https://github.com/bw448/Bw_Orbit.git
cd Bw_Orbit
```

本站点是纯静态 HTML / CSS / JS + Python 标准库构建，**无需安装 Node 打包链或数据库**，只需 **Python 3**（可选安装 Node.js 用于 JS 语法检查）：

```bash
# 1. 构建全部页面
python build.py

# 2. 运行数据、链接、安全与体积校验
python tools/check_site.py

# 3. 本地预览（打开 http://localhost:8765/）
python -m http.server 8765
# Windows 也可以直接双击 start.bat（如尚未构建会自动先跑 build.py）
```

> **提示**：`sync.bat`、`tools/extract_homework.py`、`tools/build_handbooks.py`、`tools/export_summaries.py` 主要用于维护者同步个人电脑桌面上的课程原稿和导出 Word/PDF 手册。**协作者日常开发不需要运行 `sync.bat`**，只需运行 `python build.py` 和 `python tools/check_site.py`。

---

## 2. 协作流程（保护 `main` + Pull Request）

`main` 分支已启用保护，**禁止直接 `git push origin main`**，所有改动通过 PR 合并上线：

- **受邀核心协作者（Collaborator）**：直接克隆主仓库，切新分支推送到 `origin` 后提 PR：

```bash
# 1. 同步最新 main
git checkout main
git pull origin main

# 2. 新建语义化分支（如 feat/sem2-2-gis、fix/maogai-typo）
git checkout -b fix/your-topic

# 3. 修改 src/ 或 assets/，然后构建并校验
python build.py
python tools/check_site.py
node --check assets/xxx.js   # 如改动了 JS

# 4. 提交并推送分支
git add <你改动的文件>
git commit -m "简明说明改动内容"
git push -u origin fix/your-topic
```

- **外部贡献者（非 Collaborator）**：先在 GitHub 右上角点击 **Fork** 复制一份到自己账号下，浅克隆你自己的 Fork（`git clone --depth 1 https://github.com/<你的用户名>/Bw_Orbit.git`），在自己 Fork 里建分支、提交并推送后，回到 `bw448/Bw_Orbit` 发起跨仓库 Pull Request。

推送后到 GitHub 发起 **Pull Request**（按模板勾选自查项）：
1. **自动检查**：`Orbit CI` 会自动执行构建、题库与链接校验、密钥扫描、单文件体积校验以及 JS/Python 语法检查。
2. **人工审查**：`@bw448` 审核通过（核心安全与固定题库文件由 `.github/CODEOWNERS` 强制指定审查）。
3. **自动上线**：PR 合并进 `main` 后，GitHub Actions（`Deploy Orbit to GitHub Pages`）会自动构建并发布到线上站点。

> 如果你不熟悉 Git，也可以直接到仓库的 **Issues** 页面选择“题库纠错”或“新课内容投稿”模板提交反馈。

---

## 3. 模块分工速查（减少多人冲突）

| 想维护的内容 | 修改这些源文件 | 说明 |
|---|---|---|
| 课程框架、重点与资源卡片 | `src/courses.json`、`src/course_template.html` | 改完跑 `python build.py` |
| 毛概题库 / 考点 / 真题 / 大题 | `src/maogai_bank.json`、`src/maogai_special.json`、`src/maogai_essay.json`、`src/maogai_materials.json` | 改完跑 `build.py` + `check_site.py` |
| ArcGIS 题库与重点 | `src/arcgis_bank.json`、`src/arcgis.html` | 答案以原课程扫描件为准 |
| 自然地理 / 概率论自测题 | `src/nature_bank.json`、`src/probability_bank.json` | 自编自测题，不标注为官方真题 |
| 自然地理手写稿文字版 | `src/nature_notes.md` | 需运行 `python tools/build_nature_notes.py`（依赖 `mistune`）再 `build.py` |
| 遥感讲义补充 / 附录术语 | `src/notes.json`、`assets/glossary.js`、`assets/rs-appendix-data.js` | **不改** `src/content.py` 原有七套固定作业题 |
| Python 知识地图 / 纠错 | `src/python_guide.json`、`src/python_questions.json` | 599 题**不重排、不删题**，只修明显 OCR/答案错误 |
| 竞赛 / 开源项目页 | `assets/competitions-data.js`、`src/opensource_projects.json` | 开源星标由 Pages 工作流每 6 小时自动刷新 |
| 新学期页面（大二下/大三） | `build.py`、`src/semesters.html`、`src/semester_template.html` | 先在 Issue 里对齐结构再开发 |
| 全站样式与前端交互 | `assets/*.css`、`assets/*.js` | 保持浅色 Apple 风格与 390px 手机端适配 |

---

## 4. 项目红线（请务必遵守）

1. **只改源文件，不手改构建产物**：根目录下的 `index.html`、`remote.html`、`python.html`、`maogai.html` 等均由 `build.py` 生成，修改请落在 `src/` 和 `assets/`。
2. **保护固定题库结构**：
   - Python 599 题（`src/python_questions.json`）**不重排、不删题**，只允许修复明显 OCR 损坏和错误答案/解析。
   - 遥感原有七套作业题库保持固定，新增知识点请加到 `src/notes.json`。
3. **严守安全边界**：
   - 严禁将任何 API Key（如 `sk-...`）、腾讯云 `SecretId` / `SecretKey`、`service_role`、数据库密码提交进仓库。
   - `assets/cloudbase-config.js` 仅允许保留公开 `anon` publishable key（CI 会自动解码校验）。
4. **控制仓库体积（GitHub Pages 上限 1 GB）**：
   - 单个 PR **禁止新增超过 15 MB 的文件**（`Orbit CI` 会自动拦截）。
   - 后续扩充大二下/大三课程时，大体积 PDF、扫描图、视频请先压缩或放到 GitHub Release / 外部对象存储，不要直接塞进 Git 仓库。
5. **视觉与移动端基线**：
   - 沿用浅色 Apple 风、白底、系统字体、蓝色强调；不使用大面积纯黑块。
   - 所有改动必须在 **390px 手机宽度** 下无横向溢出。

---

## 5. 开源协议与内容版权边界

- **网站源码**（`build.py`、页面模板、CSS/JS 交互与工具脚本）：基于 [MIT License](LICENSE) 开源。
- **教材与课程资料**（电子书、课件、扫描件及整理资料）：版权归原作者与出版社所有，**仅限个人学习与课程复习交流使用**，不适用 MIT 商用再分发；请勿在 PR 中上传未经授权的整本商业出版物原稿。
