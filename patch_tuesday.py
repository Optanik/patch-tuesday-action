"""Reads the latest Patch Tuesday from an RSS feed and posts it to Slack, Teams or a GitHub issue.
Standard library only, so it runs on any GitHub-hosted runner."""
import html
import json
import os
import re
import sys
import urllib.request
import uuid
import xml.etree.ElementTree as ET

UA = {"User-Agent": "patch-tuesday-action/1.0 (+https://github.com/Optanik/patch-tuesday-action)"}


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


def post(url: str, payload: dict, headers: dict | None = None) -> None:
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        r.read()


def text_of(desc_html: str) -> str:
    s = re.sub(r"<li>", "\n- ", desc_html)
    s = re.sub(r"</p>|<br\s*/?>|</ul>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    return re.sub(r"\n{3,}", "\n\n", s).strip()


def set_output(name: str, value: str) -> None:
    with open(os.environ["GITHUB_OUTPUT"], "a") as fh:
        delim = f"EOF_{uuid.uuid4().hex}"
        fh.write(f"{name}<<{delim}\n{value}\n{delim}\n")


def read() -> None:
    root = ET.fromstring(fetch(os.environ.get("FEED_URL") or "https://optanik.com/patch-tuesday/feed.xml"))
    item = root.find("./channel/item")
    if item is None:
        sys.exit("The feed has no items.")
    title = (item.findtext("title") or "").strip()
    link = (item.findtext("link") or "").strip()
    summary = text_of(item.findtext("description") or "")
    print(f"{title}\n{link}\n\n{summary}")
    set_output("title", title)
    set_output("link", link)
    set_output("summary", summary[:3500])


def short(summary: str, lines: int = 14) -> str:
    out = summary.splitlines()
    return "\n".join(out[:lines]) + ("\n..." if len(out) > lines else "")


def main() -> None:
    action = sys.argv[1]
    if action == "read":
        return read()
    title, link, summary = os.environ["TITLE"], os.environ["LINK"], os.environ["SUMMARY"]
    if action == "slack":
        post(os.environ["WEBHOOK"], {"text": f"*{title}*\n{short(summary)}\n<{link}|Full details>"})
    elif action == "teams":
        post(os.environ["WEBHOOK"], {"type": "message", "attachments": [{
            "contentType": "application/vnd.microsoft.card.adaptive",
            "content": {"$schema": "http://adaptivecards.io/schemas/adaptive-card.json", "type": "AdaptiveCard", "version": "1.4",
                        "body": [{"type": "TextBlock", "text": title, "weight": "Bolder", "size": "Medium", "wrap": True},
                                 {"type": "TextBlock", "text": short(summary), "wrap": True}],
                        "actions": [{"type": "Action.OpenUrl", "title": "Full details", "url": link}]}}]})
    elif action == "issue":
        post(f"https://api.github.com/repos/{os.environ['REPO']}/issues",
             {"title": title, "body": f"{summary}\n\n[Full details]({link})"},
             {"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "Accept": "application/vnd.github+json"})
    print(f"Posted to {action}.")


if __name__ == "__main__":
    main()
