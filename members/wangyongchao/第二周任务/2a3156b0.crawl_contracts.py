#!/usr/bin/env python3
# -*- coding: utf-8 -*-


from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlparse

# Selenium 与本机 chromedriver 通信走 localhost；若系统设置了 HTTP 代理，
# 必须把本地地址排除，否则 WebDriver 命令会被代理拦截。
os.environ["NO_PROXY"] = "localhost,127.0.0.1" + (
    "," + os.environ["NO_PROXY"] if os.environ.get("NO_PROXY") else ""
)
os.environ["no_proxy"] = os.environ["NO_PROXY"]

from selenium import webdriver
from selenium.common.exceptions import (
    JavascriptException,
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

START_URL = "https://www.shsongjiang.net/case/1001.html"
WORKSPACE = Path(__file__).resolve().parent
DEFAULT_DRIVER = WORKSPACE / "driver" / "chromedriver-win64" / "chromedriver.exe"
DEFAULT_BROWSER = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")
NEXT_SELECTOR = "#nav-single .nav-next a"
BLOCK_SELECTOR = ".pro-item.entry-content"
KEYWORDS = ("合同介绍", "合同扫描件", "真实性合同", "合同实拍")
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def safe_name(text: str, max_len: int = 60) -> str:
    """把网页标题转成可作目录名的安全字符串。"""
    text = re.sub(r'[\\/:*?"<>|\r\n\t]+', "_", text).strip(" ._")
    return (text[:max_len] or "untitled")


def build_driver(browser: str, headless: bool, driver_path: str | None = None, browser_path: str | None = None):
    """创建 Chrome / Edge 驱动，优先使用本机浏览器。"""
    if browser == "edge":
        from selenium.webdriver.edge.options import Options
        from selenium.webdriver.edge.service import Service as EdgeService

        options = Options()
        if headless:
            options.add_argument("--headless=new")
    else:
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service as ChromeService

        options = Options()
        if headless:
            options.add_argument("--headless=new")

    for arg in (
        "--disable-gpu",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--window-size=1440,1000",
        "--ignore-certificate-errors",
    ):
        options.add_argument(arg)
    options.add_argument(f"--user-agent={UA}")
    options.set_capability("pageLoadStrategy", "eager")
    if browser_path:
        options.binary_location = browser_path

    if browser == "edge":
        if driver_path:
            return webdriver.Edge(service=EdgeService(executable_path=driver_path), options=options)
        return webdriver.Edge(options=options)
    if driver_path:
        return webdriver.Chrome(service=ChromeService(executable_path=driver_path), options=options)
    return webdriver.Chrome(options=options)


def page_title(driver) -> str:
    try:
        return driver.find_element(By.CSS_SELECTOR, "h1").text.strip()
    except NoSuchElementException:
        return driver.title.strip()


def contract_image_urls(driver) -> list[str]:
    """提取当前页合同区块中的图片 URL。"""
    blocks = driver.find_elements(By.CSS_SELECTOR, BLOCK_SELECTOR)
    target = []
    for block in blocks:
        try:
            text = block.text
        except StaleElementReferenceException:
            continue
        if any(kw in text for kw in KEYWORDS):
            target.append(block)

    # 该站大多数页面的第二个 pro-item 即合同扫描件区块；
    # 部分页面没有说明文字，用位置兜底。
    if not target and len(blocks) >= 2:
        target = [blocks[1]]
    if not target:
        target = blocks

    urls: list[str] = []
    seen = set()
    for block in target:
        for img in block.find_elements(By.TAG_NAME, "img"):
            src = img.get_attribute("src") or img.get_attribute("data-src") or ""
            src = src.strip()
            if not src or src.startswith("data:"):
                continue
            full = urljoin(driver.current_url, src)
            if full not in seen:
                seen.add(full)
                urls.append(full)
    return urls


def download_image(url: str, dest: Path, referer: str, retries: int = 3) -> bool:
    """下载单张图片并做基本格式校验，失败时尝试把 http 换成 https。"""
    candidates = [url]
    if url.startswith("http://"):
        candidates.append("https://" + url[len("http://") :])

    headers = {"User-Agent": UA, "Referer": referer}
    last_error = None
    for candidate in candidates:
        for attempt in range(retries):
            try:
                req = urllib.request.Request(candidate, headers=headers)
                with urllib.request.urlopen(req, timeout=25) as resp:
                    body = resp.read()
                    ctype = resp.headers.get("Content-Type", "")
                if len(body) < 1024:
                    raise ValueError(f"图片过小: {len(body)} bytes")
                if not (body[:3] == b"\xff\xd8\xff" or body[:8] == b"\x89PNG\r\n\x1a\n"):
                    raise ValueError(f"非 JPEG/PNG 内容: {candidate} ({ctype})")
                dest.write_bytes(body)
                return True
            except Exception as exc:  # noqa: BLE001 - 网络请求需要多重兜底
                last_error = exc
                time.sleep(0.6 * (attempt + 1))
    log(f"  下载失败: {url} ({last_error})")
    return False


def click_next(driver, wait: WebDriverWait) -> bool:
    """点击"下一篇"，并等待浏览器 URL 真正发生变化。"""
    try:
        link = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, NEXT_SELECTOR)))
        old_url = driver.current_url
        try:
            link.click()
        except (WebDriverException, JavascriptException):
            driver.execute_script("arguments[0].click();", link)
        wait.until(lambda d: d.current_url != old_url)
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "h1")))
        return True
    except (TimeoutException, NoSuchElementException):
        return False


def crawl(args) -> None:
    out_dir = Path(args.output).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "index.csv"
    progress_path = out_dir / "progress.json"

    csv_file = csv_path.open("w", newline="", encoding="utf-8-sig")
    writer = csv.writer(csv_file)
    writer.writerow(["页码", "页面标题", "页面URL", "图片URL", "本地文件", "状态"])

    driver = build_driver(args.browser, not args.visible, args.driver, args.browser_path)
    wait = WebDriverWait(driver, 20)
    visited: set[str] = set()
    page_count = 0
    image_count = 0
    fail_count = 0

    try:
        driver.set_page_load_timeout(40)
        log(f"打开起始页: {args.start_url}")
        driver.get(args.start_url)

        while page_count < args.pages:
            current_url = driver.current_url
            if current_url in visited:
                log(f"检测到重复页面，停止: {current_url}")
                break
            visited.add(current_url)
            page_count += 1

            title = page_title(driver)
            log(f"第 {page_count}/{args.pages} 页: {title} | {current_url}")

            image_urls = contract_image_urls(driver)
            page_dir = out_dir / f"{page_count:03d}_{safe_name(title)}"
            page_dir.mkdir(parents=True, exist_ok=True)

            if not image_urls:
                log("  警告: 未找到合同图片")
                writer.writerow([page_count, title, current_url, "", "", "无图片"])

            for idx, img_url in enumerate(image_urls, start=1):
                ext = Path(urlparse(img_url).path).suffix.lower()
                ext = ext if ext in {".jpg", ".jpeg", ".png", ".webp"} else ".jpg"
                dest = page_dir / f"contract_{idx:02d}{ext}"
                ok = download_image(img_url, dest, referer=current_url)
                if ok:
                    image_count += 1
                else:
                    fail_count += 1
                writer.writerow(
                    [page_count, title, current_url, img_url, str(dest) if ok else "", "成功" if ok else "失败"]
                )
                csv_file.flush()
            log(f"  本页合同图片 {len(image_urls)} 张，累计成功 {image_count} 张")

            progress_path.write_text(
                json.dumps(
                    {
                        "pages_done": page_count,
                        "images_done": image_count,
                        "failed_images": fail_count,
                        "visited_urls": sorted(visited),
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

            if page_count >= args.pages:
                log("已达到指定页数，结束。")
                break

            time.sleep(args.delay)
            if not click_next(driver, wait):
                log("没有找到可用的'下一篇'链接，结束。")
                break
    finally:
        csv_file.close()
        driver.quit()

    log(f"完成：共爬取 {page_count} 页，保存合同图片 {image_count} 张，失败 {fail_count} 张。")
    log(f"输出目录: {out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Selenium 爬取淞江合同案例图片")
    parser.add_argument("--pages", type=int, default=50, help="要爬取的页面数（默认 50）")
    parser.add_argument("--start-url", default=START_URL, help="起始页面 URL")
    parser.add_argument("--output", default="contract_images", help="图片输出目录")
    parser.add_argument("--browser", choices=["chrome", "edge"], default="chrome", help="浏览器类型")
    parser.add_argument("--delay", type=float, default=0.8, help="每次翻页后的等待秒数")
    parser.add_argument("--visible", action="store_true", help="显示浏览器窗口（默认无头模式）")
    parser.add_argument(
        "--driver",
        default=str(DEFAULT_DRIVER) if DEFAULT_DRIVER.exists() else None,
        help="浏览器驱动可执行文件路径（如 chromedriver.exe）",
    )
    parser.add_argument(
        "--browser-path",
        default=str(DEFAULT_BROWSER) if DEFAULT_BROWSER.exists() else None,
        help="浏览器主程序路径（如 chrome.exe）",
    )
    args = parser.parse_args()
    if args.pages < 1:
        parser.error("--pages 必须大于 0")
    crawl(args)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("用户中断")
