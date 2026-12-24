# digital-src

디지털 시험 화면(`digital.html`)과 목록 페이지(`index.html`)의 원본입니다. 학생은 이 폴더를 쓰지 않습니다.

| 파일 | 내용 |
|---|---|
| `template.html` | 시험 화면 코드. 모든 Modelltest가 함께 씁니다 |
| `data/mtN.json` | Modelltest N의 지문, 문항, 정답, 쓰기 과제, 모범 답안, 목록 페이지용 `index` 블록. 형식은 `SCHEMA.md` |
| `build-digital.py` | `data`와 `template.html`을 합쳐 이 앱 폴더의 `digital.html`을 만듭니다. 음원 길이는 이 폴더의 MP3에서 읽습니다 |
| `build-index.py` | `data`, PDF, MP3로 이 앱 폴더의 `index.html`(표지·응시 방식·목록·시험별 페이지)을 만듭니다 |
| `index-style.css` | `index.html`의 스타일 |
| `validate.py` | `data/mtN.json` 형식 검사. 이 폴더의 PDF가 있으면 정답 40개를 Lösungsschlüssel와 대조합니다 |
| `logo-small.png`, `logo-index.png` | 시험 화면, 목록 페이지의 로고 |
| `fonts/pretendard-soda.woff`, `fonts/pretendard-index.woff` | Pretendard 중 시험 화면, 목록 페이지에 쓰는 글자만 담은 파일(SIL OFL 1.1, `fonts/Pretendard-OFL.txt`) |
| `guidelib.py` | 두 가이드 페이지가 함께 쓰는 헬퍼(표, 섹션, 페이지 틀)와 기본 CSS |
| `guide-data.json`, `build-guide.py` | 쓰기 시험 대비 가이드(`../schreiben-guide.html`)의 글과 모범 답안 20편, 이를 HTML로 만드는 스크립트. 모범 답안의 단어 수(Anrede·본문·Gruß·이름 합계)를 세어 Teil 1 20~30, Teil 2 30~40을 벗어나면 멈춥니다 |
| `sprechen-data.json`, `build-sprechen.py` | 말하기 시험 대비 가이드(`../sprechen-guide.html`)의 글, Teil 2 이야기 10편, Teil 3 대화 10편, 이를 HTML로 만드는 스크립트. Teil 2 본문 단어 수(60~85)와, Teil 3 유형 A 대화의 합의 시간이 두 사람 일정표와 겹치지 않는지를 검사하고 어긋나면 멈춥니다 |
| `make-font.py` | 시험 화면에 새 한글 문구를 넣어 글자가 빠지면 Pretendard 원본에서 글꼴 파일을 다시 만듭니다 |
| `schreibuebung/` | Modelltest별 작문 연습 페이지 원본(`schreibuebung/README.md`): A1 답안을 주어진 A2 표현으로 고쳐 쓰는 연습. `schreibuebung/add-links.py`가 시험 페이지의 Schreiben 영역에 「작문 연습」 줄을 넣습니다(`build-index.py`를 다시 실행한 뒤에도 한 번 더 실행) |

그림은 `../img/`에 있습니다. Lesen Teil 1의 사진(`mtN-lesen-foto.jpg`), Lesen Teil 4의 광고 6장(`mtN-anzeige-a..f.png`), Hören Teil 2의 그림 a–i(`mtN-hoeren2-*.webp`), Hören Teil 3의 그림(`mtN-hoeren3-<문항><a|b|c>.webp`)입니다. 앞의 사진·광고는 PDF에서 잘라 낸 것이고, Hören Teil 2·3의 그림 120장은 SODA 삽화 그림체로 새로 만든 것입니다(Recraft 4.1 Flash로 생성, 시계·달력·가격표·식탁 그림은 코드로 직접 그림).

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

1. 이 앱 폴더에 `Goethe A2 Modelltest N.pdf`와 `Goethe A2 Modelltest N.1.mp3` ~ `N.4.mp3`를 올립니다.
2. PDF에서 사진, 광고, 그림을 잘라 `img/`에 넣습니다(파일 이름 규칙은 위).
3. `SCHEMA.md` 형식으로 `data/mtN.json`을 만들고 `validate.py`로 확인합니다. 정답은 PDF의 Lösungsschlüssel과 대조합니다.
4. `build-digital.py`, `build-index.py`를 차례로 실행합니다.

시험 화면 주소는 `digital.html#N-lesen`, `digital.html#N-hoeren`, `digital.html#N-schreiben`입니다. 학생의 답과 결과는 학생 브라우저에만 저장됩니다(키 접두어 `sodaGZA2.v1.`). 문항을 고쳐 정답 글자가 달라지면, 그 전에 푼 기록의 결과 화면에 안내 문장이 나옵니다(점수와 ✓/✗는 푼 날 저장한 것 그대로).

PDF 쪽 번호(Lösungsschlüssel 17, Musterlösungen 18, Musterdialoge 19, Kommentar 20, Hörtexte 22 등)는 `build-digital.py`의 `PAGES`와 `build-index.py`의 `PDF_PAGES`에 있습니다. 쪽 구성이 다른 시험을 추가하면 이 값을 고칩니다.

## 새 회차의 문항과 음원

지문을 읽거나 듣지 않고는 답을 줄일 수 없게 합니다. 새 Modelltest를 만들 때 지키고, 이미 있는 회차는 그 문항을 다른 이유로 고칠 때 함께 맞춥니다(PDF의 문제 · Lösungsschlüssel · Kommentar, `mtN.json`, 해설).

- 정답 글자(a/b/c)는 무작위로 정합니다. 이웃한 두 문항의 정답 글자가 같아도 바꾸지 않습니다(세 쌍에 한 쌍쯤 같은 글자가 나옵니다). 글자를 고르게 돌리면 앞 문항의 답으로 다음 문항의 선지 하나를 지울 수 있습니다.
- 같은 Teil의 정답 배열이 다른 회차와 같으면 다시 정합니다.
- 정답 선지만 늘 짧거나 늘 길지 않게 합니다. 정답이 가장 짧은 문항과 가장 긴 문항이 각각 셋에 하나쯤 되게 합니다.
- 틀린 선지는 지문에 나온 내용을 다르게 엮어 만듭니다. 상식으로 버릴 수 있는 말이나 nie, nur, alle 같은 극단적인 말만으로 틀리게 만들지 않습니다.
- Hören 문항은 대본에 근거가 나오는 순서로 번호를 붙입니다.
- Hören 음원의 쉼은 이미 있는 회차와 같게 넣습니다. Teil 1은 글 앞 10초(문항 읽기), 첫 번째와 두 번째 재생 사이 5초, 두 번째 재생 뒤 10초이고, Teil 3은 글 앞 10초, 글 뒤 10초입니다. 번호 안내(„Text eins“, „Aufgabe eins“)가 제 글 바로 앞에 있는지, 독일어로 끝까지 읽었는지 확인합니다.

## 시험 구성(A2)

| 모듈 | 시간 | 구성 | 점수 |
|---|---|---|---|
| Lesen | 30분 | Teil 1 신문 기사 1–5, Teil 2 안내판 6–10, Teil 3 이메일 11–15, Teil 4 광고 16–20(해당 없음 X 한 문항) | 20문항 × 1,25 = 25점 |
| Hören | 약 30분 | Teil 1 짧은 글 1–5(2회), Teil 2 그림 연결 6–10(1회), Teil 3 짧은 대화 11–15(1회), Teil 4 인터뷰 Ja/Nein 16–20(2회) | 20문항 × 1,25 = 25점 |
| Schreiben | 30분 | Aufgabe 1 SMS 20–30 Wörter(약 10분), Aufgabe 2 E-Mail 30–40 Wörter(약 20분) | 25점(선생님 채점) |
| Sprechen | 약 15분 | Teil 1 Fragen zur Person, Teil 2 Von sich erzählen, Teil 3 Gemeinsam etwas planen | 25점 |

합격은 전체 60점 이상(100점 만점)입니다.
