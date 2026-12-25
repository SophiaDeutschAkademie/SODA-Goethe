# in-arbeit

여는 날을 기다리는 Modelltest입니다. 지금은 8–12회가 있습니다(2026.12.24에 올림). 목록 페이지의 두 목록에는 「작업 중」으로 보이고, 눌러도 열리지 않습니다. 8–12회의 음원은 2026.12.25에 만들어 `SODA-Goethe-AUDIO` 저장소의 `goethe-b2/`에 올렸습니다.

| 파일 | 내용 |
|---|---|
| `Goethe B2 Modelltest N.pdf` | 문제지 24쪽(문제 16쪽, 정답·모범 답안·해설·듣기 대본 8쪽) |
| `mtN.json` | 디지털 시험 데이터. 형식은 `../SCHEMA.md`, `../validate.py` 통과. 해설용 `kommentar`, `hoertexte`, `sprechen`도 들어 있어 `../erklaerung/pdf-texte.py`를 다시 돌릴 필요가 없습니다 |

앱 폴더와 `data/`에 두지 않는 이유는 두 가지입니다. 7회 주소에서 번호만 바꿔 문제지를 여는 일을 막고, `build-digital.py`가 음원이 없는 회차에서 멈추지 않게 합니다.

목록의 「작업 중」 줄은 `../build-index.py`가 이 폴더의 `mtN.json`을 읽어 만듭니다. 목록을 다시 만들어도 줄이 사라지지 않습니다.

## 여는 방법 (음원이 준비된 N회)

음원은 이 저장소에 넣지 않습니다. GitHub Pages 한도(1 GB) 때문에 8회부터는 `SODA-Goethe-AUDIO` 저장소의 `goethe-b2/`에 있습니다. 한 회의 음원은 약 29 MB입니다. 음원을 만드는 방법은 `../audio-src/README.md`에 있습니다.

1. `SODA-Goethe-AUDIO`를 이 저장소 옆에 내려받고(또는 환경 변수 `SODA_GOETHE_AUDIO`에 폴더를 적고) `goethe-b2/`에 `Goethe B2 Modelltest N.1.mp3` ~ `N.4.mp3`를 넣어 먼저 올립니다. 8–12회는 되어 있습니다.
2. 앱 폴더(`goethe-b2/`)에서 `python3 digital-src/open-test.py N`을 실행합니다. PDF와 `mtN.json`을 옮기고, 시험 화면과 목록 페이지를 다시 만들고, 제출하기와 검색용 태그까지 넣습니다. 음원 길이는 `../audio.json`에 적힙니다. 글꼴에 없는 글자가 있다는 안내가 나오면 `make-font.py`를 실행하고 `open-test.py`를 다시 실행합니다.
3. 말하기 실전 연습(SODA-Lehrwerk `sprechen/`)에 `goethe-b2-N` 시험이 있으면 저장소 루트의 `tools/add-sprechen-links.py`와 `tools/add-paper-submit.py`에서 `goethe-b2`의 마지막 회차(지금 7)를 고친 뒤 2번을 실행합니다. 없으면 그대로 둡니다. 그 회차에는 말하기 줄이 들어가지 않습니다.
4. 저장소 README, 시작 페이지(`../../../index.html`)와 SODA-Lehrwerk 목차의 개수를 고치고, SODA-Lehrwerk에 공지를 올립니다.
