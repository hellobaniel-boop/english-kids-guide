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
    {"id": "map", "label": "레벨 지도", "emoji": "🗺️",
     "desc": "인기 영어영상 레벨 지도를 투아이맘용으로 다시 그렸어요. 칩을 탭하면 한 줄 팁과 바로 재생할 영상이 열려요.",
     "note": "위로 갈수록 단어가 어렵고, 오른쪽일수록 말이 빠르고 반복이 적어요."},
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
     "desc": "잘 때 트는 카드. 노래·효과음이 앞서지 않고, 끝에 캐릭터들이 자러 가요.",
     "note": "짧은 편 7분, 긴 편 22분. 양치 → 한 편 → 불 끄기."},
]

def vid_of(v):
    if v.get("vid"):
        return v["vid"]
    m = re.search(r"(?:v=|youtu\.be/|embed/)([\w-]{11})", v.get("url", "") or "")
    return m.group(1) if m else None

def norm_video(v, series_name):
    vid = vid_of(v)
    note = v.get("note", "")
    if re.fullmatch(r"\d{1,2}/\d{1,2} 추가", note.strip()) or "채널 소개" in note:
        note = ""
    return {
        "vid": vid,
        "title": v.get("title", "").strip(),
        "dur": v.get("dur", ""),
        "views": format_views(v.get("views")),
        "embed": bool(v.get("embed", True)) and bool(vid),
        "seasonal": v.get("seasonal", ""),
        "note": note,
        "bedtime": bool(v.get("bedtime")),
        "url": v.get("url") or (f"https://www.youtube.com/watch?v={vid}" if vid else ""),
    }

UNIT = {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}

def format_views(x):
    """조회수를 한국 단위(억/만)로 통일. 입력은 2460000000 또는 '2.46B' 둘 다."""
    if x in (None, ""):
        return ""
    s = str(x).strip().replace(",", "")
    m = re.fullmatch(r"([\d.]+)\s*([KMB])", s, re.I)
    if m:
        n = float(m.group(1)) * UNIT[m.group(2).upper()]
    elif re.fullmatch(r"\d+", s):
        n = int(s)
    else:
        return s
    if n >= 100_000_000:
        v = n / 100_000_000
        if v >= 100:
            return f"{v:.0f}억"
        if v >= 10:
            return (f"{v:.1f}" if abs(v - round(v)) > 0.05 else f"{v:.0f}").rstrip("0").rstrip(".") + "억"
        return f"{v:.1f}".rstrip("0").rstrip(".") + "억"
    if n >= 10_000:
        v = round(n / 10_000)
        return f"{v:,}만"
    return f"{int(round(n)):,}"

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
        "level": s.get("map_level", 0),
        "levelTip": s.get("level_tip", ""),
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
    "videos": [norm_video(v, "ORT") for v in ort["videos"] if v.get("vid") and "채널 소개" not in v.get("note", "")],
}

# 플래시카드(2026-12-25 1차) — 그림 + 영어 단어/표현만. 한글 해석·번역 0건.
cards_src = json.loads((ROOT / "flashcards.json").read_text(encoding="utf-8"))
HANGUL = re.compile(r"[\uac00-\ud7a3\u3131-\u318e]")

flashcards = {}
cards_order = []
for d in cards_src.get("decks", []):
    vid = d.get("vid")
    hit = next((v for s in series for v in s["videos"] if v["vid"] == vid), None)
    assert hit is not None, f"flashcards: 영상 데이터에 없는 vid {vid}"
    assert hit["title"] == d["videoTitle"], f"flashcards: 제목 불일치 {vid}: {hit['title']!r} != {d['videoTitle']!r}"
    words = d.get("words", [])
    sayit = d.get("sayit", [])
    assert len(words) == 5, f"flashcards: {vid} Words는 5개여야 함 (현재 {len(words)})"
    assert 2 <= len(sayit) <= 3, f"flashcards: {vid} Say It은 2~3개여야 함 (현재 {len(sayit)})"
    for c in words + sayit:
        assert c.get("text") and c.get("emoji"), f"flashcards: {vid} 빈 카드"
        assert not HANGUL.search(c["text"] + c["emoji"]), f"flashcards: 한글 문자 발견! {vid} {c}"
    assert not HANGUL.search(json.dumps(d, ensure_ascii=False)), f"flashcards: 한글 문자 발견! {vid}"
    assert vid not in flashcards, f"flashcards: 중복 vid {vid}"
    series_meta = next(s for s in series if any(v["vid"] == vid for v in s["videos"]))
    flashcards[vid] = {
        "vid": vid,
        "seriesId": series_meta["id"],
        "series": series_meta["name"],
        "videoTitle": hit["title"],
        "words": [{"text": c["text"], "emoji": c["emoji"]} for c in words],
        "sayit": [{"text": c["text"], "emoji": c["emoji"]} for c in sayit],
    }
    cards_order.append(vid)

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
    "levelMap": data.get("level_map"),
    "flashcards": flashcards,
    "cardsOrder": cards_order,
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
    "cardDecks": len(flashcards),
    "cards": sum(len(d["words"]) + len(d["sayit"]) for d in flashcards.values()),
}

tpl = (ROOT / "_template.html").read_text(encoding="utf-8")
js = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html = tpl.replace("__DATA__", js).replace("__STATS__", json.dumps(stats, ensure_ascii=False))
assert "__DATA__" not in html and "__STATS__" not in html
out = ROOT / "index.html"
out.write_text(html, encoding="utf-8")
print("wrote", out, len(html), "bytes")
print("stats:", stats)
print(f'flashcards: {len(flashcards)} decks / {stats["cards"]} cards · 한글 문자 0건 검증 통과')
for t in TABS:
    ss = [s for s in series if s["tab"] == t["id"]]
    print(f'  {t["label"]}: {len(ss)} series / {sum(len(s["videos"]) for s in ss)} videos')
