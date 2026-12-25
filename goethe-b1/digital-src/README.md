# digital-src

디지털 시험 화면(`digital.html`)의 원본입니다. 학생은 이 폴더를 쓰지 않습니다.

| 파일 | 내용 |
|---|---|
| `template.html` | 시험 화면 코드. 모든 Modelltest가 함께 씁니다 |
| `data/mtN.json` | Modelltest N의 지문, 문항, 정답, 쓰기 과제, 모범 답안. 형식은 `SCHEMA.md` |
| `build-digital.py` | `data`와 `template.html`을 합쳐 이 앱 폴더의 `digital.html`을 만듭니다. 음원 주소와 길이는 `audiolib.py`에서 읽습니다 |
| `audiolib.py`, `audio.json` | 듣기 음원의 주소와 길이. 1–10회 MP3는 이 앱 폴더에, 11회부터는 `SODA-Goethe-AUDIO` 저장소의 `goethe-b1/`에 있습니다 |
| `audio-src/` | 11회부터의 음원을 만드는 원본: 배역, 읽는 글, 배경음, 자르고 붙이는 스크립트, 재생 순서와 쉼(`audio-src/README.md`) |
| `open-test.py` | 음원이 준비된 Modelltest를 엽니다: 파일 옮기기, 두 목록, `#mN` · `#dN` 페이지, 번호 범위 |
| `guidelib.py` | 두 가이드 페이지가 함께 쓰는 헬퍼(표, 섹션, 페이지 틀)와 기본 CSS |
| `guide-data.json`, `build-guide.py` | 쓰기 시험 대비 가이드(`../schreiben-guide.html`)의 글과 모범 답안 30편, 이를 HTML로 만드는 스크립트. 모범 답안의 단어 수가 범위 안인지 빌드할 때 검사합니다 |
| `sprechen-data.json`, `build-sprechen.py` | 말하기 시험 대비 가이드(`../sprechen-guide.html`)의 글, Teil 1 대화 10편, Teil 2 발표 10편, Teil 3 문답 10편, 이를 HTML로 만드는 스크립트. 발표 단어 수를 빌드할 때 검사합니다 |
| `erklaerung/` | Modelltest별 해설 페이지 원본(`erklaerung/README.md`). 해설 파일이 있으면 `erklaerung/add-buttons.py`가 시험 페이지에 「해설」 버튼을 넣습니다 |
| `schreibuebung/` | Modelltest별 작문 연습 페이지 원본(`schreibuebung/README.md`): A2 답안을 주어진 B1 표현으로 고쳐 쓰는 연습. `schreibuebung/add-links.py`가 시험 페이지의 Schreiben 영역에 「작문 연습」 줄을 넣습니다 |
| `in-arbeit/` | 음원을 기다리는 Modelltest의 PDF와 `mtN.json`(지금은 없음). 목록에는 「작업 중」으로 보이고 열리지 않습니다. 여는 방법은 `in-arbeit/README.md` |
| `validate.py` | `data/mtN.json` 형식 검사 |
| `logo-small.png` | 시험 화면 왼쪽 위 로고 |
| `fonts/pretendard-soda.woff` | 시험 화면 글꼴 Pretendard 중 화면에 쓰는 글자만 담은 파일(SIL OFL 1.1, `fonts/Pretendard-OFL.txt`) |
| `make-font.py` | 화면에 새 한글 문구를 넣어 글자가 빠지면 Pretendard 원본에서 글꼴 파일을 다시 만듭니다 |

## 다시 만들기

```
python3 digital-src/validate.py digital-src/data/mt*.json
python3 digital-src/build-digital.py
python3 digital-src/build-guide.py
python3 digital-src/build-sprechen.py
```

`ffprobe`(ffmpeg)가 필요합니다.

`python3 ...` 명령은 이 앱 폴더(`<앱 이름>/`)에서 실행합니다. 파일을 다시 만들 때마다 `../tools/soda-theme.py`가 Lehrwerk 공통 다크 모드 스위치를 자동으로 넣습니다.

## 새 Modelltest 추가

1. 이 앱 폴더에 `Goethe B1 Modelltest N.pdf`를, `SODA-Goethe-AUDIO` 저장소의 `goethe-b1/`에 `Goethe B1 Modelltest N.1.mp3` ~ `N.4.mp3`를 올립니다. 음원 저장소를 이 저장소 옆에 내려받거나 환경 변수 `SODA_GOETHE_AUDIO`에 그 폴더를 적으면 길이가 `audio.json`에 적힙니다.
2. `SCHEMA.md` 형식으로 `data/mtN.json`을 만들고 `validate.py`로 확인합니다. 정답은 PDF의 Lösungsschlüssel과 대조합니다.
3. `build-digital.py`를 실행합니다.
4. `index.html`에 페이퍼 페이지(`#N`)와 디지털 페이지(`#dN`)를 기존 항목과 같은 형식으로 추가합니다. `open-test.py`의 `SEITEN`에 제목을 적고 `python3 digital-src/open-test.py N`을 실행하면 됩니다.

시험 화면 주소는 `digital.html#N-lesen`, `digital.html#N-hoeren`, `digital.html#N-schreiben`입니다. 학생의 답과 결과는 학생 브라우저에만 저장됩니다. 문항을 고쳐 정답 글자가 달라지면, 그 전에 푼 기록의 결과 화면에 안내 문장이 나옵니다(점수와 ✓/✗는 푼 날 저장한 것 그대로).

## 새 회차의 문항과 음원

지문을 읽거나 듣지 않고는 답을 줄일 수 없게 합니다. 새 Modelltest를 만들 때 지키고, 이미 있는 회차는 그 문항을 다른 이유로 고칠 때 함께 맞춥니다(PDF의 문제 · Lösungsschlüssel · Kommentar, `mtN.json`, 해설).

- 정답 글자(a/b/c)는 무작위로 정합니다. 이웃한 두 문항의 정답 글자가 같아도 바꾸지 않습니다(세 쌍에 한 쌍쯤 같은 글자가 나옵니다). 글자를 고르게 돌리면 앞 문항의 답으로 다음 문항의 선지 하나를 지울 수 있습니다.
- 같은 Teil의 정답 배열이 다른 회차와 같으면 다시 정합니다.
- 가장 긴 선지가 정답이 되지 않게 합니다. 그렇다고 정답이 늘 가장 짧은 선지가 되지도 않게 합니다(가장 짧은 문항은 셋에 하나쯤).
- 틀린 선지는 지문에 나온 내용을 다르게 엮어 만듭니다. 상식으로 버릴 수 있는 말이나 nie, nur, alle 같은 극단적인 말만으로 틀리게 만들지 않습니다.
- Hören 문항은 대본에 근거가 나오는 순서로 번호를 붙입니다(Teil 4도 같습니다).
- Hören 음원의 순서와 쉼은 11회부터 goethe.de의 공식 예시 음원에서 잰 값을 따릅니다(`audio-src/README.md`). Teil 1은 글 앞에 10초(문항 읽기)를 쉬고, 다시 듣기와 다음 번호 안내는 약 1초 뒤에 바로 이어집니다. 1–10회는 다시 듣기 앞에 3초, 두 번째 재생 뒤에 8초를 쉽니다. 번호 안내(„Text eins“, „Aufgabe eins“)가 제 글 바로 앞에 있는지, 독일어로 끝까지 읽었는지 확인합니다.
