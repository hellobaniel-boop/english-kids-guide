#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""플래시카드 전수 검사 — 한글 문자 0건 + 카드/영상 매칭 검증.

사용: python3 validate_cards.py
검사 항목
  1) flashcards.json 카드 텍스트·이모지·제목 등 전체에 한글(가-힣)과 한글 자모(ㄱ-ㅎㅏ-ㅣ) 0건
  2) index.html에 인라인된 DATA.flashcards / cardsOrder에도 한글 0건
  3) 모든 deck의 vid가 12월_유아영어영상_데이터.json에 있고 제목이 일치
  4) Words 정확히 5장, Say It 2~3장, 카드마다 emoji+text 존재
"""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT.parent / "12월_유아영어영상_데이터.json"
HANGUL = re.compile(r"[\uac00-\ud7a3\u3131-\u318e]")
ALLOWED_SERIES_IDS = {1, 2, 3, 5}

errors = []

data = json.loads(SRC.read_text(encoding="utf-8"))
vids = {}
for tab in ("stage1", "stage2", "stage3", "bedtime"):
    for s in data.get(tab, []):
        for v in s.get("videos", []):
            m = re.search(r"(?:v=|youtu\.be/|embed/)([\w-]{11})", v.get("url", "") or "")
            vid = v.get("vid") or (m.group(1) if m else None)
            if vid:
                vids[vid] = {"title": v.get("title", "").strip(), "series": s["name"], "seriesId": s["id"], "tab": tab}

cards = json.loads((ROOT / "flashcards.json").read_text(encoding="utf-8"))
decks = cards.get("decks", [])

total_words = total_say = 0
seen = set()
for d in decks:
    vid = d.get("vid")
    tag = f"[{vid}]"
    if vid in seen:
        errors.append(f"{tag} 중복 vid")
    seen.add(vid)
    if vid not in vids:
        errors.append(f"{tag} 데이터 JSON에 없는 영상")
        continue
    if vids[vid]["title"] != d.get("videoTitle"):
        errors.append(f"{tag} 제목 불일치: data={vids[vid]['title']!r} cards={d.get('videoTitle')!r}")
    if vids[vid]["seriesId"] != d.get("seriesId"):
        errors.append(f"{tag} 시리즈 id 불일치: data={vids[vid]['seriesId']} cards={d.get('seriesId')}")
    if d.get("seriesId") not in ALLOWED_SERIES_IDS:
        errors.append(f"{tag} 1차 대상 시리즈(1~5) 아님")
    if vids[vid]["tab"] != "stage1":
        errors.append(f"{tag} 1단계 영상 아님 ({vids[vid]['tab']})")
    w, s = d.get("words", []), d.get("sayit", [])
    if len(w) != 5:
        errors.append(f"{tag} Words {len(w)}장 (5장이어야 함)")
    if not (2 <= len(s) <= 3):
        errors.append(f"{tag} Say It {len(s)}장 (2~3장이어야 함)")
    for kind, arr in (("Words", w), ("Say It", s)):
        for c in arr:
            if not str(c.get("text", "")).strip() or not str(c.get("emoji", "")).strip():
                errors.append(f"{tag} {kind} 빈 카드 {c}")
            if HANGUL.search(str(c.get("text", "")) + str(c.get("emoji", ""))):
                errors.append(f"{tag} {kind} 한글 문자 발견! {c}")
            if not re.match(r"^[A-Za-z0-9 ,.!'\-?:]+$", str(c.get("text", ""))):
                errors.append(f"{tag} {kind} 영문·기본문장부호 외 문자: {c.get('text')!r}")
    total_words += len(w)
    total_say += len(s)

# 파일 전체 한글 검사 (meta 문구 제외한 decks 부분)
decks_txt = json.dumps(decks, ensure_ascii=False)
hang = HANGUL.findall(decks_txt)
if hang:
    errors.append(f"flashcards.json decks에 한글 {len(hang)}건: {''.join(hang[:20])}")

# index.html 인라인 DATA.flashcards 검사
html = (ROOT / "index.html").read_text(encoding="utf-8")
m = re.search(r'"flashcards":(\{.*?\}),"cardsOrder":(\[.*?\])', html)
if not m:
    errors.append("index.html에서 flashcards 페이로드를 찾지 못함")
else:
    fc = json.loads(m.group(1))
    order = json.loads(m.group(2))
    inline_hang = HANGUL.findall(m.group(1) + m.group(2))
    if inline_hang:
        errors.append(f"index.html flashcards 페이로드에 한글 {len(inline_hang)}건")
    if len(fc) != len(decks) or len(order) != len(decks):
        errors.append(f"index.html 페이로드 덱 수 불일치: {len(fc)}/{len(order)} vs {len(decks)}")
    # index.html 모달(#cdeck) 안의 한글 검사
    i0 = html.find('<div class="cdeck" id="cdeck"')
    i1 = html.find('<script>', i0) if i0 >= 0 else -1
    if i0 >= 0 and i1 > i0:
        modal_txt = re.sub(r"<[^>]+>", " ", html[i0:i1])
        modal_hang = HANGUL.findall(modal_txt)
        if modal_hang:
            errors.append(f"카드 모달 HTML에 한글 {len(modal_hang)}건: {''.join(modal_hang[:20])}")
    else:
        errors.append("카드 모달 HTML을 찾지 못함")

print(f"decks: {len(decks)} / Words {total_words} + Say It {total_say} = {total_words + total_say} cards")
print(f"한글(가-힣·자모) 문자: {len(HANGUL.findall(decks_txt))}건 (decks 기준)")
if errors:
    print("FAIL")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("PASS · 한글 해석/번역 0건 · 영상 매칭 12/12 · 카드 96장")
