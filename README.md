<p align="center">
  <img src="assets/hero-workbench.jpg" alt="Tree-popup-card 3D Pop-Up Greeting Card Workbench" width="100%" />
</p>

<h1 align="center">Tree · 3D Pop-Up Greeting Card Skill (<code>Tree-popup-card</code>)</h1>

<p align="center">
  <strong>把 1–3 张日常照片与祝福语，一键折成「线上可 360° 拖拽开合、线下可 300DPI 打印折成实体」的复古十字绣 3D 立体贺卡。</strong><br />
  Turn 1–3 photos and custom greetings into interactive offline 3D pop-up e-cards (HTML), high-res 3D snapshots (PNG), and 300DPI printable foldable kirigami craft sheets (A4/A3 PDF).
</p>

<p align="center">
  <a href="https://popup-card-studio.tree-labs.workers.dev"><strong>🌐 在线直接体验工作台 / Live Online Workbench</strong></a>
  &nbsp;·&nbsp;
  <a href="skills/Tree-popup-card/SKILL.md"><strong>📖 Skill 完整指令</strong></a>
  &nbsp;·&nbsp;
  <a href="#one-command-install"><strong>⚡ 一键安装 Skill</strong></a>
</p>

---

## 效果预览 / Showcase

### 离线单文件 3D 互动电子贺卡（发给朋友双击即开，支持 360° 拖拽旋转 + 开合纸张音效）

| 正面立体展开 · 青花飞燕 | 拖拽侧视 · 6 层纸雕景深 |
| :---: | :---: |
| <img src="assets/ecard-open.jpg" alt="3D E-Card Open Front" width="100%" /> | <img src="assets/ecard-angled.jpg" alt="3D E-Card Angled Depth" width="100%" /> |

| 合上复古绣谱椭圆封面 | 莓果玫瑰 · 新年主题 |
| :---: | :---: |
| <img src="assets/ecard-closed.jpg" alt="3D E-Card Closed Cover" width="100%" /> | <img src="assets/ecard-mulberry-rose.jpg" alt="Mulberry Rose New Year Theme" width="100%" /> |

### 手机端竖屏自适应体验（电脑 / 手机浏览器直接可用）

<p align="center">
  <img src="assets/mobile-preview.jpg" alt="Mobile Responsive Workbench" width="320" />
</p>

---

## 核心特性 / Features

- **本地 AI 智能抠图（隐私零上传）**：全部 MediaPipe 抠图模型与 WebAssembly 运行在用户浏览器本地，支持自动人像分割、纯底泛洪、圆形徽章、手动画笔修边，以及撕纸白边 / 平滑边 / 拍立得 / 趣味头饰。
- **4 套复古十字绣色系 × 4 套布景氛围**：
  - `cobalt-embroidery`（青花飞燕）· `mulberry-rose`（莓果玫瑰）· `moss-handpoke`（苔绿飞鸟）· `lotus-pastel`（粉莲点绣）
  - `linen-sunlight`（亚麻绣布晨光）· `pattern-sheet`（复古绣谱画报）· `nocturne`（午夜丝绒剧场）· `tabletop`（手作木桌暖灯）
- **一稿多出 · 线上线下全闭环**：
  1. **零依赖离线 3D HTML 电子贺卡**：所有图片内嵌 Data URL，不依赖任何外部服务器或 CDN，发给异地朋友手机/电脑双击就能拆卡、拖拽 3D 视角并听到柔和的纸张折合声；
  2. **高清 3D PNG 封面图**：支持 `3:4`、`1:1`、`9:16`、`16:9` 四种社媒画幅；
  3. **300DPI 实体折纸图纸 PDF（A4 / A3）**：包含底卡折痕线、人像白边裁片、中心绣谱立体插片、波浪挡板与立体字块，去打印店选「250g 哑光卡纸、100% 实际大小」彩打即可手工折成实体贺卡。
- **内置一键出卡 CLI 脚本**：AI Agent 读取 `Tree-popup-card` 技能后，只需一句自然语言（附照片与祝福语），即可自动调用 `scripts/generate_popup_card.py` 在约 20 秒内产出全套成品。

---

<a id="one-command-install"></a>

## 一键安装 Skill / One-Command Install

本仓库遵循标准 `skills/<skill-name>/SKILL.md` 目录结构，兼容 **Antigravity / Codex / Claude Code / Cursor** 等主流 Agent 客户端。

### 1. 使用 `npx skills`（支持 Antigravity / Claude Code / Codex / Cursor）

```bash
npx skills add Tree-oil/Tree-Popup-Card-Skill
```

### 2. 使用 GitHub CLI（`gh skill install`）

```bash
# 全局安装
gh skill install Tree-oil/Tree-Popup-Card-Skill Tree-popup-card --agent codex --scope user

# 仅安装到当前项目
gh skill install Tree-oil/Tree-Popup-Card-Skill Tree-popup-card --agent codex --scope project
```

### 3. 手动安装（通用任意 Agent）

```bash
git clone https://github.com/Tree-oil/Tree-Popup-Card-Skill.git
# 复制 skills/Tree-popup-card 到你的 Agent skills 目录（例如 ~/.gemini/config/skills/ 或 ~/.claude/skills/）
cp -R Tree-Popup-Card-Skill/skills/Tree-popup-card ~/.gemini/config/skills/
```

---

## 对话触发示例 / Usage Prompts

安装完成后，直接在对话框里发照片和一句话即可触发：

- *“用 `Tree-popup-card` 帮我拿这两张照片做一张「莓果玫瑰」配色的 3D 立体贺卡，文字写 `新年 / 万事胜意`，署名 `岁岁常相伴`，输出互动 HTML 和 A4 折纸图纸 PDF。”*
- *“用 `Tree-popup-card` 做一张单人「青花飞燕」圣诞立体电子贺卡，戴上画家贝雷帽，导出 3:4 封面图和可发给朋友的 HTML。”*

### 也可以直接命令行调用一键出卡脚本

前置依赖（首次运行一次即可）：

```bash
pip install playwright
playwright install chromium
```

一键生成全套 3D 立体贺卡成品：

```bash
python3 skills/Tree-popup-card/scripts/generate_popup_card.py \
  --theme mulberry-rose \
  --scene linen-sunlight \
  --count 3 \
  --left-photo /path/to/photo1.jpg \
  --right-photo /path/to/photo2.jpg \
  --line1 "新年" \
  --line2 "万事胜意" \
  --signature "岁岁常相伴" \
  --date "2027.01" \
  --border torn \
  --hat none \
  --aspect 3:4 \
  --paper-size A4 \
  --formats html,png,pdf \
  --out-dir ./my-popup-card
```

> 默认自动连接线上托管引擎 `https://popup-card-studio.tree-labs.workers.dev/`（无需本地装 Node.js / Vite）；如果你有本地编译好的 `dist/`，也可通过环境变量 `TREE_POPUP_CARD_DIST=/path/to/dist` 或 `--app-url` 全离线运行。

---

## 目录结构 / Repository Layout

```text
Tree-Popup-Card-Skill/
├── README.md
├── LICENSE
├── assets/                                   # README 实机预览图
└── skills/
    └── Tree-popup-card/
        ├── SKILL.md                          # Agent 技能主规范与工作流路由
        ├── references/
        │   ├── aesthetic-and-motion-spec.md  # 7 条极简视觉铁律、3D 折纸运动学与离线 HTML 坐标规范
        │   └── customize-and-deploy.md       # 主题扩展、16:9 B-Roll 录屏与 Cloudflare 上线指南
        └── scripts/
            └── generate_popup_card.py        # 跨平台一键出卡 CLI（HTML + PNG + 300DPI PDF）
```

---

## License

[MIT](./LICENSE) © 2026 [Tree](https://github.com/Tree-oil)
