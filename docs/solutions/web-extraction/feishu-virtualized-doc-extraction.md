---
title: Extracting Text from Virtualized Web Documents (Feishu/Lark) via kimi-webbridge
date: 2026-07-23
category: web-extraction
module: browser-automation
problem_type: data-extraction
component: kimi-webbridge, feishu-docs, mhtml
severity: medium
applies_when:
  - "WebFetch is blocked or the target page requires the user's login session (e.g. Feishu/Lark wiki)"
  - "A web document uses virtualized scrolling so only viewport-near blocks exist in the DOM"
  - "Long evaluate() calls with setTimeout-based loops time out in background browser tabs"
tags: [kimi-webbridge, feishu, lark, virtual-scroll, web-extraction, mhtml, browser-automation]
---

# Extracting Text from Virtualized Web Documents (Feishu/Lark) via kimi-webbridge

## Context
Job-posting material may live in Feishu/Lark wiki pages that (a) WebFetch cannot reach (domain verification / auth walls) and (b) render with **virtualized scrolling** — only blocks near the viewport exist in the DOM, so a single `document.body.innerText` grab returns a fraction of the document. Naive fixes (scroll in a JS loop with `setTimeout` delays inside one `evaluate`) time out because **background browser tabs throttle timers** (1s+ or full pause), so the async evaluate never resolves before the daemon/client timeout.

## Guidance

### Reliable extraction recipe (verified on dptechnology.feishu.cn wiki)
1. **Health-check first**: `~/.kimi-webbridge/bin/kimi-webbridge status` → need `running: true` + `extension_connected: true`.
2. **Navigate** with a stable `session` name per task; `group_title` in the user's language.
3. **Snapshot** to get the outline panel's `@e` link refs — Feishu docs render an outline list of every heading.
4. **Per section: click the outline link → wait ~2s → evaluate a synchronous grab**:
   ```js
   (() => { const seen = new Map();
     document.querySelectorAll("[data-record-id]").forEach(b => {
       const t = b.innerText.trim();
       if (t) seen.set(b.getAttribute("data-record-id"), t);
     });
     return Array.from(seen.values()).join("\n"); })()
   ```
   `data-record-id` dedupes across grabs; outline-click navigation is far more reliable than `scrollBy` (the scrollable container selector is easy to get wrong, and scrolling past unmounts earlier blocks anyway).
5. **Stitch sections in order**; expect duplicated blocks between adjacent grabs (same `data-record-id` re-rendered) — dedupe by content.
6. Build request bodies with Python's `json.dumps` — hand-escaped JSON in shell heredocs breaks on JS quotes/newlines (`SyntaxError: Invalid or unexpected token`).

### Pitfalls
- **Never** put `setTimeout`/`sleep` loops inside one `evaluate` on a background tab — timer throttling will hang it. Use separate `evaluate` calls (network round-trip provides the delay) or outline clicks.
- `scrollBy` on `document.scrollingElement` often does nothing on Feishu; the real scroller is a nested container whose class changes. Prefer outline navigation.
- file:// URLs are blocked ("Cannot navigate to a file URL without local file access") — serve locally with `python -m http.server <port>` and use `http://127.0.0.1:<port>` instead.
- Element screenshots (`screenshot` with `selector`) capture scroll-triggered CSS reveal animations mid-flight — wait for the transition to finish or disable animations first, or you get a ghost/blank capture.
- Windows console: set `PYTHONIOENCODING=utf-8` before printing CJK, and note Windows Python resolves `/tmp/x` to `<cwd-drive>:\tmp\x`, not the Git Bash `/tmp`.

### MHTML alternative (when a saved page archive exists)
A `.mhtml` posting is multipart MIME — parse with Python's `email` module, take the first `text/html` part (decode with its declared charset), strip `<script>/<style>`, then regex-strip tags and `html.unescape`. Good when the archive is available; falls back to kimi-webbridge when only a live URL exists.

## Why This Matters
Without the virtual-scroll-aware recipe, extraction silently returns only the first screenful of a long doc — downstream artifacts (demo requirements, rubric details) get built on incomplete requirements. The outline-click + per-section grab pattern turns an unreliable scraping problem into a deterministic one.

## When to Apply
- Any Feishu/Lark/Notion-like doc extraction where WebFetch fails or content is session-gated
- Any SPA with virtualized lists (only rendered rows exist in DOM)
- Any time an `evaluate` call with async waits times out on a background tab

## Examples

### Section-by-section grab loop (bash + python)
```bash
# click outline ref, then grab rendered blocks
curl -s -X POST http://127.0.0.1:10086/command -H 'Content-Type: application/json' \
  -d '{"action":"click","args":{"selector":"@e15"},"session":"my-task"}'
sleep 2
python -c "
import json, urllib.request
js = '(() => { const s=new Map(); document.querySelectorAll(\"[data-record-id]\").forEach(b=>{const t=b.innerText.trim(); if(t) s.set(b.getAttribute(\"data-record-id\"),t);}); return Array.from(s.values()).join(\"\n\"); })()'
body = json.dumps({'action':'evaluate','args':{'code':js},'session':'my-task'}).encode()
req = urllib.request.Request('http://127.0.0.1:10086/command', data=body,
                             headers={'Content-Type':'application/json'})
print(json.load(urllib.request.urlopen(req, timeout=30))['data']['value'])
"
```

### MHTML → text
```python
import email, re, html as h
msg = email.message_from_bytes(open('posting.mhtml','rb').read())
doc = next(p.get_payload(decode=True).decode(p.get_content_charset() or 'utf-8', 'replace')
           for p in msg.walk() if p.get_content_type() == 'text/html')
doc = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', doc, flags=re.S|re.I)
text = h.unescape(re.sub(r'<[^>]+>', '\n', doc))
lines = [l.strip() for l in text.split('\n') if l.strip()]
```

## Related
- [memory/2026-07-23-dp-application-package.md](../../memory/2026-07-23-dp-application-package.md) — task where this recipe was developed
- `~/.claude/skills/kimi-webbridge/SKILL.md` — daemon API reference
