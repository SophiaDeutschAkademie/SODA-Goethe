# erklaerung (Goethe-Zertifikat B2)

Modelltest별 해설 페이지(`Goethe B2 Modelltest N 해설.html`)의 원본입니다.

| 파일 | 내용 |
|---|---|
| `erkN_lesen.py` | Modelltest N의 Lesen 1–30 해설(근거 문장, 정답 이유, 함정, 어휘) |
| `erkN_hoeren.py` | Modelltest N의 Hören 1–30 해설, Schreiben(Teil 1·2), Sprechen(Teil 1·2) |
| `gemeinsam.py` | 모든 회차가 함께 쓰는 글: 함정 유형 여덟 가지, 쓰기 채점 기준, 말하기의 고정된 과제와 공통 요령·표현 |
| `FORMAT.md` | 해설 데이터 형식과 쓰는 규칙 |
| `pdf-texte.py` | 시험지 PDF의 Kommentar(20–21쪽), Hörtexte(22–24쪽), 말하기 과제(14–16쪽)를 `../data/mtN.json`에 넣습니다 |
| `build.py` | 위 데이터와 `../data/mtN.json`을 합쳐 HTML 한 파일을 만듭니다 |
| `check.py` | 해설 글 속 인용, 어조, 인용 해석의 반말, 키와 개수를 살펴보는 점검 도구 |
| `style.css` | 해설 페이지 스타일(Goethe A2·B1 해설과 같은 틀에 B2용 빈칸·표 추가) |

## 다시 만들기

앱 폴더(`goethe-b2/`)에서 실행합니다. Pretendard 원본(`PretendardVariable.ttf`, https://github.com/orioncactus/pretendard)이 필요합니다. 페이지에 쓰인 글자만 골라 파일 안에 넣습니다.

```
python3 -I digital-src/erklaerung/pdf-texte.py . 1 2 3 4 5 6 7        # PDF가 바뀌었을 때만(8회부터는 아래 설명)
for n in 1 2 3 4 5 6 7 8 9 10 11 12; do python3 -I digital-src/erklaerung/build.py . $n PretendardVariable.ttf "Goethe B2 Modelltest $n 해설.html" web; done
python3 -I digital-src/erklaerung/check.py .
python3 -I digital-src/build-index.py
(cd .. && python3 tools/add-sprechen-links.py && python3 tools/add-paper-submit.py goethe-b2)
```

- 마지막 인자 `web`은 저장소용입니다. 오른쪽 위에 「Modelltest N」(시험 페이지로 돌아가기) 버튼과 접속 집계 태그를 넣습니다. 빼면 학생에게 파일로 주는 오프라인판이 됩니다.
- `build.py`는 만들기 전에 해설의 정답을 `mtN.json`과 대조하고, Lesen·Hören 인용이 본문과 대본(`hoertexte`)에 그대로 있는지, Lesen 1·4 인용이 정답 글에서 왔는지, Hören 3 인용을 정답인 사람이 말했는지, 쓰기 Inhaltspunkt와 모범 답안 문단 수, 말하기 주제가 맞는지 확인합니다. 하나라도 다르면 멈춥니다.
- 문항 카드의 「함정 유형」은 `mtN.json`의 `kommentar`(시험지 20–21쪽)에서 가져옵니다.
- `pdf-texte.py`가 넣는 `hoertexte`, `kommentar`, `sprechen`은 해설만 씁니다. `build-digital.py`는 디지털 시험 화면에 이 세 칸을 넣지 않습니다.
- 8회부터는 `pdf-texte.py`를 그대로 다시 돌리지 않습니다. Hören 4 대본의 문단이 PDF의 단이 바뀌는 곳에서 하나로 합쳐집니다. 다시 돌렸으면 `hoertexte.t4.paragraphs`를 원고의 문단대로 나눕니다(8, 9, 10회 7문단, 11, 12회 8문단).
- `index.html`은 `build-index.py`가 만듭니다. 해설 파일(`Goethe B2 Modelltest N 해설.html`)이 앱 폴더에 있는 회차에만 Lösungsschlüssel 앞에 「해설」 버튼이 생깁니다.
