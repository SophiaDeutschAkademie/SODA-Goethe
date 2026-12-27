# in-arbeit

음원을 기다리는 Modelltest를 두는 곳입니다. 지금은 비어 있습니다. 11–20회는 음원이 나와서 2026.12.25에 열었습니다. 여기 있는 회차는 목록 페이지의 두 목록에 「작업 중」으로 보이고, 눌러도 열리지 않습니다.

| 파일 | 내용 |
|---|---|
| `Goethe B1 Modelltest N.pdf` | 문제지 24쪽(문제 16쪽, 정답·모범 답안·해설·듣기 대본 8쪽) |
| `mtN.json` | 디지털 시험 데이터. 형식은 `../SCHEMA.md`, `../validate.py` 통과 |

앱 폴더와 `data/`에 두지 않는 이유는 두 가지입니다. 10회 주소에서 번호만 바꿔 문제지를 여는 일을 막고, `build-digital.py`가 음원이 없는 회차에서 멈추지 않게 합니다.

## 여는 방법 (음원이 준비된 N회)

음원은 이 저장소에 넣지 않습니다. GitHub Pages 한도(1 GB) 때문에 11회부터는 `SODA-Goethe-AUDIO` 저장소의 `goethe-b1/`에 있습니다. 한 회의 음원은 약 31 MB입니다. 음원을 만드는 방법은 `../audio-src/README.md`에 있습니다.

1. `SODA-Goethe-AUDIO`를 이 저장소 옆에 내려받고(또는 환경 변수 `SODA_GOETHE_AUDIO`에 폴더를 적고) `goethe-b1/`에 `Goethe B1 Modelltest N.1.mp3` ~ `N.4.mp3`를 넣어 먼저 올립니다.
2. `../open-test.py`의 `SEITEN`에 N회의 제목을 적습니다.
3. 앱 폴더에서 다음을 실행합니다. `open-test.py`가 PDF와 `mtN.json`을 옮기고, 두 목록의 「작업 중」 줄을 링크로 바꾸고, `#mN` · `#dN` 페이지와 번호 범위, 표지를 고칩니다. 음원 길이는 `../audio.json`에 적힙니다.

```
python3 digital-src/open-test.py N
python3 digital-src/validate.py digital-src/data/mt*.json
python3 digital-src/build-digital.py
python3 ../tools/seo.py
```

글꼴에 없는 글자가 있다는 안내가 나오면 `make-font.py`를 실행하고 `build-digital.py`를 다시 실행합니다. 「해설」 버튼과 「말하기 실전 연습」 줄은 넣지 않습니다. 말하기 실전 연습은 20회까지 있으므로(2026.12.27), 11~20회의 페이지를 다시 만들었으면 저장소 루트에서 `python3 tools/add-sprechen-links.py`를 실행하고 `data-sp`와 말하기 두 줄(다른 회차와 같은 자리)을 다시 넣습니다. 나중에 해설을 만들면 `../erklaerung/add-buttons.py`가 버튼을 넣습니다.

4. 저장소 README, 시작 페이지(`../../../index.html`)와 SODA-Lehrwerk 목차의 개수를 고치고, SODA-Lehrwerk에 공지를 올립니다.
