#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每天体检 11 个数字人文子站，把结果发到邮箱。

只依赖标准库。由 .github/workflows/health-mail.yml 调用。

用法：
    python3 scripts/health-mail.py                 # 正常体检并发信
    python3 scripts/health-mail.py --dry-run       # 只打印，不发信
    python3 scripts/health-mail.py --fail "原因"   # 发失败告警
    python3 scripts/health-mail.py --only yuanmingyuan,yigezi
    python3 scripts/health-mail.py --timeout 40

环境变量：
    GITHUB_TOKEN / GITHUB_REPOSITORY / MAIL_USER / MAIL_PASS / MAIL_TO
"""

import concurrent.futures as futures
import json
import os
import re
import smtplib
import ssl
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from email.header import Header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr, formatdate
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORTAL = "https://digital-humanities-5mp.pages.dev/"
HOST = "ivan666jjj.github.io"
OWNER = "Ivan666jjj"
CST = timezone(timedelta(hours=8))
API = "https://api.github.com"
UA = "Mozilla/5.0 (compatible; digital-humanities-health/1.0)"

SLOW_SECONDS = 10.0       # 超过这个时长标黄
HEAVY_BYTES = 1_500_000   # 首页超过这个体积提示偏重
TINY_BYTES = 3_000        # 小于这个体积疑似空页
FAILED_RUN_DAYS = 7

# 额外要看的站（总站没挂链接，但属于同一套项目）
EXTRA_SITES = ["https://ivan666jjj.github.io/shijing-guyin-audio/"]

# slug -> 中文名，取不到时用 slug 本身
NAMES = {
    "digital-humanities": "总站",
    "jiandu-han": "秦汉简牍·汉简卷",
    "mingqing-women-authors": "明清女性著作数据库",
    "shijing-guyin": "诗经古音",
    "shijing-guyin-audio": "诗经古音·朗读音频",
    "xiaohuan-playground": "创意游乐场",
    "yigezi": "一个字的一生",
    "yigezi-life": "一个字的一生",
    "ymy-restoration": "圆明园数字复原",
    "open-ai-film": "开放 AI 电影",
    "yuanmingyuan-restoration": "圆明园数字复原",
    "zhuanshu-tools": "篆书工具集",
    "zhuanshu-tools/古文字表情包": "古文字表情包",
    "zijian": "字鉴",
    "xiaozhuan-ime": "小篆输入法",
    "ziyuanjing": "字源镜",
    "guji-tools": "古籍 OCR 工具集",
    "shuowen-glyph-benchmark": "字形表义性 Benchmark",
    "classical-chinese-skills": "古籍处理技能集",
}


def fetch(url, timeout, limit=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read(limit) if limit else r.read()
        return r.status, r.headers, body


def discover(timeout):
    """站点清单以总站首页为准，抓不到就用仓库里的 index.html。"""
    html, source = "", "本地"
    try:
        _, _, body = fetch(PORTAL, timeout, limit=400_000)
        html = body.decode("utf-8", "replace")
        source = "线上"
    except (urllib.error.URLError, urllib.error.HTTPError, OSError):
        local = ROOT / "index.html"
        if local.exists():
            html = local.read_text(encoding="utf-8", errors="replace")
        else:
            return [], [], "总站与本地副本都取不到"

    pages, repos = [], []
    for href in re.findall(r'href="([^"]+)"', html):
        if is_project_url(href) and href not in pages:
            pages.append(href)
    for m in re.findall(rf'https://github\.com/{OWNER}/([A-Za-z0-9_.-]+)', html):
        if m not in repos:
            repos.append(m)
    for u in EXTRA_SITES:
        if u not in pages:
            pages.append(u)

    for u in pages:
        s = repo_for_url(u)
        if s and s not in repos:
            repos.append(s)
    return pages, repos, source


PAGES_TO_REPO = {
    "digital-humanities-5mp": "digital-humanities",
    "yigezi-life": "yigezi",
    "ymy-restoration": "yuanmingyuan-restoration",
}
OWN_HOSTS = {"ivan666jjj.github.io", "han-dh.github.io"}


def is_project_url(url):
    host = (urllib.parse.urlparse(url).hostname or "").lower()
    return host in OWN_HOSTS or host.endswith(".pages.dev")


def repo_for_url(url):
    p = urllib.parse.urlparse(url)
    host = (p.hostname or "").lower()
    if host.endswith(".pages.dev"):
        sub = host[: -len(".pages.dev")]
        return PAGES_TO_REPO.get(sub, sub)
    parts = [x for x in p.path.strip("/").split("/") if x]
    return parts[0] if parts else None


def site_slug(url):
    p = urllib.parse.urlparse(url)
    host = (p.hostname or "").lower()
    path = urllib.parse.unquote(p.path.strip("/"))
    if path.endswith(".html"):
        path = path[:-5]
    if host.endswith(".pages.dev"):
        sub = host[: -len(".pages.dev")]
        if sub == "digital-humanities-5mp":
            sub = "digital-humanities"
        return sub + ("/" + path if path else "")
    if host.endswith(".github.io"):
        return path or "digital-humanities"
    parts = [x for x in path.split("/") if x]
    return parts[0] if parts else "unknown"


def check_site(url, timeout):
    t0 = time.time()
    out = {"url": url, "slug": site_slug(url), "status": None, "elapsed": None,
           "size": None, "title": "", "assets_ok": None, "problem": ""}
    try:
        status, headers, body = fetch(url, timeout, limit=400_000)
        out["status"] = status
        out["elapsed"] = round(time.time() - t0, 2)
        cl = headers.get("Content-Length")
        out["size"] = int(cl) if cl and cl.isdigit() else len(body)
        text = body.decode("utf-8", "replace")
        m = re.search(r"<title[^>]*>(.*?)</title>", text, re.S | re.I)
        out["title"] = re.sub(r"\s+", " ", m.group(1)).strip() if m else ""

        if status != 200:
            out["problem"] = f"HTTP {status}"
        elif not out["title"]:
            out["problem"] = "页面没有 title，疑似空页"
        elif out["size"] < TINY_BYTES and not out["title"]:
            out["problem"] = f"页面只有 {out['size']} 字节，疑似空页"

        # 抽检首页引用的前两个静态资源
        assets = []
        for ref in re.findall(r'(?:src|href)="([^"]+\.(?:js|css|webp|png|jpg|jpeg|svg|woff2?))"', text):
            if ref.startswith(("http://", "https://", "//")):
                full = "https:" + ref if ref.startswith("//") else ref
                if not is_project_url(full):
                    continue
            else:
                full = urllib.parse.urljoin(url, ref)
            if full not in assets:
                assets.append(full)
            if len(assets) >= 2:
                break
        if assets:
            bad = []
            for a in assets:
                try:
                    req = urllib.request.Request(a, headers={"User-Agent": UA}, method="HEAD")
                    with urllib.request.urlopen(req, timeout=timeout) as r:
                        if r.status >= 400:
                            bad.append(f"{a.split('/')[-1]} {r.status}")
                except Exception:
                    bad.append(f"{a.split('/')[-1]} 取不到")
            out["assets_ok"] = not bad
            if bad and not out["problem"]:
                out["problem"] = "资源缺失：" + "；".join(bad)
    except urllib.error.HTTPError as e:
        out["status"] = e.code
        out["elapsed"] = round(time.time() - t0, 2)
        out["problem"] = f"HTTP {e.code}"
    except Exception as e:  # 超时、DNS、连接重置
        out["elapsed"] = round(time.time() - t0, 2)
        out["problem"] = type(e).__name__ + "：" + str(e)[:60]
    return out


def gh(path, token):
    req = urllib.request.Request(f"{API}{path}", headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": UA,
    })
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def gh_write(path, token, payload):
    req = urllib.request.Request(
        f"{API}{path}", data=json.dumps(payload).encode("utf-8"), method="PATCH",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": UA,
            "Content-Type": "application/json",
        })
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def state_done(repo, token, issue_no):
    """今天是否已经成功发送过。读不出来就当没发，宁可重发也不漏。"""
    if not issue_no or not token:
        return False
    try:
        j = gh(f"/repos/{repo}/issues/{issue_no}", token)
        first = ((j.get("body") or "").strip().split("\n") or [""])[0].strip()
        return first == datetime.now(CST).strftime("%Y-%m-%d")
    except Exception as exc:
        print(f"warn: state read failed: {exc}", file=sys.stderr)
        return False


def state_mark(repo, token, issue_no, now):
    if not issue_no or not token:
        return
    try:
        gh_write(f"/repos/{repo}/issues/{issue_no}", token,
                 {"body": f"{now:%Y-%m-%d}\n\n最后发送：{now:%Y-%m-%d %H:%M} 北京时间"})
    except Exception as exc:
        print(f"warn: state write failed: {exc}", file=sys.stderr)


def broken_pipelines(repos, token):
    """近 7 天的失败运行，分成两类：

    - failure / timed_out：真的跑了但失败了，要修
    - startup_failure：工作流根本没启动起来，通常是一处配置问题，与站点无关
    """
    hits, startups = [], []
    cutoff = datetime.now(timezone.utc) - timedelta(days=FAILED_RUN_DAYS)
    for repo in repos:
        try:
            runs = gh(f"/repos/{OWNER}/{repo}/actions/runs?per_page=30", token).get("workflow_runs", [])
        except Exception:
            continue
        bad, cold = [], []
        for r in runs:
            conc = r.get("conclusion")
            if conc not in ("failure", "timed_out", "startup_failure"):
                continue
            try:
                created = datetime.fromisoformat(r["created_at"].replace("Z", "+00:00"))
            except Exception:
                continue
            if created < cutoff:
                continue
            (cold if conc == "startup_failure" else bad).append(r)
        if bad:
            hits.append({"repo": repo, "count": len(bad), "latest": bad[0]})
        if cold:
            names = {}
            for r in cold:
                n = r.get("name") or "?"
                names[n] = names.get(n, 0) + 1
            startups.append({"repo": repo, "count": len(cold), "names": names,
                             "latest": cold[0]})
    return hits, startups


# ---------- 渲染 ----------

def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def human(n):
    if n is None:
        return "-"
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f} MB"
    if n >= 1000:
        return f"{n/1000:.0f} KB"
    return f"{n} B"


def render(results, pipelines, startups, now, source, repo_url):
    total = len(results)
    bad = [r for r in results if r["problem"]]
    ok = total - len(bad)
    slow = [r for r in results if not r["problem"] and (r["elapsed"] or 0) >= SLOW_SECONDS]
    heavy = [r for r in results if not r["problem"] and (r["size"] or 0) >= HEAVY_BYTES]

    accent = "#b3261e" if bad else "#1f6f43"
    head = f"{ok} / {total}" if not bad else f"{ok} / {total}"

    bad_block = ""
    if bad:
        rows = "".join(
            f'<tr><td style="padding:8px 10px;border-bottom:1px solid #f0d8d6;font-size:14px;color:#202124;">'
            f'<a href="{esc(r["url"])}" style="color:#8c1d18;text-decoration:none;">{esc(NAMES.get(r["slug"], r["slug"]))}</a></td>'
            f'<td style="padding:8px 10px;border-bottom:1px solid #f0d8d6;font-size:13px;color:#b3261e;">{esc(r["problem"])}</td></tr>'
            for r in bad
        )
        bad_block = f"""
  <div style="margin-top:22px;padding:14px 16px;background:#fce8e6;border-left:3px solid #b3261e;">
    <div style="font-size:15px;font-weight:600;color:#b3261e;margin-bottom:8px;">有 {len(bad)} 个站出问题了</div>
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;">{rows}</table>
  </div>"""

    pipe_block = ""
    if pipelines:
        items = "".join(
            f'<li style="margin:4px 0;font-size:13px;color:#3c4043;">{esc(p["repo"])} · '
            f'{p["count"]} 次失败 · <a href="{esc(p["latest"].get("html_url",""))}" style="color:#8c1d18;">最新一次</a></li>'
            for p in pipelines
        )
        pipe_block = f"""
  <h2 style="font-size:15px;color:#b3261e;margin:26px 0 8px;">近 {FAILED_RUN_DAYS} 天有失败的流水线</h2>
  <ul style="margin:0;padding-left:18px;">{items}</ul>"""

    startup_block = ""
    if startups:
        items = " · ".join(
            f'{esc(s["repo"])}：' + "、".join(f"{esc(n)}×{c}" for n, c in s["names"].items())
            for s in startups
        )
        startup_block = f"""
  <div style="margin-top:18px;font-size:12px;color:#9aa0a6;line-height:1.7;">
    另有 {sum(s["count"] for s in startups)} 次 startup_failure（工作流没能启动，属配置问题，与站点无关）：{items}
  </div>"""

    rows = ""
    for r in sorted(results, key=lambda x: (x["problem"] == "", -(x["elapsed"] or 0))):
        dot = "#b3261e" if r["problem"] else "#1f6f43"
        t = f'{r["elapsed"]:.1f}s' if r["elapsed"] is not None else "-"
        tcolor = "#b3261e" if (r["elapsed"] or 0) >= SLOW_SECONDS else "#5f6368"
        rows += (
            f'<tr>'
            f'<td style="padding:7px 8px;border-bottom:1px solid #eee;">'
            f'<span style="display:inline-block;width:7px;height:7px;border-radius:50%;background:{dot};margin-right:7px;"></span>'
            f'<a href="{esc(r["url"])}" style="color:#202124;text-decoration:none;font-size:13px;">{esc(NAMES.get(r["slug"], r["slug"]))}</a></td>'
            f'<td style="padding:7px 8px;border-bottom:1px solid #eee;font-size:12px;color:{tcolor};text-align:right;white-space:nowrap;">{t}</td>'
            f'<td style="padding:7px 8px;border-bottom:1px solid #eee;font-size:12px;color:#80868b;text-align:right;white-space:nowrap;">{human(r["size"])}</td>'
            f'</tr>'
        )

    notes = []
    if slow:
        notes.append(f"{len(slow)} 个站响应超过 {SLOW_SECONDS:.0f} 秒：" + "、".join(NAMES.get(s["slug"], s["slug"]) for s in slow))
    if heavy:
        notes.append("首页体积偏大：" + "、".join(f'{NAMES.get(h["slug"], h["slug"])} {human(h["size"])}' for h in heavy))
    note_block = "".join(
        f'<div style="font-size:12px;color:#80868b;margin-top:6px;">· {esc(n)}</div>' for n in notes
    )

    return f"""<!DOCTYPE html>
<html><body style="margin:0;padding:0;background:#f5f3ef;">
<div style="max-width:640px;margin:0 auto;padding:28px 20px;font-family:-apple-system,'PingFang SC','Microsoft YaHei',sans-serif;background:#f5f3ef;">
  <div style="font-size:12px;letter-spacing:.14em;color:#8c1d18;">汉字 · 数字人文</div>
  <div style="font-size:22px;color:#1f1f1f;margin:6px 0 2px;font-weight:600;">{now.strftime('%Y年%m月%d日')} 站点体检</div>
  <div style="font-size:12px;color:#80868b;">{now.strftime('%H:%M')} 北京时间 · 清单取自总站首页（{esc(source)}）</div>

  <div style="margin-top:22px;padding:18px 20px;background:#fff;border:1px solid #e6e2da;">
    <div style="font-size:13px;color:#5f6368;">正常</div>
    <div style="font-size:30px;color:{accent};font-weight:600;line-height:1.25;">{head}<span style="font-size:16px;color:#80868b;font-weight:400;"> 个站</span></div>
    <div style="font-size:13px;color:#5f6368;margin-top:6px;">{'全部可访问' if not bad else '有待处理的异常'}</div>
  </div>
{bad_block}{pipe_block}{startup_block}
  <h2 style="font-size:15px;color:#3c4043;margin:26px 0 10px;">逐个状态</h2>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;">
    <tr>
      <td style="font-size:11px;color:#9aa0a6;padding:0 8px 6px;">站点</td>
      <td style="font-size:11px;color:#9aa0a6;padding:0 8px 6px;text-align:right;">响应</td>
      <td style="font-size:11px;color:#9aa0a6;padding:0 8px 6px;text-align:right;">首页</td>
    </tr>
    {rows}
  </table>
  {note_block}

  <div style="margin-top:28px;padding-top:14px;border-top:1px solid #e6e2da;font-size:12px;color:#80868b;line-height:1.7;">
    总站 <a href="{PORTAL}" style="color:#8c1d18;text-decoration:none;">{PORTAL}</a><br>
    收件箱里没有这封信，就是体检脚本自己挂了 · <a href="{repo_url}/actions" style="color:#8c1d18;text-decoration:none;">运行记录</a>
  </div>
</div>
</body></html>"""


def render_fail(reason, now, repo_url):
    return f"""<!DOCTYPE html>
<html><body style="margin:0;padding:0;background:#f5f3ef;">
<div style="max-width:640px;margin:0 auto;padding:28px 20px;font-family:-apple-system,'PingFang SC','Microsoft YaHei',sans-serif;">
  <div style="padding:18px 20px;background:#fce8e6;border-left:3px solid #b3261e;">
    <div style="font-size:18px;color:#b3261e;font-weight:600;">站点体检没跑完</div>
    <div style="font-size:13px;color:#3c4043;margin-top:8px;">{now.strftime('%Y-%m-%d %H:%M')} 北京时间</div>
    <pre style="margin:12px 0 0;padding:10px;background:#fff;font-size:12px;color:#3c4043;white-space:pre-wrap;word-break:break-all;">{esc(reason)}</pre>
  </div>
  <div style="margin-top:16px;font-size:13px;color:#5f6368;">
    看这次运行：<a href="{repo_url}/actions" style="color:#8c1d18;">{repo_url}/actions</a>
  </div>
</div>
</body></html>"""


def send(subject, html):
    user = os.environ["MAIL_USER"]
    pwd = os.environ["MAIL_PASS"]
    to = os.environ.get("MAIL_TO") or user
    msg = MIMEMultipart("alternative")
    msg["Subject"] = Header(subject, "utf-8")
    msg["From"] = formataddr(("站点体检", user))
    msg["To"] = to
    msg["Date"] = formatdate(localtime=True)
    msg.attach(MIMEText(html, "html", "utf-8"))
    with smtplib.SMTP_SSL("smtp.qq.com", 465, context=ssl.create_default_context(), timeout=30) as s:
        s.login(user, pwd)
        s.sendmail(user, [to], msg.as_string())
    return to


def main():
    argv = sys.argv
    dry = "--dry-run" in argv
    now = datetime.now(CST)
    repo = os.environ.get("GITHUB_REPOSITORY", f"{OWNER}/digital-humanities")
    repo_url = f"https://github.com/{repo}"
    timeout = 25.0
    if "--timeout" in argv:
        try:
            timeout = float(argv[argv.index("--timeout") + 1])
        except (IndexError, ValueError):
            pass

    if "--fail" in argv:
        i = argv.index("--fail")
        reason = argv[i + 1] if len(argv) > i + 1 else "unknown"
        html = render_fail(reason, now, repo_url)
        subject = f"[数字人文] 体检失败 {now:%m-%d}"
        if dry:
            print(html)
            return
        print("sent to", send(subject, html))
        return

    token = os.environ.get("GITHUB_TOKEN", "")
    state_issue = int(os.environ.get("STATE_ISSUE", "0") or 0)
    if not dry and state_done(repo, token, state_issue):
        print(f"already sent today, skip (issue #{state_issue})")
        return

    pages, repos, source = discover(timeout)
    if not pages:
        msg = f"总站首页取不到，站点清单为空（{source}）"
        if dry:
            print("DRY:", msg)
            return
        send(f"[数字人文] 体检失败 {now:%m-%d}", render_fail(msg, now, repo_url))
        return

    only = None
    if "--only" in argv:
        i = argv.index("--only")
        only = {s.strip() for s in argv[i + 1].split(",")} if len(argv) > i + 1 else None
        pages = [p for p in pages if site_slug(p) in only]

    with futures.ThreadPoolExecutor(4) as ex:
        results = list(ex.map(lambda u: check_site(u, timeout), pages))

    pipelines, startups = broken_pipelines(repos, token) if token else ([], [])

    html = render(results, pipelines, startups, now, source, repo_url)
    total = len(results)
    bad = sum(1 for r in results if r["problem"])
    subject = (f"[数字人文] {now:%m-%d} 体检｜{total - bad}/{total} 正常"
               + (f" · {bad} 个异常" if bad else " · 全部正常"))
    if dry:
        out = Path(tempfile.gettempdir()) / "health-mail-preview.html"
        out.write_text(html, encoding="utf-8")
        print("preview:", out)
        print(subject)
        for r in results:
            print(f'  {r["slug"]:30} {r["status"]} {r["elapsed"]}s {r["size"]} {r["problem"]}')
        print("pipelines:", [(p["repo"], p["count"]) for p in pipelines])
        print("startup_failure:", [(p["repo"], p["names"]) for p in startups])
        return
    print("sent to", send(subject, html))
    state_mark(repo, token, state_issue, now)


if __name__ == "__main__":
    main()
