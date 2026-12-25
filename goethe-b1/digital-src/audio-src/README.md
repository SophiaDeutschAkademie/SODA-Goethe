# audio-src

Goethe B1 듣기 음원(MP3)을 만드는 원본입니다. 완성된 MP3는 `SODA-Goethe-AUDIO` 저장소의 `goethe-b1/`에 있습니다. Modelltest 11–20을 이 스크립트로 만들었습니다(2026.12.25). 1–10회 음원은 앱 폴더에 있고 이 스크립트로 만든 것이 아닙니다.

| 파일 | 내용 |
|---|---|
| `besetzung.py`, `stimmen.json` | 배역: 회차와 역할마다 목소리 번호 / 쓴 목소리의 번호와 이름 |
| `segmente.py` | `mtN.json`의 대본에서 숫자를 글자로 풀어 읽을 글을 만듭니다. `segmente.json`과 `szenen.json`(장면 소개)을 채웁니다 |
| `segmente.json` | 녹음 123개: 이름, 목소리, 읽는 글, ElevenLabs 생성 번호(`gen`). 한 Teil에서 한 사람이 말하는 글은 모두 한 녹음에 들어 있습니다 |
| `holen.py` | 생성이 끝난 녹음을 `roh/`에 내려받고 생성 번호를 적습니다 |
| `messen.py`, `mit.py`, `mitlesen.c` | 무료 인식기로 받아써 대본과 비교하고, 문장과 글이 끝나는 때를 `messung.json`에 적습니다 |
| `luecken.py`, `horch.py` | 문장 가운데의 긴 쉼과 글자에 없는 소리를 찾습니다 / 의심스러운 곳을 다섯 번 다시 받아씁니다 |
| `klang.json`, `klangladen.py`, `hoerbild.py` | 배경음과 음악 49개의 생성 번호와 지시문 / 내려받기 / 소리 분류기로 무슨 소리인지 확인 |
| `klang.py` | 글마다 어떤 배경음과 신호음을 얼마나 작게 넣는지 |
| `bau.py` | 녹음을 자르고 붙여 회차마다 MP3 네 개를 만듭니다 |
| `pruef.py`, `nachhoeren.py` | 완성된 MP3를 대본과 비교하고 글마다 크기와 쉼을 잽니다 / 다르게 받아쓴 곳을 네 번 다시 받아씁니다 |
| `hoer.py`, `lautheit.py` | 위 스크립트가 함께 쓰는 함수 |

## 재생 순서 (공식 예시 음원에서 잰 값)

goethe.de의 Goethe-Zertifikat B1 예시 음원을 재서 그대로 맞췄습니다. 문항을 읽는 시간도 모두 음원 안에 있으므로 중간에 멈추지 않습니다.

| Teil | 순서 |
|---|---|
| 1 | 지시문 → 10초 → 「Sie hören …」 → 예 → 약 1초 → 「Sie hören jetzt den Text noch einmal.」 → 예 → 약 1초 → (「Text eins. Lesen Sie jetzt die Aufgaben …」 → 10초 → 「Sie hören …」 → 글 → 약 1초 → 「… noch einmal.」 → 글 → 약 1초) × 5 → 6초 → 마침 |
| 2 | 지시문 → 60초 → 장면 소개 → 글 한 번 → 6초 → 마침 |
| 3 | 지시문 → 60초 → 장면 소개 → 대화 한 번 → 6초 → 마침 |
| 4 | 지시문 → 60초 → 장면 소개 → 토론 → 3초 → 「Sie hören die Diskussion jetzt noch einmal.」 → 토론 → 5.5초 → 마침 |

1–10회는 Teil 1에서 다시 듣기 앞에 3초, 두 번째 재생 뒤에 8초를 쉽니다. 11회부터는 공식 음원처럼 바로 이어집니다.

## 배경음 (공식 예시 음원에 있는 곳에만)

| 글 | 공식 음원 | 여기 |
|---|---|---|
| 메일박스, 자동 응답기 | 전화 음질, 앞에 신호음이나 딸깍 소리, 주변 소리 없음 | 같음(신호음 세 가지) |
| 라디오 | 앞 2–2.5초 음악, 말 밑에는 26–31 dB 작게, 뒤 2–3초 음악 | 앞 2.2초, 말 밑 27 dB 작게, 뒤 약 2.5초 |
| 안내 방송 | 그 장소의 소리 1.5–2초 먼저, 말보다 24–26 dB 작게 | 1.8초 먼저, 25 dB 작게, 10곳은 징 소리 |
| Teil 2 | 장소 소리 약 2초 먼저, 28–34 dB 작게 | 31 dB 작게 |
| Teil 3 | 장소 소리 약 2초 먼저, 21–23 dB 작게 | 22 dB 작게, 말이 쉬는 곳에서 조금 크게 |
| Teil 4 | 시작과 끝에 신호 음악, 토론 밑에는 아무것도 없음 | 같음 |

알아들을 수 있는 말이 섞인 소리와 정답을 알려 주는 소리는 쓰지 않습니다. 무료 인식기로 모든 배경음에 낱말이 없는지 확인했고, 웅성거림이 말처럼 들린 세 개(빵집, 백화점, 천문관)는 겹쳐서 흐리게 했습니다.

| 회차 | 예 | 1 | 2 | 3 | 4 | 5 | Teil 2 | Teil 3 |
|---|---|---|---|---|---|---|---|---|
| 11 | 전화 | 쇼핑센터 + 징 | 전화 | 라디오 | 사무실 + 징 | 전화 | 방송국 로비 | 공원 |
| 12 | 전화 | 라디오 | 전화 | 지하철 안 | 전화 | 학교 복도 + 징 | 숲가 | 미용실 |
| 13 | 라디오 | 호텔 로비 + 징 | 전화 | 옥수수밭 | 전화 | 라디오 | 돛단배 | 빨래방 |
| 14 | 빙상장 | 전화 | 라디오 | 사무실 + 징 | 전화 | 바닷가 | 농장 | 헬스장 |
| 15 | 라디오 | 비행기 안 + 징 | 전화 | 라디오 | 전화 | 전망대 + 징 | 모형 철도 전시장 | 빵집 |
| 16 | 전화 안내 | 전화 | 천문관 | 라디오 | 퍼즐 대회장 | 전화 | 풍력 발전기 아래 | 전차 안 |
| 17 | 눈썰매장 | 전화 | 라디오 | 시내버스 안 | 라디오 | 전화 | 종 공방 | 비어가르텐 |
| 18 | 전화 | 라디오 | 전화 | 백화점 + 징 | 라디오 | 전화 | 물레방아 | 정원 |
| 19 | 라디오 | 열차 안 + 징 | 전화 | 라디오 | 공연장 객석 | 전화 | 산 위 바람 | 정류장 |
| 20 | 라디오 | 기술 박물관 + 징 | 전화 | 라디오 | 서 있는 이층 버스 | 전화 | 헬리콥터 격납고 | 버스 안 |

## 목소리

모든 목소리는 `eleven_v4`이고, 회차마다 서로 다른 사람 12명, 모두 120개입니다. 다른 회차에는 같은 사람의 다른 말투가 나오기도 합니다(Irene, Lola, Petra PeFraVe, Danisch). 안내는 모든 회차에서 Clark입니다. 다음 회차에는 여기 있는 목소리를 다시 쓰지 않습니다. 실제 시험에 독일 · 오스트리아 · 스위스 말씨가 나오므로 14회 Teil 2(바이에른), 14회 Oberndorfer와 19회 예(오스트리아), 20회 글 1(스위스)은 일부러 가벼운 지방 말씨로 골랐습니다.

| 회차 | Teil 1 (예, 1–5) | Teil 2 | Teil 3 | Teil 4 |
|---|---|---|---|---|
| 11 | Jenny, Voiceover Station, Jan, Livia, Annett Voßbeck, Tobias | Jonas | Fenja: Ithaka · Mirko: Marcel | Moderatorin: Mary K.- klar und mitreißend · Köster: Jörn Stock · Vetter: Rebecca Green |
| 12 | Pauli, Hans‑Peter Lorenz, Dana, Stephan Wegner, Sina, Leonard Berger | Monika | Lüttke: Petra PeFraVe Pro · Kellermann: Grandpa | Moderator: Alexander · Schlüter: Nadine · Pohlmann: Frank |
| 13 | Martin Klöpcke, Mira, Julian, Rainer Speich, Laura, Leo | Sunny Sonja | Shirin: Lucy Fennek 1 · Linus: Lars | Moderatorin: Lea Brandt · Ferrari: Antje D · Eichhorn: Mats |
| 14 | Chris Beck, Lola, Franziska Lenz, Susi, Wilmes-Doku, Ina Incredible | Marc Philipp | Inken: Irene · Farid: Alexandro | Moderator: René – warm, trustworthy, calm & factual · Oberndorfer: Emilia Roth · Hillebrand: Sprecher Holger Koch |
| 15 | David, Alexander Stein, Daniela, Keno, Anny, Michael | Irene | Albayrak: Amira German · Lohmann: Lucius | Moderatorin: Annika · Haverland: Hans · Teichmann: Silke Silky |
| 16 | Sarah, Simon Petrus, Leon, Susanne K, Sophia, Hans | Maya | Karoline: Franzi aus Frankfurt · Marcel: Tobias | Moderator: Mark · Hauser: Petra PeFraVe · Klose: Oswald |
| 17 | Jones, Nellie, Clementine, PegAI, Marcus, Ikarus | Michael Kurzweil | Amelie: Nadine Convo · Hanno: Finn | Moderatorin: Johanna · Schlegel: Irene wise and confident · Trautmann: Jonas |
| 18 | Thomas, Klara, Oma's Nähkästchen, Frida, Peter Hartlapp, Christian | Aurora | Tessmer: Oma Elisabeth · Pape: Kornas-Danisch | Moderator: Leo · Scheffler: Lola · Kilic: Mailo |
| 19 | Alexandra, Hatti, Devin, Emily, Thomas Schendel, Mortimer | Tjark Hansen | Margot: Gabi · Elmar: M. Danisch | Moderatorin: Irene · Westphal: Mary Kai · Buschmann: Oscar Wolf |
| 20 | Nils Parler, Heidi factual (Standard German, Simona German calm social, Adrian, Moritz Wegner, Yvonne German female | Clara | Althaus: Eleonore · Schmitz: Steffen Hartmann | Moderator: Jonathan · Göbel: Lea · Harder: Mark |

## 정한 것

- 녹음마다 **한 번만** 생성합니다(`generations_count: 1`). 다시 만든 녹음은 없습니다. 19회 Margot은 처음 고른 목소리를 주인이 막아 두어서 다른 목소리로 한 번 만들었습니다(실패한 실행에는 크레딧이 들지 않음).
- 한 사람의 글을 `\n\n[pause] `로 이어 한 번에 읽히면 목소리가 일정하고 자르기도 쉽습니다. Teil 1 · 2 글은 앞에 `[slowly]`를 붙입니다.
- 크기: 글, 대사, 안내마다 완성된 MP3에서 −16.0 LUFS(차이 0.2 안), 최고점 −2 dBTP 아래.
- 빠르기: Teil 1 · 2는 1분에 255음절까지, Teil 3은 272음절까지, Teil 4는 290음절까지입니다. 문장 사이를 먼저 늘리고, 그래도 빠르면 최대 13 %까지만 느리게 합니다. 낱말 수로는 1분에 Teil 2 약 140, Teil 3 약 150, Teil 4 약 157개로 공식 음원(125–149, 141–159, 156–169)과 비슷합니다.
- 크레딧: 모두 약 80,400(목소리 약 78,600, 배경음과 음악 약 1,800). 글자당 0.5이지만 목소리 주인이 요금을 따로 정한 목소리는 2.5배입니다(Dana, Martin Klöpcke, Emilia Roth, Frida 등). `estimate_only`의 값이 실제로 빠져나가는 값입니다. 결과 화면의 `price`에는 이 추가 요금이 없습니다. 배경음은 1초에 약 1.7이고, `estimate_only`는 3–4배 크게 나옵니다.

녹음과 배경음 파일은 저장소에 올리지 않습니다. `segmente.json`과 `klang.json`의 번호로 ElevenLabs에서 다시 내려받을 수 있습니다(크레딧이 들지 않음). 목소리 flow는 `DGFMEqIpSvwNSXsXGSEh`, 배경음 flow는 `RtE4KyUKnBEqSjxo0atA`입니다.

## 새 회차 만들기

1. 이 폴더를 작업 폴더로 복사합니다. `besetzung.py`의 `B`에 회차와 배역을, `stimmen.json`에 새 목소리를 넣고 `segmente.py`의 회차 범위를 늘린 뒤 실행합니다. 새로 만들 글자 수가 나옵니다. 대본은 환경 변수 `SODA_GOETHE_B1`(`digital-src` 폴더)에서 읽습니다.
2. ElevenLabs에서 녹음마다 음성 노드(`eleven_v4`, `language_code: de`)를 만들고 `estimate_only`로 값을 본 뒤 한 번씩 실행합니다. 목소리를 바꾸면 `language_code`가 지워지므로 함께 보냅니다. 결과(`creative_get_flow_run_status`)를 파일로 저장합니다.
3. `holen.py <결과 파일>` → `messen.py` → `luecken.py` 순서로 실행하고, 다르게 읽은 곳은 `horch.py`로 다시 확인합니다.
4. `klang.py`의 `T1`, `T2`, `T3`에 장면을 넣습니다. 없는 소리만 새로 만들어 `klangladen.py`로 받습니다.
5. `bau.py N` → `pruef.py N`. 결과는 `fertig/`에 생깁니다. 회차마다 따로 실행합니다(메모리 8 GB에서는 두 회차를 함께 만들지 못함). 대본과 다르게 나온 곳은 `nachhoeren.py`로 다시 확인합니다.
6. MP3를 음원 저장소에 올리고 `../in-arbeit/README.md`의 순서를 따릅니다.

`ffmpeg`, `numpy`, `scipy`와 무료 인식기 sherpa-onnx가 필요합니다. 환경 변수 `SHERPA`에 프로그램 폴더, `SHERPA_MODELL`에 모델(`sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8`) 폴더, `MITLESEN`에 `mitlesen.c`로 만든 프로그램을 적습니다.
