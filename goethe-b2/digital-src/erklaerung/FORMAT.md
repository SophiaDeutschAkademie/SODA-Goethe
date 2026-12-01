# 해설 데이터 형식 — Goethe-Zertifikat B2 (erkN_lesen.py, erkN_hoeren.py)

Goethe B2 해설은 이 폴더의 `build.py`로 만듭니다. 틀과 쓰는 규칙은 Goethe A2·B1 해설(`../../../goethe-b1/digital-src/erklaerung/`)을 따르고, B2 시험 구성에 맞게 바꾼 점만 다릅니다. **Modelltest 1의 `erk1_lesen.py`, `erk1_hoeren.py`가 기준 예시입니다. 같은 변수, 같은 키, 같은 분량과 어조로 씁니다.**

## 근거 자료 (앱 폴더 `goethe-b2/`)

| 자료 | 위치 |
|---|---|
| 문제, 본문, 정답, 쓰기 과제와 모범 답안 | `digital-src/data/mtN.json` (`lesen`, `hoeren`, `schreiben`) |
| Hörtexte(듣기 대본) | `mtN.json`의 `hoertexte` (시험지 22–24쪽) |
| Kommentar(문항별 함정 유형과 설명, 교사용) | `mtN.json`의 `kommentar.lesen["1"…"30"]`, `kommentar.hoeren["1"…"30"]` (시험지 20–21쪽) |
| 말하기 과제(Teil 1 주제 네 개, Teil 2 토론 질문과 Stichpunkte) | `mtN.json`의 `sprechen` (시험지 14–16쪽) |
| 쓰기 모범 답안의 Inhaltspunkt 번호(여백의 회색 숫자), 좋은 B2 글의 조건, 흔한 실수 | 시험지 18쪽 |
| 말하기 모범 발표·질문·토론, 시험관이 보는 것 | 시험지 19쪽 |

`hoertexte`, `kommentar`, `sprechen`은 `pdf-texte.py`가 PDF에서 옮겨 넣습니다. 18쪽과 19쪽은 두 단이므로 나눠 읽습니다.

```
pdftotext -f 18 -l 18 -x 0 -y 0 -W 298 -H 842 -layout "Goethe B2 Modelltest N.pdf" -     # 왼쪽 단: 쓰기 Teil 1
pdftotext -f 18 -l 18 -x 297 -y 0 -W 298 -H 842 -layout "Goethe B2 Modelltest N.pdf" -   # 오른쪽 단: 쓰기 Teil 2
```

**정답은 mtN.json이 기준**이고 Kommentar와 어긋나면 보고합니다.

## erkN_lesen.py

```python
LESEN1 = {"intro": "포럼 주제와 네 사람 소개", "tip": "푸는 요령",                              # 1–9, 글쓴이 a–d
          "people": {"a": "그 사람의 생각 한두 줄", "b": …, "c": …, "d": …},
          "items": [{"no": "1", "ans": "d", "stko": "문항 번역", "basis": [["글 인용", "해석"]], "why": "정답 이유",
                     "trap": "다른 사람을 고르기 쉬운 이유(없으면 \"\")", "vocab": [["독일어", "한국어"], …2개]}, …]}
LESEN2 = {"intro": "기사 요약과 할 일", "tip": "…", "unused": "남는 두 문장과 그 이유",             # 10–15, 문장 a–h
          "items": [{"no": "10", "ans": "e", "stko": "넣는 문장 번역", "basis": [["빈칸 앞뒤 문장", "해석"]], "why": "…",
                     "trap": "(있을 때만)", "vocab": [… 2개]}, …]}
LESEN3 = {"intro": "기사 요약", "tip": "…",                                                    # 16–21, a/b/c
          "items": [{"no": "16", "ans": "a", "stko": "줄기 번역 …", "basis": [...], "why": "…",
                     "wrong": {"b": "오답 이유", "c": "오답 이유"}, "vocab": [… 3개]}, …]}
LESEN4 = {"intro": "질문과 할 일", "tip": "…", "unused": "남는 의견과 그 이유",                    # 22–27, 의견 a–h
          "items": [{"no": "22", "ans": "g", "stko": "제목 번역", "basis": [["의견 인용", "해석"]], "why": "…", "trap": "…"}, …]}
LESEN5 = {"intro": "문서 설명", "tip": "…", "unused": "남는 제목 네 개와 그 이유",                  # 28–30, 제목 a–h
          "items": [{"no": "28", "ans": "h", "stko": "제목 번역", "basis": [["조항 인용", "해석"]], "why": "…", "trap": "…"}, …]}
```

- 인용은 원문을 한 글자도 바꾸지 않고 잘라 옵니다(따옴표 „ “, 줄표 –, 숫자 표기 포함). 문장 일부만 잘라도 되지만 잘라 낸 부분은 원문과 똑같아야 합니다. 빌드가 확인합니다.
  - Lesen 1은 **한 사람의 글 안에서** 자르고, 정답인 사람의 글에서 가져온 인용이 하나 이상 있어야 합니다. `people`의 글자는 글쓴이 글자(a–d)와 같아야 합니다.
  - Lesen 2는 기사(제목, 리드, 문단)나 보기 문장에서 자릅니다. 보통 빈칸 앞 문장과 뒤 문장을 하나씩 인용합니다. `why`는 넣는 문장의 대명사·연결어(sie, dadurch, daher, Das …)가 앞 문장의 무엇을 받는지, 빈칸 뒤 문장이 넣는 문장의 무엇을 받는지 짚습니다.
  - Lesen 4는 한 의견 안에서 자르고, 정답 의견에서 가져온 인용이 있어야 합니다. Lesen 5는 그 조항 안에서 자릅니다.
- `stko`: Lesen 1은 문항(Wer …?)을, Lesen 2는 넣는 문장을, Lesen 4·5는 제목을, Lesen 3은 줄기를 번역하고 줄기에 …가 있으면 번역에도 …를 둡니다.
- `vocab`은 Lesen 1·2는 2개, Lesen 3은 3개입니다. 명사는 관사와 복수형(die Meldung, -en), 전치사 짝은 + Akk./+ Dat.
- `unused`는 쓰이지 않는 보기의 글자를 모두 말하고, 왜 고르기 쉬운지와 왜 맞지 않는지를 씁니다.
- 예시 문항(0번)은 해설하지 않습니다.
- 문항마다 Kommentar의 함정 유형(P 바꿔 말하기, W 단어 함정, A 기대와 결과, K 양보, I 추론, N 부정·제한, S 말하는 사람·출처, T 글의 짜임)이 자동으로 표시됩니다. 유형의 뜻은 `gemeinsam.py`의 `FALLEN`에 있습니다. Kommentar의 유형이 그 문항과 맞지 않으면 문항에 `"ft": "N"`처럼 적어 바로잡고, 그 사실을 보고합니다.

## erkN_hoeren.py

```python
HOEREN1 = {"intro": "다섯 글 소개", "tip": "…",                                                 # 1–10, 글마다 R/F 1개 + a/b/c 1개, 한 번
           "texts": [{"scene": "장터 인터뷰 · 제철 과일과 채소",
                      "items": [{"no": "1", "ans": "F", "stko": "문장 번역", "basis": [["대본 인용", "해석"]], "why": "…"},
                                {"no": "2", "ans": "c", "stko": "줄기 번역 …", "basis": [...], "why": "…",
                                 "wrong": {"a": "…", "b": "…"}}]}, … 5개]}
HOEREN2 = {"title": "인터뷰: …", "intro": "…", "tip": "…",                                     # 11–16, a/b/c, 두 번
           "items": [{"no": "11", "ans": "c", "stko": "…", "basis": [...], "why": "…", "wrong": {...}}, …]}
HOEREN3 = {"title": "라디오 대담: …", "intro": "…(세 사람 소개)", "tip": "…",                    # 17–22, 누가 말했는가(a/b/c), 한 번
           "items": [{"no": "17", "ans": "c", "stko": "문장 번역", "basis": [...], "why": "…",
                      "trap": "다른 사람을 고르기 쉬운 이유(없으면 \"\")"}, …]}
HOEREN4 = {"title": "강연: …", "intro": "…", "tip": "…",                                       # 23–30, a/b/c, 두 번
           "items": [{"no": "23", "ans": "b", "stko": "…", "basis": [...], "why": "…", "wrong": {...}}, …]}
SCHREIBEN = {"tasks": [
  {"title": "Forumsbeitrag: …", "situation": "상황 요약과 네 Inhaltspunkt",                                   # Teil 1
   "points": [["Inhaltspunkt(mtN.json 그대로)", "한국어", "쓸 수 있는 독일어 문장"], … 4개],
   "traps": ["자주 하는 실수(18쪽의 Typische Fehler 포함)", …], "model_ko": ["모범 답안 문단별 번역", …],
   "lp": ["", "", "1", "2", "3", "4", ""], "redemittel": [["독일어", "한국어"], …]},
  {"title": "Nachricht an …", "situation": "…(호칭, 끝인사, 모범 답안의 Inhaltspunkt 순서)",                 # Teil 2
   "points": [...], "traps": [...], "model_ko": [...], "lp": ["", "", "1", "2", "4", "3", "", ""], "redemittel": [...]}]}
SPRECHEN = {
  "t1": {"themen": [{"title": "주제 제목(시험지 그대로)", "ko": "한국어",
                     "points_ko": ["지시문 번역", … 3개(시험지 순서대로)],
                     "ideas": [["지시문마다 쓸 수 있는 독일어 예문", "한국어"], … 3개]}, … 4개(A Thema 1, A Thema 2, B Thema 1, B Thema 2)],
         "muster": "19쪽 모범 발표와 질문·답변 요약",
         "fragen": [["질문(독일어)", "A · Thema 1 · 한국어"], …]},
  "t2": {"frage": "토론 질문(시험지 그대로)", "ko": "한국어", "stich_ko": ["Stichpunkt 번역", … 4개],
         "points": ["이 회차에만 해당하는 요령(없으면 키를 빼도 됨)"],
         "pro": [["찬성 근거", "한국어"], … 3개], "contra": [["반대 근거", "한국어"], … 3개],
         "muster": "19쪽 모범 토론 요약"}}
```

- `stko`: R/F 문장과 Hören 3 문장은 문장 전체를, a/b/c 문항은 줄기만 번역하고 줄기에 …가 있으면 번역에도 …를 둡니다.
- Hören 인용은 `hoertexte`에서 그대로 자릅니다. 대화와 인터뷰는 **한 사람의 발화 하나 안에서** 자릅니다(두 사람의 말이 필요하면 `basis`를 두 개로). 화면에는 인용 앞에 말한 사람이 자동으로 붙습니다. Hören 4(강연)는 문단 안에서 자릅니다.
- Hören 3은 정답인 사람이 말한 인용이 하나 이상 있어야 합니다(빌드가 확인). 진행자(a)도 답이 됩니다.
- `tip`에 ‘문항 순서와 … 순서가 같다’, ‘…순서대로 나옵니다’라고 쓰면 `check.py`가 실제 인용 위치와 대조합니다. 순서가 어긋나는 회차(예: Modelltest 5의 Hören 3)는 어긋난다고 알려 줍니다.
- 쓰기: `points[k][0]`은 mtN.json의 Inhaltspunkt와 글자까지 같아야 합니다. `model_ko`와 `lp`는 모범 답안을 `\n\n`로 나눈 문단 수와 같은 개수입니다. `lp`에는 18쪽 여백의 Inhaltspunkt 번호를 문단마다 적고, 번호가 없는 문단(호칭, 도입, 마무리, 끝인사)은 `""`입니다. Teil 2는 대개 1, 2, 4, 3 순서이니 18쪽 오른쪽 단에서 꼭 확인합니다.
- 말하기: `themen`의 제목, `t2.frage`는 `sprechen`과 글자까지 같아야 합니다. `points_ko`와 `ideas`는 그 주제의 지시문 순서(주제마다 ‘장단점’과 ‘자세히’의 순서가 다름)를 따릅니다. 모범 발표가 다룬 방법과 다른 방법을 `ideas`에서 자세히 설명하면 학생이 쓸 수 있는 내용이 늘어납니다. 한국 학습자가 바로 쓸 수 있게 „In Korea …“ 예문을 하나쯤 넣습니다.
- 말하기의 고정된 과제(Teil 1 진행 순서, Teil 2 단계), 공통 요령·표현, 쓰기 채점 기준은 `gemeinsam.py`에 있고 모든 회차가 함께 씁니다. 회차 파일에는 그 시험에만 해당하는 내용을 씁니다. 모범 예시는 회차에 따라 du와 Sie가 다르므로, `muster`에 그 회차의 호칭을 적습니다.

## 쓰는 말

- 한국어 설명은 **합니다체**입니다. 반말과 ‘~다’ 체는 쓰지 않습니다(어휘 뜻풀이는 사전형 가능). 비유 없이 직접 설명합니다.
- 번역: 문항 문장(`stko`), 기사, 규정, 안내 방송, 자동 응답기 메시지, 강연, 격식 있는 편지는 합니다체. 포럼 글, 독자 의견, 인터뷰·대담 손님의 말, 친구·동료끼리의 대화는 해요체입니다. **du로 말하는 대화도 반말로 옮기지 않고 해요체로 옮깁니다**(`check.py`가 확인).
- 형제자매의 위아래를 알 수 없으면 ‘남자 형제’, ‘여자 형제’로 옮깁니다. Stock은 층수가 달라 헷갈리므로 독일어를 함께 적고 풀어 줍니다(dritter Stock = 한국식 4층, Erdgeschoss = 1층).
- 문법 용어는 한국어로(2격, 3격, 4격, 관계대명사, 접속법 2식, 분리동사, 부문장), 필요하면 괄호에 독일어.
- 한국어 안의 강조·뜻풀이 따옴표는 ‘…’(U+2018, U+2019). 독일어 인용은 „…“. `‚`(낮은 따옴표)는 쓰지 않습니다.
- `why`는 문항·보기의 어느 말이 본문·대본의 어느 말과 같거나 다른지 짚습니다(바꿔 말하기, 숫자, 부정, ‘A가 아니라 B’, nur/erst/kaum, 접속법 2식).
- 함정(`trap`, `wrong`)은 **왜 그 보기를 고르기 쉬운지와 왜 틀렸는지**를 원문 근거와 함께 씁니다. 해설 글의 „…“ 인용도 원문 그대로여야 합니다(`check.py`가 확인). Kommentar를 참고하되 그대로 옮기지 말고 학생에게 풀어서 설명합니다.
- 말하기·쓰기 예문에 ‘von Beruf’ 표현(„Was machst du von Beruf?“)은 쓰지 않습니다. 직업은 „Was machen Sie beruflich?“로 묻습니다.

## 확인

```
cd goethe-b2
python3 -I digital-src/erklaerung/build.py . N <PretendardVariable.ttf> /tmp/check.html
python3 -I digital-src/erklaerung/check.py . N
```

`build.py`는 정답, 인용, Lesen 1·4의 정답 글 인용, Hören 3의 말하는 사람, Inhaltspunkt, 모범 답안 문단 수, 말하기 주제를 검사하고 어긋나면 멈춥니다. `check.py`는 해설 글 속의 „…“ 인용이 원문에 있는지, 어조가 섞였는지, 인용 해석에 반말이 있는지, 키와 개수가 맞는지 살펴보고 의심스러운 곳을 알려 줍니다(사람이 읽고 판단합니다).
