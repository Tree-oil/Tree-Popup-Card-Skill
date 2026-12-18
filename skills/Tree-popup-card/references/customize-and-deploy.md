# 主题扩展、产品演示 B-Roll 录制与 Cloudflare 上线手册

---

## 一、核心源码模块架构

当你基于这套架构搭建或二次定制本地 3D 立体贺卡工作台（Vite + React 19 + TypeScript + Three.js + jsPDF + `@mediapipe/tasks-vision`）时，推荐保持以下 7 个高内聚引擎分层：

- `src/data/themes.ts`：绣谱主题配色、布景配置、头饰清单、默认摆件与打印店话术
- `src/engine/paperTextures.ts`：程序化亚麻棉布肌理、复古十字绣花纹、封面椭圆徽章、立体字块画布生成器
- `src/engine/cutoutEngine.ts`：同源本地 MediaPipe AI 抠图（`/mediapipe/wasm` + `/mediapipe/selfie_segmenter.tflite`）+ 泛洪/圆形兜底 + 2D EDT 撕纸/平滑白边 + 拍立得 + 头饰合成
- `src/engine/popupCardScene.ts`：Three.js 3D 折纸核心、脏检查渲染、高清 PNG 截图、5.4s 编排 WebM 录屏
- `src/engine/htmlCardExporter.ts`：零依赖单文件 3D 互动 HTML 电子贺卡导出器
- `src/engine/printableSheet.ts`：300DPI A4/A3 双页折纸印刷图纸与 jsPDF 导出器
- `src/engine/paperSound.ts`：Web Audio 3 层棉纸折合音效合成器

---

## 二、快速扩展一个全新节日/联名主题（3 处改动）

以新增 `spring-lantern`（新春灯笼刺绣）为例：
1. 在 `src/types/card.ts` 的 `ThemeId` 联合类型中追加 `'spring-lantern'`；
2. 在 `src/data/themes.ts` 的 `THEME_LIST` 中添加配色、默认祝福语、署名与默认启用摆件；
3. 在 `src/components/ControlPanel.tsx` 的 `SHORT_THEME_NAMES` 中补充 4 字短名（如 `'朱红花灯'`），并在 `src/engine/paperTextures.ts` 中为该主题补充十字绣角花纹样；
4. 运行 `npm run build` 确认 TypeScript 编译零报错。

---

## 三、录制 16:9 产品演示级 B-Roll 方法论

推荐采用 **Playwright + Chrome GPU（macOS Metal）+ CDP `Page.startScreencast` + 壁钟时间戳 `ffconcat` 合成**：
- 视口：`1440×810 @ 1.333x DPR` = 精确 `1920×1080`（16:9，中文字号比 1× 1080p 清晰 33%，无系统标题栏干扰）；
- 注入平滑贝塞尔缓动 SVG 光标与点击涟漪，每个状态切换后保持 **2.0–3.2 秒展示停顿**，方便后期剪辑与口播对轨；
- 导出互动 HTML 后，在新标签页切换 CDP 录屏流，录制收件人视角的「自动绽放 → 左右 3D 拖拽旋转 → 合上封面 → 再次拆开」，再无缝切回工作台完成闭环。

---

## 四、部署到 Cloudflare Workers Static Assets（永久免费边缘托管）

> 推荐使用 **Workers Static Assets**（支持单文件最高 25 MiB，可把 11MB MediaPipe WASM 与 `.tflite` 模型一起同源托管，访问无需拉取海外模型 CDN，且零冷启动）。

### 方式 1：使用 Cloudflare CLI（`cf`）
```bash
npm run build
cf deploy ./dist
```

### 方式 2：使用 Workers Static Assets Direct Upload API
1. 执行 `npm run build` 生成 `dist/`；
2. 为 `dist/` 中每个文件计算 32 位十六进制摘要：`sha256(base64(bytes) + ext_without_dot)[:32]`；
3. 调用 `POST /accounts/{account_id}/workers/scripts/{worker_name}/assets-upload-session` 提交 manifest，拿到上传 `jwt` 与 `buckets`；
4. 逐个 bucket 以 `multipart/form-data`（`?base64=true`）上传至 `POST /accounts/{account_id}/workers/assets/upload`，务必为每个文件部分设置正确 `Content-Type`（`.wasm` 必须为 `application/wasm`），最后一块返回 `completion_jwt`；
5. 调用 `PUT /accounts/{account_id}/workers/scripts/{worker_name}`（仅传 `metadata` 附带 `assets.jwt` 与 `not_found_handling: "single-page-application"`）并启用 `workers.dev` 子域或绑定自定义域名。

### 上线前强制双端验收清单
- `curl -sI` 抽查 `/`、`*.wasm`（必须 `application/wasm`）、`*.tflite`、`samples/*.png` 全部返回 `HTTP/2 200`；
- 电脑端 `1440×810` 与手机端 `390×844` 实机打开验证：控制台 `0` 报错、底部栏不换行、竖屏 3D 贺卡左右完整居中。
