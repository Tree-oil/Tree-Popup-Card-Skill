#!/usr/bin/env python3
"""
generate_popup_card.py — Tree-popup-card 一键生成 3D 立体贺卡 CLI 引擎

输入 1-3 张照片、绣谱色系、布景与自定义祝福语，自动驱动「绣谱工坊」核心引擎完成
本地 AI 抠图、白边/头饰合成与 3D 渲染，一键产出：
  - 零依赖离线互动 3D HTML 电子贺卡（手机/电脑浏览器直接开合 + 360° 拖拽）
  - 高清 3D PNG 立体贺卡图（支持 3:4 / 1:1 / 9:16 / 16:9）
  - 300DPI 双页可打印实体折纸 PDF 图纸（支持 A4 / A3）
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import mimetypes
import os
import platform
import re
import socketserver
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent
SKILL_BUNDLED_DIST = SKILL_DIR / "resources" / "dist"
DEFAULT_CLOUD_URL = "https://popup-card-studio.tree-labs.workers.dev/"

THEME_LABELS = {
    "cobalt-embroidery": "青花飞燕",
    "mulberry-rose": "莓果玫瑰",
    "moss-handpoke": "苔绿飞鸟",
    "lotus-pastel": "粉莲点绣",
}

SCENE_LABELS = {
    "linen-sunlight": "亚麻绣布晨光",
    "pattern-sheet": "复古绣谱画报",
    "nocturne": "午夜丝绒剧场",
    "tabletop": "手作木桌暖灯",
}

COUNT_LABELS = {1: "单人", 2: "双人", 3: "双人+萌宠"}
CUTOUT_LABELS = {"auto": "AI", "color-bg": "纯底", "circle": "圆形", "original": "原图"}
BORDER_LABELS = {"torn": "撕纸边", "smooth": "平滑边", "polaroid": "拍立得", "none": "无边"}
HAT_LABELS = {
    "none": "不戴",
    "beret": "画家贝雷",
    "crown": "黄铜小冠",
    "floral": "干花发环",
    "beanie": "冬日绒帽",
    "ribbon": "复古丝带",
}


class QuietSpaHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".wasm": "application/wasm",
        ".tflite": "application/octet-stream",
        ".js": "application/javascript",
        ".mjs": "application/javascript",
        ".css": "text/css",
    }

    def log_message(self, format, *args):  # noqa: A002
        return


def start_local_dist_server(dist_dir: Path) -> tuple[socketserver.TCPServer, str]:
    mimetypes.add_type("application/wasm", ".wasm")
    handler = functools.partial(QuietSpaHandler, directory=str(dist_dir))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, f"http://127.0.0.1:{port}/"


def resolve_app_source(explicit_url: str | None) -> tuple[str, socketserver.TCPServer | None]:
    if explicit_url:
        return explicit_url, None

    candidates: list[Path] = []
    env_dist = os.environ.get("TREE_POPUP_CARD_DIST")
    if env_dist:
        candidates.append(Path(env_dist).expanduser())
    candidates.append(SKILL_BUNDLED_DIST)

    for candidate in candidates:
        if (candidate / "index.html").is_file():
            srv, url = start_local_dist_server(candidate)
            return url, srv

    return DEFAULT_CLOUD_URL, None


def safe_slug(text: str) -> str:
    cleaned = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", text.strip())
    return cleaned.strip("_") or "3d_popup_card"


def wait_cutouts_idle(page, timeout_s: float = 25.0):
    page.wait_for_timeout(450)
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout_s:
        if page.locator(".topbar-status").count() == 0:
            break
        page.wait_for_timeout(150)
    page.wait_for_timeout(350)


def launch_browser(p, headed: bool):
    args = [
        "--enable-webgl",
        "--ignore-gpu-blocklist",
        "--window-size=1440,860",
    ]
    if platform.system() == "Darwin":
        args.extend(["--use-gl=angle", "--use-angle=metal"])

    # Prefer system Chrome when available; smoothly fall back to bundled Playwright Chromium
    for kwargs in (
        {"channel": "chrome", "headless": not headed, "args": args},
        {"headless": not headed, "args": args},
    ):
        try:
            return p.chromium.launch(**kwargs)
        except Exception:
            continue
    return p.chromium.launch(headless=not headed, args=args)


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Tree-popup-card 一键生成 3D 立体贺卡工具")
    ap.add_argument("--theme", choices=list(THEME_LABELS), default="cobalt-embroidery")
    ap.add_argument("--scene", choices=list(SCENE_LABELS), default=None)
    ap.add_argument("--count", type=int, choices=[1, 2, 3], default=3)
    ap.add_argument("--left-photo", type=str, default=None, help="左主角（或单人主角）本地照片路径")
    ap.add_argument("--right-photo", type=str, default=None, help="右主角本地照片路径")
    ap.add_argument("--corner-photo", type=str, default=None, help="角落萌宠/小人本地照片路径")
    ap.add_argument("--cutout", choices=list(CUTOUT_LABELS), default="auto")
    ap.add_argument("--border", choices=list(BORDER_LABELS), default="torn")
    ap.add_argument("--hat", choices=list(HAT_LABELS), default="none")
    ap.add_argument("--line1", type=str, default=None, help="上排立体字")
    ap.add_argument("--line2", type=str, default=None, help="下排立体字")
    ap.add_argument("--signature", type=str, default=None, help="底部署名")
    ap.add_argument("--date", type=str, default=None, help="日期印记")
    ap.add_argument("--aspect", choices=["3:4", "1:1", "9:16", "16:9"], default="3:4")
    ap.add_argument("--paper-size", choices=["A4", "A3"], default="A4")
    ap.add_argument(
        "--formats",
        type=str,
        default="html,png,pdf",
        help="逗号分隔的输出格式子集：html,png,pdf（默认全套导出）",
    )
    ap.add_argument("--out-dir", type=str, required=True, help="输出目录路径")
    ap.add_argument("--name-prefix", type=str, default=None, help="输出文件名前缀")
    ap.add_argument("--app-url", type=str, default=None, help="可选：自定义工作台 URL")
    ap.add_argument("--headed", action="store_true", help="显示浏览器窗口运行（默认无头静默运行）")
    ap.add_argument("--preview-html-shot", action="store_true", help="额外输出导出的互动 HTML 展开预览截屏")
    return ap.parse_args()


def main():
    args = parse_args()
    formats = {f.strip().lower() for f in args.formats.split(",") if f.strip()}
    valid_formats = {"html", "png", "pdf"}
    unknown = formats - valid_formats
    if unknown:
        raise SystemExit(f"Unsupported format(s): {sorted(unknown)}. Allowed: html,png,pdf")

    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    for flag, raw in [
        ("--left-photo", args.left_photo),
        ("--right-photo", args.right_photo),
        ("--corner-photo", args.corner_photo),
    ]:
        if raw and not Path(raw).expanduser().is_file():
            raise SystemExit(f"{flag} file not found: {raw}")

    app_url, server = resolve_app_source(args.app_url)
    prefix = safe_slug(
        args.name_prefix
        or f"{THEME_LABELS[args.theme]}_{args.line1 or ''}_{args.line2 or ''}".strip("_")
    )

    outputs: dict[str, str] = {}
    console_errors: list[str] = []

    try:
        with sync_playwright() as p:
            browser = launch_browser(p, headed=args.headed)
            ctx = browser.new_context(
                viewport={"width": 1440, "height": 810},
                device_scale_factor=1.3333333,
                accept_downloads=True,
            )
            page = ctx.new_page()
            page.on(
                "console",
                lambda m: console_errors.append(m.text) if m.type == "error" else None,
            )
            page.on("pageerror", lambda e: console_errors.append(str(e)))

            page.goto(app_url, wait_until="networkidle", timeout=45000)
            wait_cutouts_idle(page, timeout_s=30.0)

            # 1. Style tab: theme & optional scene
            page.locator(".inspector-tab", has_text="风格").click()
            page.wait_for_timeout(180)
            page.locator(".theme-item", has_text=THEME_LABELS[args.theme]).click()
            page.wait_for_timeout(300)
            if args.scene:
                page.locator(".scene-btn", has_text=SCENE_LABELS[args.scene]).click()
                page.wait_for_timeout(250)

            # 2. Portrait tab: count, optional photo uploads, cutout/border/hat
            page.locator(".inspector-tab", has_text="人像").click()
            page.wait_for_timeout(180)
            page.locator(".inspector-scroll").get_by_role(
                "button", name=COUNT_LABELS[args.count], exact=True
            ).click()
            page.wait_for_timeout(200)

            slot_configs = [
                ("左主角", args.left_photo),
                ("右主角", args.right_photo if args.count >= 2 else None),
                ("角落", args.corner_photo if args.count >= 3 else None),
            ]
            cutout_group = page.locator(".group-block", has_text="抠图与描边")
            pose_group = page.locator(".group-block", has_text="头饰与站位")

            for slot_label, photo_path in slot_configs:
                slot_btn = page.locator(".slot-avatar-btn", has_text=slot_label)
                if slot_btn.count() == 0:
                    continue
                if photo_path or args.cutout != "auto" or args.border != "torn" or args.hat != "none":
                    slot_btn.click()
                    page.wait_for_timeout(140)
                if photo_path:
                    page.locator("input[type='file']").set_input_files(
                        str(Path(photo_path).expanduser().resolve())
                    )
                    wait_cutouts_idle(page, timeout_s=30.0)
                if args.cutout != "auto":
                    cutout_group.get_by_role(
                        "button", name=CUTOUT_LABELS[args.cutout], exact=True
                    ).click()
                    wait_cutouts_idle(page, timeout_s=15.0)
                if args.border != "torn":
                    cutout_group.get_by_role(
                        "button", name=BORDER_LABELS[args.border], exact=True
                    ).click()
                    wait_cutouts_idle(page, timeout_s=15.0)
                if args.hat != "none" and slot_label != "角落":
                    pose_group.get_by_role(
                        "button", name=HAT_LABELS[args.hat], exact=True
                    ).click()
                    wait_cutouts_idle(page, timeout_s=15.0)

            # 3. Text & Export tab
            page.locator(".inspector-tab", has_text="文字与导出").click()
            page.wait_for_timeout(180)

            if args.line1 is not None:
                page.locator(".text-field", has_text="上排字").locator("input").fill(args.line1)
            if args.line2 is not None:
                page.locator(".text-field", has_text="下排字").locator("input").fill(args.line2)
            if args.signature is not None:
                page.locator(".text-field", has_text="底部署名").locator("input").fill(args.signature)
            if args.date is not None:
                page.locator(".text-field", has_text="日期").locator("input").fill(args.date)
            page.wait_for_timeout(350)

            digital_group = page.locator(".group-block", has_text="数字成品")
            digital_group.get_by_role("button", name=args.aspect, exact=True).click()
            page.wait_for_timeout(160)

            print_group = page.locator(".group-block", has_text="实体折纸印刷")
            print_group.get_by_role("button", name=args.paper_size, exact=True).click()
            page.wait_for_timeout(200)

            # Ensure 3D WebGL frame settles cleanly before exporting
            page.wait_for_timeout(600)

            # Export requested formats
            if "png" in formats:
                with page.expect_download(timeout=25000) as dl_info:
                    page.locator(".inspector-footer .btn-primary-cta").click()
                png_path = out_dir / f"{prefix}_3D封面_{args.aspect.replace(':', 'x')}.png"
                dl_info.value.save_as(str(png_path))
                outputs["png"] = str(png_path)
                page.wait_for_timeout(300)

            if "html" in formats:
                with page.expect_download(timeout=25000) as dl_info:
                    digital_group.locator(".btn-flat", has_text="导出互动 HTML").click()
                html_path = out_dir / f"{prefix}_3D互动贺卡.html"
                dl_info.value.save_as(str(html_path))
                outputs["html"] = str(html_path)
                page.wait_for_timeout(300)

                if args.preview_html_shot:
                    ep = ctx.new_page()
                    ep.goto(html_path.as_uri(), wait_until="load")
                    ep.wait_for_timeout(2400)
                    shot_path = out_dir / f"{prefix}_HTML预览.png"
                    ep.screenshot(path=str(shot_path))
                    outputs["html_preview_png"] = str(shot_path)
                    ep.close()

            if "pdf" in formats:
                with page.expect_download(timeout=35000) as dl_info:
                    page.locator(".inspector-footer .btn-flat").click()
                pdf_path = out_dir / f"{prefix}_300DPI折纸图纸_{args.paper_size}.pdf"
                dl_info.value.save_as(str(pdf_path))
                outputs["pdf"] = str(pdf_path)

            ctx.close()
            browser.close()
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()

    summary = {
        "status": "ok",
        "source_url": app_url,
        "theme": args.theme,
        "scene": args.scene or "theme-default",
        "outputs": {
            k: {
                "path": v,
                "size_kb": round(Path(v).stat().st_size / 1024, 1),
            }
            for k, v in outputs.items()
        },
        "console_errors": console_errors,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
