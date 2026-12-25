# digital-src

디지털 시험 화면(`digital.html`)과 목록 페이지(`index.html`)의 원본입니다. 학생은 이 폴더를 쓰지 않습니다.

| 파일 | 내용 |
|---|---|
| `template.html` | 시험 화면 코드. 모든 Modelltest가 함께 씁니다 |
| `data/mtN.json` | Modelltest N의 지문, 문항, 정답, 쓰기 과제, 모범 답안, 목록 페이지용 `index` 블록. 형식은 `SCHEMA.md`. 해설용 `hoertexte`, `kommentar`, `sprechen`은 `erklaerung/pdf-texte.py`가 PDF에서 넣고, `build-digital.py`는 시험 화면에 넣지 않습니다 |
| `build-digital.py` | `data`와 `template.html`을 합쳐 이 앱 폴더의 `digital.html`을 만듭니다. 음원 주소와 길이는 `audiolib.py`에서 읽습니다 |
| `audiolib.py`, `audio.json` | 듣기 음원의 주소와 길이. MP3는 모든 회차가 `SODA-Goethe-AUDIO` 저장소의 `goethe-b2/`에 있고(1–7회는 2026.12.25에 옮김), 길이는 `audio.json`에 적혀 있습니다 |
| `audio-src/` | 8–12회 음원을 만든 배역, 읽는 글, 배경음 자료와 스크립트(`audio-src/README.md`) |
| `open-test.py` | 음원이 준비된 회차를 엽니다. 순서는 `in-arbeit/README.md` |
| `build-index.py` | `data`, PDF, 음원 길이로 이 앱 폴더의 `index.html`(표지·응시 방식·목록·시험별 페이지)을 만듭니다. 다시 만든 뒤에는 저장소 루트에서 `python3 tools/add-sprechen-links.py`, `python3 tools/add-paper-submit.py goethe-b2`를 한 번씩 실행합니다 |
| `guidelib.py` | 두 가이드 페이지가 함께 쓰는 헬퍼(표, 섹션, 페이지 틀)와 기본 CSS |
| `guide-data.json`, `build-guide.py` | 쓰기 시험 대비 가이드(`../schreiben-guide.html`)의 글과 모범 답안 20편, 이를 HTML로 만드는 스크립트. 모범 답안의 단어 수가 범위 안인지 빌드할 때 검사합니다 |
| `sprechen-data.json`, `build-sprechen.py` | 말하기 시험 대비 가이드(`../sprechen-guide.html`)의 글, Teil 1 발표 10편, Teil 2 토론 10편, 이를 HTML로 만드는 스크립트. 발표 단어 수를 빌드할 때 검사합니다 |
| `index-style.css` | `index.html`의 스타일 |
| `in-arbeit/` | 음원을 기다리는 Modelltest의 PDF와 `mtN.json`(지금은 없음). `build-index.py`가 목록에 「작업 중」으로만 넣고 열리지 않습니다. 여는 방법은 `in-arbeit/README.md` |
| `validate.py` | `data/mtN.json` 형식 검사 |
| `logo-small.png`, `logo-index.png` | 시험 화면, 목록 페이지의 로고 |
| `fonts/pretendard-soda.woff`, `fonts/pretendard-index.woff` | Pretendard 중 시험 화면, 목록 페이지에 쓰는 글자만 담은 파일(SIL OFL 1.1, `fonts/Pretendard-OFL.txt`) |
| `make-font.py` | 시험 화면에 새 한글 문구를 넣어 글자가 빠지면 Pretendard 원본에서 글꼴 파일을 다시 만듭니다 |
| `erklaerung/` | Modelltest별 해설 페이지(`../Goethe B2 Modelltest N 해설.html`) 원본(`erklaerung/README.md`, 형식은 `erklaerung/FORMAT.md`). 해설 파일이 있으면 `build-index.py`가 시험 페이지의 Lösungsschlüssel 앞에 「해설」 버튼을 넣습니다 |

## 다시 만들기

```
python3 digital-src/validate.py digital-src/data/mt*.json
python3 digital-src/build-digital.py
python3 digital-src/build-index.py
python3 digital-src/build-guide.py
python3 digital-src/build-sprechen.py
```

`ffprobe`(ffmpeg)가 필요합니다.

`python3 ...` 명령은 이 앱 폴더(`<앱 이름>/`)에서 실행합니다. 파일을 다시 만들 때마다 `../tools/soda-theme.py`가 Lehrwerk 공통 다크 모드 스위치를 자동으로 넣습니다.

## 새 Modelltest 추가

1. 이 앱 폴더에 `Goethe B2 Modelltest N.pdf`를 올립니다. 음원 `Goethe B2 Modelltest N.1.mp3` ~ `N.4.mp3`는 `SODA-Goethe-AUDIO` 저장소의 `goethe-b2/`에 올립니다(GitHub Pages 1 GB 한도).
2. `SCHEMA.md` 형식으로 `data/mtN.json`을 만들고 `validate.py`로 확인합니다. 정답은 PDF의 Lösungsschlüssel과 대조합니다.
3. `build-digital.py`, `build-index.py`를 차례로 실행합니다.
   음원이 아직 없으면 PDF와 `mtN.json`을 `in-arbeit/`에 두고 `build-index.py`만 실행합니다. 목록에 「작업 중」으로 나옵니다.
4. 해설을 만들 때는 `erklaerung/README.md`를 따릅니다(`pdf-texte.py` → `erkN_lesen.py`, `erkN_hoeren.py` → `build.py … web` → `build-index.py`).

시험 화면 주소는 `digital.html#N-lesen`, `digital.html#N-hoeren`, `digital.html#N-schreiben`입니다. 학생의 답과 결과는 학생 브라우저에만 저장됩니다.

PDF 쪽 번호(Lösungsschlüssel 17, Musterlösungen 18, Kommentar 20, Hörtexte 22 등)는 `build-digital.py`의 `PAGES`와 `build-index.py`의 `PDF_PAGES`에 있습니다. 쪽 구성이 다른 시험을 추가하면 이 값을 고칩니다.

## 새 회차의 문항과 음원

지문을 읽거나 듣지 않고는 답을 줄일 수 없게 합니다. 새 Modelltest를 만들 때 지키고, 이미 있는 회차는 그 문항을 다른 이유로 고칠 때 함께 맞춥니다(PDF의 문제 · Lösungsschlüssel · Kommentar, `mtN.json`, 해설).

- 정답 글자(a/b/c)는 무작위로 정합니다. 이웃한 두 문항의 정답 글자가 같아도 바꾸지 않습니다(세 쌍에 한 쌍쯤 같은 글자가 나옵니다). 글자를 고르게 돌리면 앞 문항의 답으로 다음 문항의 선지 하나를 지울 수 있습니다.
- 같은 Teil의 정답 배열이 다른 회차와 같으면 다시 정합니다.
- 가장 긴 선지가 정답이 되지 않게 합니다. 그렇다고 정답이 늘 가장 짧은 선지가 되지도 않게 합니다(가장 짧은 문항은 셋에 하나쯤).
- 틀린 선지는 지문에 나온 내용을 다르게 엮어 만듭니다. 상식으로 버릴 수 있는 말이나 nie, nur, alle 같은 극단적인 말만으로 틀리게 만들지 않습니다.
- Hören 문항은 대본에 근거가 나오는 순서로 번호를 붙입니다.
- Hören 음원의 쉼은 이미 있는 회차와 같게 넣습니다. Teil 1은 예시를 읽는 시간 15초, 글마다 앞에 15초(문항 읽기), 뒤에 5~10초(답 고르기)입니다. 번호 안내(„Text eins“, „Aufgabe eins“)가 제 글 바로 앞에 있는지, 독일어로 끝까지 읽었는지 확인합니다.
