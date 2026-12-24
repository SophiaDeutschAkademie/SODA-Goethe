# in-arbeit

음원을 기다리는 Modelltest입니다. 지금은 8–12회가 있습니다(2026.12.24에 올림). 목록 페이지의 두 목록에는 「작업 중」으로 보이고, 눌러도 열리지 않습니다.

| 파일 | 내용 |
|---|---|
| `Goethe B2 Modelltest N.pdf` | 문제지 24쪽(문제 16쪽, 정답·모범 답안·해설·듣기 대본 8쪽) |
| `mtN.json` | 디지털 시험 데이터. 형식은 `../SCHEMA.md`, `../validate.py` 통과. 해설용 `kommentar`, `hoertexte`, `sprechen`도 들어 있어 `../erklaerung/pdf-texte.py`를 다시 돌릴 필요가 없습니다 |

앱 폴더와 `data/`에 두지 않는 이유는 두 가지입니다. 7회 주소에서 번호만 바꿔 문제지를 여는 일을 막고, `build-digital.py`가 음원이 없는 회차에서 멈추지 않게 합니다.

목록의 「작업 중」 줄은 `../build-index.py`가 이 폴더의 `mtN.json`을 읽어 만듭니다. 목록을 다시 만들어도 줄이 사라지지 않습니다.

## 여는 방법 (음원이 준비된 N회)

1. 음원 `Goethe B2 Modelltest N.1.mp3` ~ `N.4.mp3`를 앱 폴더(`goethe-b2/`)에 넣습니다.
2. `git mv`로 PDF는 앱 폴더에, `mtN.json`은 `../data/`에 옮깁니다. 그러면 「작업 중」 줄이 링크로 바뀝니다.
3. 앱 폴더에서 `validate.py`, `build-digital.py`, `build-index.py`를 차례로 실행합니다. 글꼴에 없는 글자가 있다는 안내가 나오면 `make-font.py`를 먼저 실행합니다.
4. 저장소 루트에서 `python3 tools/add-sprechen-links.py`와 `python3 tools/add-paper-submit.py goethe-b2`를 실행합니다. 두 스크립트는 말하기 실전 연습(SODA-Lehrwerk `sprechen/`)의 `goethe-b2-N` 시험으로 가는 링크를 넣으므로, 그 시험을 먼저 올리고 `add-sprechen-links.py` 안의 `goethe-b2` 개수(지금 7)를 고칩니다.
5. 저장소 README와 SODA-Lehrwerk 목차의 개수를 고칩니다.

한 회의 음원은 약 40 MB입니다. 지금 저장소가 약 0.97 GB라서 음원을 모두 넣으면 GitHub Pages 한도(1 GB)를 넘습니다. 음원을 올리기 전에 자리를 먼저 정해야 합니다.
