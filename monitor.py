#!/usr/bin/env python3
"""GTM Expert Monitor - 监控 GTM 领域专家的最新动态并推送到 Telegram"""

import json
import os
import sys
import time
import hashlib
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path

# ── 配置 ──────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
BOT_TOKEN = "8253280066:AAHwEex3vcCctO0ONlUVNW3XVYvHtWnCagw"
SEEN_FILE = BASE_DIR / "seen_urls.json"
CHAT_ID_FILE = BASE_DIR / "chat_id.txt"

TARGETS = [
    {
        "name": "April Dunford",
        "keywords": ["April Dunford"],
        "rss": ["https://aprildunford.com/feed/"],
        "twitter": "aprildunford",
    },
    {
        "name": "Chris Walker",
        "keywords": ["Chris Walker Refine Labs"],
        "rss": ["https://www.refinelabs.com/blog/rss.xml"],
        "twitter": "christopherjwalker",
    },
    {
        "name": "Kyle Poyar",
        "keywords": ["Kyle Poyar Growth Unhinged"],
        "rss": ["https://kylepoyar.substack.com/feed"],
        "twitter": "kylepoyar",
    },
    {
        "name": "Elena Verna",
        "keywords": ["Elena Verna PLG growth"],
        "rss": [],
        "twitter": "elenaaverna",
    },
    {
        "name": "Dave Gerhardt",
        "keywords": ["Dave Gerhardt Exit Five"],
        "rss": ["https://exitfive.substack.com/feed"],
        "twitter": "davegerhardt",
    },
    {
        "name": "Jason Lemkin",
        "keywords": ["Jason Lemkin SaaStr"],
        "rss": ["https://www.saastr.com/feed/"],
        "twitter": "jasonlk",
    },
    {
        "name": "Harry Stebbings",
        "keywords": ["Harry Stebbings 20VC"],
        "rss": ["https://feeds.transistor.fm/the-twenty-minute-vc"],
        "twitter": "HarryStebbings",
    },
]


# ── 工具函数 ──────────────────────────────────────────

def load_seen():
    if SEEN_FILE.exists():
        return json.loads(SEEN_FILE.read_text())
    return {}


def save_seen(seen):
    SEEN_FILE.write_text(json.dumps(seen, indent=2))


def get_chat_id():
    if CHAT_ID_FILE.exists():
        cid = CHAT_ID_FILE.read_text().strip()
        if cid:
            return cid
    return None


def save_chat_id(cid):
    CHAT_ID_FILE.write_text(str(cid))


def url_hash(url):
    return hashlib.md5(url.encode()).hexdigest()


def http_get(url, timeout=15):
    """简单的 HTTP GET，返回 (status_code, body_str)"""
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (GTM-Monitor/1.0)",
            "Accept": "application/xml, application/rss+xml, application/atom+xml, text/xml, */*",
        })
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except Exception as e:
        return 0, str(e)


# ── Telegram ─────────────────────────────────────────

def tg_api(method, params=None):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    if params:
        data = urllib.parse.urlencode(params).encode()
    else:
        data = None
    try:
        req = urllib.request.Request(url, data=data)
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception as e:
        print(f"[TG ERROR] {e}")
        return None


def send_telegram(text, parse_mode="HTML"):
    chat_id = get_chat_id()
    if not chat_id:
        print("[WARN] No chat_id, skipping send")
        return False
    result = tg_api("sendMessage", {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": False,
    })
    return result and result.get("ok")


def try_capture_chat_id():
    """尝试从 getUpdates 捕获 chat_id"""
    result = tg_api("getUpdates")
    if result and result.get("result"):
        for update in result["result"]:
            chat = update.get("message", {}).get("chat", {})
            cid = chat.get("id")
            if cid:
                save_chat_id(cid)
                print(f"[OK] Captured chat_id: {cid}")
                return cid
    return None


# ── RSS 解析 ──────────────────────────────────────────

def parse_rss(xml_text):
    """解析 RSS/Atom XML，返回 [{title, url, published, summary}]"""
    items = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return items

    # 处理命名空间
    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "dc": "http://purl.org/dc/elements/1.1/",
        "content": "http://purl.org/rss/1.0/modules/content/",
    }

    # RSS 2.0
    for item in root.findall(".//item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub = (item.findtext("pubDate") or item.findtext("dc:date", namespaces=ns) or "").strip()
        desc = (item.findtext("description") or "")[:300].strip()
        if link:
            items.append({"title": title, "url": link, "published": pub, "summary": desc})

    # Atom
    if not items:
        for entry in root.findall(".//atom:entry", ns):
            title = (entry.findtext("atom:title", namespaces=ns) or "").strip()
            link_el = entry.find("atom:link[@rel='alternate']", ns)
            if link_el is None:
                link_el = entry.find("atom:link", ns)
            link = link_el.get("href", "") if link_el is not None else ""
            pub = (entry.findtext("atom:published", namespaces=ns) or
                   entry.findtext("atom:updated", namespaces=ns) or "").strip()
            desc = (entry.findtext("atom:summary", namespaces=ns) or "")[:300].strip()
            if link:
                items.append({"title": title, "url": link, "published": pub, "summary": desc})

    return items


# ── Web 搜索（通过 Google News RSS）──────────────────

def search_google_news(query):
    """通过 Google News RSS 搜索最新相关内容"""
    encoded = urllib.parse.quote(query)
    url = f"https://news.google.com/rss/search?q={encoded}&hl=en-US&gl=US&ceid=US:en"
    status, body = http_get(url)
    if status == 200:
        return parse_rss(body)
    return []


# ── X/Twitter RSS（通过 nitter 或 RSSHub）────────────

def fetch_twitter_rss(username):
    """通过多个 Twitter RSS 代理获取推文"""
    proxies = [
        f"https://nitter.privacydev.net/{username}/rss",
        f"https://rss.app/feeds/v1.1/{username}.xml",
    ]
    for proxy_url in proxies:
        status, body = http_get(proxy_url, timeout=10)
        if status == 200:
            items = parse_rss(body)
            if items:
                return items
    return []


# ── 核心逻辑 ──────────────────────────────────────────

def check_rss_feeds(target, seen):
    """检查目标的 RSS 源"""
    new_items = []
    for rss_url in target.get("rss", []):
        status, body = http_get(rss_url)
        if status != 200:
            continue
        items = parse_rss(body)
        for item in items[:5]:  # 只取最新的 5 条
            h = url_hash(item["url"])
            if h not in seen:
                seen[h] = datetime.now().isoformat()
                new_items.append({
                    "source": "RSS",
                    "person": target["name"],
                    **item,
                })
    return new_items


def check_web_search(target, seen):
    """通过 Google News 搜索目标的最新内容"""
    new_items = []
    for kw in target.get("keywords", [])[:2]:  # 限制关键词数
        items = search_google_news(kw)
        for item in items[:3]:
            h = url_hash(item["url"])
            if h not in seen:
                seen[h] = datetime.now().isoformat()
                new_items.append({
                    "source": "Web",
                    "person": target["name"],
                    **item,
                })
    return new_items


def check_twitter(target, seen):
    """检查 Twitter 推文"""
    username = target.get("twitter")
    if not username:
        return []
    new_items = []
    items = fetch_twitter_rss(username)
    for item in items[:3]:
        h = url_hash(item["url"])
        if h not in seen:
            seen[h] = datetime.now().isoformat()
            new_items.append({
                "source": "X/Twitter",
                "person": target["name"],
                **item,
            })
    return new_items


def format_message(items):
    """将新发现的内容格式化为 Telegram 消息"""
    if not items:
        return None

    lines = [f" <b>GTM Expert Updates</b>\n"]

    for item in items:
        source_emoji = {"RSS": " ", "Web": " ", "X/Twitter": " "}.get(item["source"], "•")
        lines.append(f"{source_emoji} <b>{item['person']}</b> [{item['source']}]")
        lines.append(f"  <a href=\"{item['url']}\">{item['title']}</a>")
        if item.get("summary"):
            # 清理 HTML 标签
            summary = item["summary"].replace("<", "&lt;").replace(">", "&gt;")
            lines.append(f"  <i>{summary[:150]}...</i>")
        lines.append("")

    lines.append(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    return "\n".join(lines)


def run_once():
    """执行一次完整的检查"""
    seen = load_seen()
    all_new = []

    print(f"[{datetime.now().strftime('%H:%M:%S')}] Starting check...")

    for target in TARGETS:
        name = target["name"]
        try:
            # RSS
            new_rss = check_rss_feeds(target, seen)
            all_new.extend(new_rss)
            if new_rss:
                print(f"  [RSS] {name}: {len(new_rss)} new items")

            # Web search
            new_web = check_web_search(target, seen)
            all_new.extend(new_web)
            if new_web:
                print(f"  [Web] {name}: {len(new_web)} new items")

            # Twitter
            new_tw = check_twitter(target, seen)
            all_new.extend(new_tw)
            if new_tw:
                print(f"  [X] {name}: {len(new_tw)} new items")

        except Exception as e:
            print(f"  [ERR] {name}: {e}")

    save_seen(seen)

    if all_new:
        msg = format_message(all_new)
        if msg:
            print(f"\n  Sending {len(all_new)} new items to Telegram...")
            sent = send_telegram(msg)
            if sent:
                print("  ✅ Sent!")
            else:
                print("  ❌ Failed to send (check chat_id)")
                print(f"\n{msg}")
    else:
        print("  No new items found.")

    return all_new


def run_loop(interval=3600):
    """持续运行监控循环"""
    print(f" GTM Expert Monitor started")
    print(f"   Monitoring {len(TARGETS)} experts")
    print(f"   Check interval: {interval}s ({interval//60}min)")
    print(f"   Bot: @faelan_hermess_bot")

    # 尝试捕获 chat_id
    if not get_chat_id():
        print("\n⏳ Waiting for first message to capture chat_id...")
        print("   → Please send /start to @faelan_hermess_bot on Telegram")
        for i in range(60):  # 等最多 5 分钟
            cid = try_capture_chat_id()
            if cid:
                break
            time.sleep(5)
        if not get_chat_id():
            print("⚠️  Could not capture chat_id. Will print to console instead.")

    print(f"\n▶ Starting monitoring loop...\n")

    while True:
        try:
            run_once()
        except KeyboardInterrupt:
            print("\n⏹ Monitor stopped.")
            break
        except Exception as e:
            print(f"[FATAL] {e}")
        print(f"\n⏰ Next check in {interval}s...\n")
        time.sleep(interval)


# ── 入口 ──────────────────────────────────────────────

if __name__ == "__main__":
    if "--once" in sys.argv:
        run_once()
    elif "--capture" in sys.argv:
        print("Waiting for message... Send /start to @faelan_hermess_bot")
        for i in range(120):
            cid = try_capture_chat_id()
            if cid:
                print(f"✅ Got chat_id: {cid}")
                break
            time.sleep(3)
        else:
            print("❌ Timeout. Please provide chat_id manually.")
    else:
        interval = 3600
        if "--fast" in sys.argv:
            interval = 300  # 测试模式：5 分钟
        run_loop(interval)
