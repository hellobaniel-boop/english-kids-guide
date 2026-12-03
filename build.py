#!/usr/bin/env python3
"""유아 영어노출 웹앱 빌드: 12월_유아영어영상_데이터.json → index.html (데이터 인라인 주입)."""
import json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT.parent / "12월_유아영어영상_데이터.json"
data = json.loads(SRC.read_text(encoding="utf-8"))

STIM = {
    "low": ("low", "🟢 저자극", "화면이 천천히 넘어가요"),
    "medium": ("mid", "🟡 보통", "이야기가 있어요"),
    "fast": ("fast", "🔴 자극 높음", "재밌지만 금방 들떠요"),
    "medium-fast": ("midfast", "🟡~🔴 보통~높음", "템포가 빨라요"),
    "low-medium": ("lowmid", "🟢~🟡 저자극~보통", "잔잔한 편이에요"),
}

TABS = [
    {"id": "stage1", "label": "1단계", "emoji": "🌱",
     "desc": "첫 영어노출 · 24~36개월부터. 노래 3개 + 사람 1개면 충분해요.",
     "note": "하루 한 편, 2분이면 끄기 좋아요."},
    {"id": "stage2", "label": "2단계", "emoji": "🏡",
     "desc": "저자극·일상 회화 · 3~6세. 짧은 문장과 생활 장면으로 이어져요.",
     "note": "한 편 5~11분짜리부터 골라 보세요."},
    {"id": "stage3", "label": "3단계", "emoji": "🌳",
     "desc": "확장·스토리 · 5세부터, 8살 첫째까지. 파닉스·수·과학·리더스.",
     "note": "첫째와 함께 보는 칸이에요."},
    {"id": "bedtime", "label": "베드타임", "emoji": "🌙",
     "desc": "잘 때 트는 카드. 7분 안에 끝나고, 노래·효과음이 앞서지 않아요.",
     "note": "양치 → 7분 한 편 → 불 끄기."},
]

def vid_of(v):
    if v.get("vid"):
        return v["vid"]
    m = re.search(r"(?:v=|youtu\.be/|embed/)([\w-]{11})", v.get("url", "") or "")
    return m.group(1) if m else None

def norm_video(v, series_name):
    vid = vid_of(v)
    return {
        "vid": vid,
        "title": v.get("title", "").strip(),
        "dur": v.get("dur", ""),
        "views": format_views(v.get("views")),
        "embed": bool(v.get("embed", True)) and bool(vid),
        "seasonal": v.get("seasonal", ""),
        "note": v.get("note", ""),
        "bedtime": bool(v.get("bedtime")),
        "url": v.get("url") or (f"https://www.youtube.com/watch?v={vid}" if vid else ""),
    }

def format_views(x):
    if x in (None, ""):
        return ""
    s = str(x).strip()
    if re.fullmatch(r"\d{5,}", s):
        n = int(s)
        if n >= 100_000_000:
            return f"{n/100_000_000:.1f}".rstrip("0").rstrip(".") + "억"
        if n >= 10_000:
            return f"{round(n/10_000):,}만"
        return f"{n:,}"
    return s  # already 2.46B / 419M 등

def norm_series(s, tab):
    stim = s.get("stimulus") or ""
    if tab == "bedtime" and s.get("stimulation"):
        cls, label, hint = "low", s["stimulation"].strip(), "잠자리 전에 좋아요"
    else:
        cls, label, hint = STIM.get(stim, ("mid", "🟡 보통", "이야기가 있어요"))
    vids = [norm_video(v, s["name"]) for v in s.get("videos", [])]
    vids = [v for v in vids if v["vid"] or v["url"]]
    durs = [v["dur"] for v in vids if v["dur"]]
    return {
        "id": s["id"],
        "tab": tab,
        "name": s["name"],
        "nameKr": s.get("name_kr") or s.get("name_ko") or "",
        "topic": s.get("topic_tag") or "",
        "stim": cls,
        "stimLabel": label,
        "stimHint": hint,
        "age": s.get("age", ""),
        "why": s.get("why") or s.get("note") or "",
        "cautions": s.get("cautions", ""),
        "usage": s.get("usage_tag", ""),
        "note": s.get("note", "") if not s.get("why") else "",
        "channel": {
            "name": s.get("channel") or s.get("handle") or "",
            "url": s.get("channel_url") or (s.get("channel") if str(s.get("channel", "")).startswith("http") else ""),
            "alt": s.get("alt_channel_url", ""),
        },
        "external": s.get("external_link", ""),
        "embedAllowed": bool(s.get("embed", True)),
        "videos": vids,
        "_durs": durs,
    }

series = []
for tab in ["stage1", "stage2", "stage3", "bedtime"]:
    for s in data.get(tab, []):
        series.append(norm_series(s, tab))

# 보너스 채널(영상 없음) — 1단계 하단 '채널로 바로 가기'
channels = []
for s in data.get("bonus", []):
    channels.append({
        "name": s["name"], "why": s.get("why", ""), "age": s.get("age", ""),
        "url": s.get("channel_url", ""), "subs": s.get("subs", ""),
    })

ort = data["ort"]
ort_payload = {
    "channelName": ort["channel"]["name"],
    "channelUrl": ort["channel"]["url"],
    "ebookUrl": ort["ebook_library"]["url"],
    "ebookNote": ort["ebook_library"]["note"],
    "videos": [norm_video(v, "ORT") for v in ort["videos"] if v.get("vid")],
}

cross = []
for cid in data.get("bedtime_cross_refs", []):
    s = next((x for x in series if x["id"] == cid), None)
    if not s:
        continue
    bv = [v for v in s["videos"] if v["bedtime"]]
    if not bv:
        bv = sorted([v for v in s["videos"] if v["dur"]],
                    key=lambda v: sum(int(x) * m for x, m in zip(reversed(v["dur"].split(":")), (1, 60, 3600))))[:1]
    cross.append({"id": s["id"], "name": s["name"], "nameKr": s["nameKr"], "videos": bv})

payload = {
    "tabs": TABS,
    "series": series,
    "ort": ort_payload,
    "cross": cross,
    "channels": channels,
    "legend": data["meta"]["stimulus_scale"],
    "checkedAt": data["meta"]["checked_at"],
}

total_videos = sum(len(s["videos"]) for s in series)
embed_ok = sum(1 for s in series for v in s["videos"] if v["embed"])
link_only = total_videos - embed_ok + sum(1 for s in series if s["external"])
stats = {
    "series": sum(1 for s in series if s["videos"]),
    "seriesAll": len(series) + len(channels),
    "videos": total_videos,
    "embed": embed_ok,
    "linkOnly": link_only,
}

tpl = (ROOT / "_template.html").read_text(encoding="utf-8")
js = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html = tpl.replace("__DATA__", js).replace("__STATS__", json.dumps(stats, ensure_ascii=False))
assert "__DATA__" not in html and "__STATS__" not in html
out = ROOT / "index.html"
out.write_text(html, encoding="utf-8")
print("wrote", out, len(html), "bytes")
print("stats:", stats)
for t in TABS:
    ss = [s for s in series if s["tab"] == t["id"]]
    print(f'  {t["label"]}: {len(ss)} series / {sum(len(s["videos"]) for s in ss)} videos')
