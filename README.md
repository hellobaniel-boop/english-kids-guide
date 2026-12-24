# 🎬 @twoai_mom × 자극 적은 유아 영어영상 가이드

29개월 첫 영어노출부터 8살 스토리까지, 단계(1~3단계·베드타임)와 주제로 고른 유아 영어영상 239편(48개 시리즈)을
유튜브 공식 채널 링크로 모은 모바일 웹앱(PWA)입니다.

- 페이지: https://hellobaniel-boop.github.io/english-kids-guide/
- 구조: 큰 탭 5개(🗺️ 레벨 지도 / 1단계 / 2단계 / 3단계 / 베드타임) + 탭 안의 주제 칩 필터
- 🗺️ 레벨 지도(2026-12-20 추가): @whodadakmon 님 4단계 레벨 지도를 투아이맘용으로 다시 그린 인터랙티브 지도.
  칩을 탭하면 레벨·자극도·한 줄 팁과 함께 바로 재생할 공식 유튜브 에피소드가 열립니다. (지도 22선 + 우리 앱 추가 26선)
- 영상: YouTube oEmbed 200 확인분만 페이지 안에서 재생, 임베드 불가분은 '새 창에서 열기'
- 🎴 Cards(2026-12-25 1차): 1단계 인기 4시리즈 12편에 **통문자 플래시카드**를 붙였습니다.
  - 큰 그림(이모지) + 큰 영어 단어/짧은 표현만! **한글 해석·번역 0건**(`validate_cards.py`로 전수 검사).
  - 카드 탭 = `en-US` 북미 발음(Web Speech API, `rate 0.85`), `🔊 Listen`, `▶ 5s` 따라 말하기 타이머, `‹ ›` 이동, 마지막 카드 뒤 `⭐ Great job!` + `🔁 Watch Again`(영상 다시 열기) + `↻ Again`.
  - 여는 곳: 히어로 `🎴 Cards` 버튼 / 1단계 상단 `🎴 Cards` 스트립 / 카드 있는 영상 아래 `🎴 Cards` 바 / 딥링크 `?cards={vid}`(＋`&mode=sayit`).
  - 카드 데이터: `flashcards.json` (`vid`로 영상과 연결) · 검사: `python3 validate_cards.py`
  - TTS: `speechSynthesis.getVoices()`에서 `en-US`만 후보로 두고 `Google US English` → `Samantha`·`Ava`·`Allison`·`Aria`·`Jenny`·`Zira` 등 자연스러운 여성 음성 우선 선택. `voiceschanged` 대응, en-GB·en-AU 등 타 로케일 음성은 선택하지 않음(lang은 항상 `en-US`).
- 즐겨찾기(♥)·최근 본 영상: 브라우저 localStorage에만 저장 (서버 없음)

## 빌드

```bash
python3 build.py   # ../12월_유아영어영상_데이터.json + flashcards.json → index.html
python3 validate_cards.py   # 플래시카드 한글 0건·영상 매칭 전수 검사
```

`_template.html`의 `__DATA__` 자리에 검증된 JSON을 인라인으로 넣습니다. 데이터가 바뀌면 build.py만 다시 돌리면 됩니다.

## 데이터 출처

- 원본: `/workspace/12월_유아영어영상_데이터.json` (2026-12-22 갱신: 2단계에 JoJo & Gran Gran 1개 시리즈 8편 추가 · 2026-12-20 레벨 지도 9개 시리즈 45편 추가 + 전체 레벨·팁)
- 리스트: `/workspace/12월_유아영어영상_인기리스트.md`
- 레벨 지도 원본: 인스타그램 @whodadakmon 4단계 '영어 영상 레벨 지도' (2026-12-20 공유)
- 모든 영상·채널은 각 시리즈 공식 유튜브 채널의 공개 링크입니다.
