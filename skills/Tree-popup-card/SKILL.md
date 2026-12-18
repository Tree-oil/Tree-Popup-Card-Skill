---
name: Tree-popup-card
description: >-
  Tree 个人 IP 出品的「一键生成 3D 立体贺卡（绣谱工坊）」工作流技能。
  支持用 1–3 张真人/萌宠照片、复古十字绣色系、立体摆件与自定义中英文祝福语，一键生成可离线打开交互的 3D HTML 电子贺卡、高清 3D PNG 卡片图、300DPI A4/A3 可打印实体折纸图纸 PDF，或定制新主题、录制产品演示 B-Roll 及部署到 Cloudflare Workers 线上分享。
  当用户提到“做 3D 立体贺卡”“一键生成电子贺卡”“把照片做成立体卡片”“做圣诞/新年/生日/情侣立体贺卡”“生成折纸贺卡图纸”或需要定制/复刻 Tree 风格立体贺卡工作台时触发。
---

# Tree-popup-card：一键生成 3D 立体贺卡工作流技能（v1.0 · 绣谱工坊）

> **个人 IP 核心标识（Tree 原创极客手作美学）**：把日常照片与祝福语，瞬间折成一张**线上可 360° 拖拽开合、线下可 300DPI 打印折成实体**的复古十字绣 3D 立体贺卡。
> 兼具「浏览器端本地 AI 抠图（隐私零上传）」+「60–120fps 平行四边形折纸物理开合」+「7 条极简克制审美铁律」+「零依赖离线单文件 HTML 礼物卡」。

---

## 三种执行模式（按用户意图自动路由）

| 模式 | 适用场景 | 核心交付物 | 推荐入口 |
| :--- | :--- | :--- | :--- |
| **Mode A · 一键出卡（默认推荐）** | 用户给出照片（或用自带样例）+ 主题 + 祝福语，希望直接拿到成品立体贺卡 | ① 离线互动 3D `.html` 电子贺卡 ② 高清 3D `.png` 封面图 ③ 300DPI 双页折纸 `.pdf` | 运行 [generate_popup_card.py](./scripts/generate_popup_card.py) |
| **Mode B · 交互调参 / 定制新主题** | 用户想实时拖拽人像站位、画笔修边、录制动态 3D 视频，或新增圣诞/新年/联名专属色系与摆件 | 在线/本地交互工作台或扩展后的主题代码 | 读取 [aesthetic-and-motion-spec.md](./references/aesthetic-and-motion-spec.md) 与 [customize-and-deploy.md](./references/customize-and-deploy.md) |
| **Mode C · B-Roll 录屏与线上发布** | 用户想录制 16:9 产品演示 B-Roll，或把定制后的工作台部署到 Cloudflare Workers 给粉丝在线玩 | 1080p 产品演示 MP4 + Cloudflare 永久线上链接（桌面/手机双端适配） | 读取 [customize-and-deploy.md](./references/customize-and-deploy.md) |

---

## 内置风格与参数速查表

### 1. 四大复古绣谱色系（`--theme`）
| ID | 中文名 | 视觉气质 | 默认布景 | 适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| `cobalt-embroidery`（默认） | 青花飞燕 | 亚麻棉布 × 钴蓝飞燕十字绣 × 鎏金星芒 | `linen-sunlight` | 通用祝福、新年/冬日礼赠、高审美纪念 |
| `mulberry-rose` | 莓果玫瑰 | 暖米纸 × 覆盆子酒红玫瑰藤蔓 × 复古金 | `linen-sunlight` | 恋人告白、纪念日、七夕、生日 |
| `moss-handpoke` | 苔绿飞鸟 | 手工亚麻 × 森林苔绿 × 陶土暖棕 | `linen-sunlight` | 好友/毕业/森系手作、圣诞折纸树 |
| `lotus-pastel` | 粉莲点绣 | 淡青玉粉 × 珍珠点绣 × 柔雾莲瓣 | `linen-sunlight` | 闺蜜/母亲节/春日治愈系 |

### 2. 四套布景氛围（`--scene`）
- `linen-sunlight`：亚麻绣布晨光（清爽自然，默认）
- `pattern-sheet`：复古绣谱画报（点阵手工图纸肌理）
- `nocturne`：午夜丝绒剧场（深蓝夜色强对比）
- `tabletop`：手作木桌暖灯（暖木桌面氛围光）

### 3. 人像排版、描边与头饰参数
- **人像数量（`--count`）**：`1`（单人居中）/ `2`（双人对称）/ `3`（双人 + 角落萌宠，默认）
- **抠图模式（`--cutout`）**：`auto`（浏览器本地 MediaPipe AI 智能抠图，默认）/ `color-bg`（纯色底泛洪）/ `circle`（圆形徽章）/ `original`（原图）
- **白边样式（`--border`）**：`torn`（手工撕纸白边，默认）/ `smooth`（平滑贴纸边）/ `polaroid`（复古拍立得）/ `none`（无白边）
- **趣味头饰（`--hat`）**：`none`（不戴）/ `beret`（画家贝雷）/ `crown`（黄铜小冠）/ `floral`（干花发环）/ `beanie`（冬日绒帽）/ `ribbon`（复古丝带）
- **静态图比例（`--aspect`）**：`3:4`（默认）/ `1:1` / `9:16` / `16:9`
- **实体折纸图纸（`--paper-size`）**：`A4`（默认）/ `A3`

---

## Mode A：一键生成 3D 立体贺卡标准流程

### Step 1｜收集或补全最小创作需求（避免多余追问）
只需确认以下 4 项（用户未指定的项直接使用高审美默认值即可直接出卡）：
1. **照片素材**：1–3 张本地人像/宠物照片路径（若用户未提供，自动使用工作台内置高审美样例人像）；
2. **主题与氛围**：从 4 大绣谱色系 + 4 套布景中选择（默认 `cobalt-embroidery` + `linen-sunlight`）；
3. **文字与署名**：
   - `line1`（上排立体字，建议 2–6 字，中英文均可，如 `岁岁` / `HAPPY`）
   - `line2`（下排立体字，建议 2–8 字，如 `常欢喜` / `NEW YEAR`）
   - `signature`（底部署名，如 `献给最爱的你`）
   - `date`（日期印记，如 `2026.12`）
4. **导出格式**：默认全套导出 `html,png,pdf`（可按需单选）。

### Step 2｜执行一键生成脚本
定位本技能目录下的 `scripts/generate_popup_card.py` 并执行（确保已安装 `playwright` Python 包）：

```bash
python3 <SKILL_DIR>/scripts/generate_popup_card.py \
  --theme cobalt-embroidery \
  --scene linen-sunlight \
  --count 3 \
  --line1 "岁岁" \
  --line2 "常欢喜" \
  --signature "献给最爱的你" \
  --date "2026.12" \
  --border torn \
  --hat none \
  --aspect 3:4 \
  --paper-size A4 \
  --formats html,png,pdf \
  --out-dir "<输出目录>"
```

- 传入真实用户照片时，追加对应参数：
  - `--left-photo "/abs/path/person1.jpg"`
  - `--right-photo "/abs/path/person2.jpg"`
  - `--corner-photo "/abs/path/pet.jpg"`
- **运行源自动发现优先级**（无需手动起本地开发服务器）：
  1. 显式传入 `--app-url`；
  2. 环境变量 `TREE_POPUP_CARD_DIST` 或技能内置 `resources/dist`（脚本会自动起本机随机端口临时静态服，用完自动关闭）；
  3. 自动回退至线上免费托管引擎 `https://popup-card-studio.tree-labs.workers.dev/`（任何机器零构建直接可用）。

### Step 3｜视觉验收与交付
1. 检查脚本输出的 JSON 结果，确认目标 `.html` / `.png` / `.pdf` 均已生成且文件非空；
2. 抽查生成的 `.png`（可加 `--preview-html-shot` 同步验收 HTML 展开预览图），确认人像抠图干净、中英文立体字无错位截断；
3. 向用户返回成品路径，并附上实用说明：
   - **发给朋友（电子版）**：直接发送 `.html` 文件，收件人手机或电脑浏览器双击即可拆卡、360° 拖拽欣赏；
   - **做实体手作（纸质版）**：把 300DPI `.pdf` 拿到打印店，选「250g 哑光铜版纸/卡纸、100% 实际大小不缩放」双页单面彩打，沿白边剪下按编号折贴即成。

---

## Mode B / C：定制开发、扩展主题与上线发布

- **扩展新主题 / 修改 3D 架构 / 保持 Tree 极简视觉 DNA**：先读 [aesthetic-and-motion-spec.md](./references/aesthetic-and-motion-spec.md)，严守 **7 条视觉设计红线** 与 **零主线程卡顿规范**。
- **录制产品演示 B-Roll 或部署到 Cloudflare Workers**：读 [customize-and-deploy.md](./references/customize-and-deploy.md)，按步骤完成编译、静态资源部署与桌面/手机双端验收。
