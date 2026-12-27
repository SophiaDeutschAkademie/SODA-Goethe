# audio-src

Goethe B2 듣기 음원(MP3)을 만드는 원본입니다. 완성된 MP3는 `SODA-Goethe-AUDIO` 저장소의 `goethe-b2/`에 있습니다. Modelltest 8–12를 이 스크립트로 만들었습니다(2026.12.25). 8회는 2026.12.27에 대본의 문장을 쉽게 고치고 네 파일을 모두 다시 만들었습니다(아래 「8회를 고친 일」). 1–7회 음원도 같은 폴더에 있지만 이 스크립트로 만든 것이 아닙니다.

Goethe B1의 `goethe-b1/digital-src/audio-src/`와 같은 방식입니다. 다른 곳은 배역, 장면, 재생 순서입니다.

| 파일 | 내용 |
|---|---|
| `besetzung.py`, `stimmen.json` | 배역: 회차와 역할마다 목소리 번호의 앞부분 / 쓴 목소리의 번호와 이름 |
| `segmente.py` | `mtN.json`의 대본(`hoertexte`)에서 숫자를 글자로 풀어 읽을 글을 만들고 `segmente.json`을 채웁니다. 감정 표시(`[annoyed]` 등)는 `TON`에 있습니다 |
| `segmente.json` | 녹음 86개: 이름, 목소리, 읽는 글, ElevenLabs 노드(`node`)와 생성 번호(`gen`), 나중에 다시 만든 녹음은 `flow`도. 한 글에서 한 사람이 하는 말은 모두 한 녹음에 들어 있습니다. `A`는 다섯 회차가 함께 쓰는 안내입니다 |
| `holen.py` | 생성이 끝난 녹음을 `roh/`에 내려받고 생성 번호를 적습니다 |
| `messen.py`, `mit.py`, `mitlesen.c` | 무료 인식기로 받아써 대본과 비교하고, 문장과 대사가 끝나는 때를 `messung.json`에 적습니다 |
| `luecken.py`, `horch.py`, `zweit.py` | 문장 가운데의 긴 쉼과 글자에 없는 소리를 찾습니다 / 의심스러운 곳을 다섯 번 다시 받아씁니다 / 두 번째 인식기(Whisper turbo)로 확인합니다 |
| `abdruck.py`, `stimmab.c` | 목소리 지문으로 같은 사람인 목소리를 찾습니다(0.8부터 같은 사람) |
| `klang.json`, `klangladen.py`, `hoerbild.py` | 배경음과 음악의 생성 번호와 지시문 / 내려받기 / 소리 분류기로 무슨 소리인지 확인 |
| `klang.py` | 글마다 어떤 소리를 얼마나 작게 넣는지 |
| `bau.py` | 녹음을 자르고 붙여 회차마다 MP3 네 개를 만듭니다 |
| `pruef.py`, `nachhoeren.py`, `bild.py` | 완성된 MP3를 대본과 비교하고 재생 횟수, 읽는 시간, 크기를 확인합니다 / 다르게 받아쓴 곳을 두 인식기로 다시 확인합니다 / 소리 크기 그림 |
| `hoer.py`, `lautheit.py` | 위 스크립트가 함께 쓰는 함수 |

## 재생 순서

문항을 읽는 시간도 모두 음원 안에 있으므로 중간에 멈추지 않습니다. 공식 문제지의 듣기 대본과 1–7회 음원에 맞췄습니다.

| Teil | 듣는 횟수 | 순서 |
|---|---|---|
| 1 | 한 번 | 시험 안내 → 지시문 → 15초 → 「Beispiel.」 → 예 → 5초 → (「Text eins. Lesen Sie jetzt die Aufgaben …」 → 15초 → 글 → 6초) × 5 → 마침 |
| 2 | 두 번 | 지시문 → 90초 → 인터뷰 → 5초 → 「Sie hören den Text noch einmal.」 → 2초 → 인터뷰 → 6초 → 마침 |
| 3 | 한 번 | 지시문 → 60초 → 라디오 대화 → 6초 → 마침 |
| 4 | 두 번 | 지시문 → 90초 → 강연 → 5초 → 「… noch einmal.」 → 2초 → 강연 → 6초 → 시험 마침 안내(답안지에 옮기는 5분) |

## 배경음

공식 B2 예시 음원은 재지 못했습니다(goethe.de의 음원을 작업 환경에서 받을 수 없었음). 같은 기관의 B1 예시 음원에서 잰 값과 B2 1–7회 음원을 따랐습니다.

| 글 | 넣은 소리 |
|---|---|
| Teil 1 일상 대화 | 그 장소의 소리 1.8초 먼저, 말보다 22 dB 작게, 말이 쉬는 곳에서 조금 크게 |
| Teil 1 전화(8회 예) | 통화 연결음과 딸깍 소리, 한쪽 목소리만 전화 음질, 주변 소리 없음 |
| Teil 1 안내 방송, 공장 안내 | 장소 소리 25 dB 작게, 공항은 징 소리와 스피커 음질 |
| Teil 1 라디오와 팟캐스트 | 앞 2.3초와 뒤 약 2.5초 음악. 말 밑에는 아무것도 없음 |
| Teil 2 · 3 | 앞 약 3.3초와 뒤 약 4초 신호 음악. 말 밑에는 아무것도 없음 |
| Teil 4 | 조용한 강의실 소리 31 dB 작게. 박수 없음 |

| 회차 | 예 | 1 | 2 | 3 | 4 | 5 | Teil 4 |
|---|---|---|---|---|---|---|---|
| 8 | 전화 | 카페 | 라디오 | 사무실 | 라디오 | 공원 | 강의실 |
| 9 | 관광 안내소 | 부엌 | 과자 공장 | 사무실 탕비실 | 라디오 | 정원 | 도서관 강당 |
| 10 | 구두 수선점 | 부엌(오븐) | 공항 + 징 | 사무실 복도 | 라디오 | 길가 카페 | 강의실 |
| 11 | 꽃집 | 계단실 | 라디오 | 사무실 커피 자리 | 라디오 | 정류장 | 도서관 강당 |
| 12 | 복사 가게 | 열차 안 | 팟캐스트 | 호텔 로비 | 라디오 | 거실 | 강의실 |

Teil 2와 Teil 3의 신호 음악은 회차마다 다릅니다(`sig-8m` ~ `sig-12g`). 알아들을 수 있는 말이 섞인 소리와 정답을 알려 주는 소리는 쓰지 않습니다. 모든 배경음을 무료 인식기로 확인했고, 웅성거림이 있는 네 개(카페, 길가 카페, 공항, 관광 안내소)는 겹쳐서 흐리게 했습니다. 배경음을 바꾸거나 뺄 때는 `klang.py`만 고치고 `bau.py`를 다시 실행하면 됩니다. 크레딧은 들지 않습니다.

## 목소리

모든 목소리는 `eleven_v4`이고 회차마다 서로 다른 사람 17명입니다. 앞 회차와 다른 시리즈(telc, Goethe B1)에 쓴 목소리는 쓰지 않았습니다. 안내는 모든 회차에서 Jeanette입니다. 다음 회차에는 여기 있는 목소리를 다시 쓰지 않습니다.

| 회차 | Teil 1 (예, 1–5) | Teil 2 | Teil 3 | Teil 4 |
|---|---|---|---|---|
| 8 | Julia Phone Assistant, Sascha_Caller · Leonie, Stefan Natural · Toni · Julius, Scarlett · Henri, Marie · Anna, SedaDa | Nadine Narrative · Engel: Lorenz Beck | Chris · Dietrich: Tobi · Sommer: Tanja | Kiri_live |
| 9 | Silvia, Piero · Ela Urban, Hobbs · Romy · Trixi, Mark Smidt · Melissa, Holger · Luise, Jantosch | Stephan · Siebert: Natalie | Susanne K TV Ad · Franke: Alice · Seidler: Lennard Voss | Joshua Jones |
| 10 | Johanna Strict Tutor, Gottlob Harder · Sven Eifler, Lara · Mila Engaging · Kathy Calm, Andreas · Mrs. Sophie, Fiete Waterkant · Julia German Girl, Nora | Teresa X · Gerlach: Maria | Christian · Behnke: Irene velvety · Böhm: Sönke | Miriam |
| 11 | Marc Weber, Louisa v2 · Manuela, Lukas · Laura Werbung · Emilia, Firat · Florian, Bettina Bayrisch · Jonas, Daien | Clara Modern · Krause: Hans | Basti · Wenzel: Konrad Fichte · Scholz: Ella | Felix Brandt |
| 12 | Clara Influencer, Manuel · Kerstin, Otto · Ann-Christine · Thomas_02, Sandra · Katrin, Frank Mocro · Lara Sophie, Crivo | René · Bergmann: Helen Winter | Mila mittlere Tonlage · Stadler: Ramona Social Media · Hauser: Harvey | Viktoria |

이름이 달라도 같은 사람인 목소리: Trixi와 Mila Engaging, Fiete Waterkant와 Frank Mocro, Julia Phone Assistant와 Clara Modern, Lennard Voss와 Konrad Fichte(서로 다른 회차에 나옴), Mia VanWeert와 Teresa X. SedaDa, Maria, Manuel(오스트리아), Bettina(바이에른), Fiete와 Sönke(북독일)는 가벼운 지방 말씨입니다.

## 정한 것

- 녹음마다 **한 번만** 생성합니다(`generations_count: 1`). 다시 만든 것은 둘뿐입니다. 10회 예의 손님은 첫 목소리가 Teil 2 진행자와 같은 사람이어서, 12회 예의 직원은 너무 빨라서(1분 375음절) 목소리를 바꿨습니다. 처음 고른 목소리 다섯 개(Leni, Elke Collins, Carmen, Sandra Warm & friendly, Mats Winter)는 주인이 막아 두어서 다른 목소리로 만들었습니다(실패한 실행에는 크레딧이 들지 않음).
- 크기: 대사와 안내마다 완성된 MP3에서 −16.0 LUFS(차이 0.15 안), 최고점 −2 dBTP 아래, 128 kbit/s.
- 빠르기: 1분에 Teil 1 대화 275음절, 한 사람이 말하는 글 262음절, Teil 2 265음절, Teil 3 272음절, Teil 4 255음절까지입니다(1–7회의 위쪽 값). 문장 사이를 먼저 늘리고, 그래도 빠르면 최대 13 %까지만 느리게 합니다.
- 크레딧: 모두 약 35,700(목소리 약 35,000, 배경음과 음악 27개 약 730). B1에서 만든 배경음과 음악 12개는 크레딧 없이 다시 썼습니다. 목소리 주인이 요금을 따로 정한 목소리(Manuela, Aurel Rieger, Lucy, Elli, Bernadette, Eleonore Reflective)는 2.5배입니다.

녹음과 배경음 파일은 저장소에 올리지 않습니다. `segmente.json`과 `klang.json`의 번호로 ElevenLabs에서 다시 내려받을 수 있습니다(크레딧이 들지 않음). flow는 `FqmW5fWFExnMtVzFqqqB`이고, 8회에서 다시 만든 녹음 8개의 flow는 `NA5hBaKI7l9jVtOqWbIz`, B1에서 가져온 소리의 flow는 `RtE4KyUKnBEqSjxo0atA`입니다. `creative_get_generations`에 flow 번호와 생성 번호를 네 개씩 넣으면 내려받을 주소(`full_res_url`)가 나옵니다.

## 8회를 고친 일(2026.12.27)

8회 듣기 대본은 관계문과 부문장이 공식 B2 시험보다 훨씬 많았습니다. 문항, 정답, 근거가 되는 문장은 그대로 두고 문장만 나누거나 줄였습니다. 100문장에 있는 부문장 수는 Teil 2 79 → 43(공식 평균 36), Teil 3 63 → 30(30), Teil 4 107 → 72(65)입니다.

- 다시 녹음한 것은 대본이 바뀐 사람 여덟 명뿐입니다: `8p2-Sprecher`, `8p4-Schornsteinfegerin`, `8p5-Frau`, `8m-Engel`, `8g-Moderator`, `8g-Dietrich`, `8g-Sommer`, `8v`. 목소리는 전과 같습니다. 크레딧 4,947.
- 나머지 녹음과 배경음은 생성 번호로 다시 내려받아 그대로 썼습니다.
- 순서: `mt8.json` 고치기 → `segmente.py`(글이 바뀐 녹음은 `gen`이 지워짐) → 생성 → `messen.py` → `bau.py 8` → `pruef.py 8`.

## 새 회차 만들기

1. 이 폴더를 작업 폴더로 복사합니다. `besetzung.py`의 `B`에 회차와 배역을, `stimmen.json`에 새 목소리를 넣고 `segmente.py`를 실행합니다. 대본은 환경 변수 `SODA_GOETHE_B2`(`digital-src` 폴더)에서 읽습니다. 안내의 Teil 2 주제(문화 · 학문)는 `bau.py`의 `ablauf`에서 회차 번호로 고릅니다.
2. ElevenLabs에서 녹음마다 음성 노드(`eleven_v4`, `language_code: de`)를 만들고 `estimate_only`로 값을 본 뒤 한 번씩 실행합니다. 목소리를 바꾸면 `language_code`가 지워지므로 함께 보냅니다. 결과(`creative_get_flow_run_status`)를 파일로 저장합니다.
3. `holen.py <결과 파일>` → `messen.py` → `luecken.py` → `abdruck.py` 순서로 실행하고, 다르게 읽은 곳은 `horch.py`와 `zweit.py`로 다시 확인합니다.
4. `klang.py`의 `T1`, `SAAL`, `SIGNATUR`에 장면을 넣습니다. 없는 소리만 새로 만들어 `klangladen.py`로 받습니다.
5. `bau.py N` → `pruef.py N`. 결과는 `fertig/`에 생깁니다. 회차마다 따로 실행합니다. 대본과 다르게 나온 곳은 `nachhoeren.py`로 다시 확인합니다.
6. MP3를 음원 저장소에 올리고 `../in-arbeit/README.md`의 순서를 따릅니다.

`ffmpeg`, `numpy`, `scipy`와 무료 인식기 sherpa-onnx가 필요합니다. 환경 변수 `SHERPA`에 프로그램 폴더, `SHERPA_MODELL`에 `sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8` 폴더, `WHISPER`에 `sherpa-onnx-whisper-turbo` 폴더, `CED_MODELL`에 `sherpa-onnx-ced-mini-audio-tagging` 폴더, `MITLESEN`과 `STIMMAB`에 `mitlesen.c`와 `stimmab.c`로 만든 프로그램, `STIMMAB_MODELL`에 화자 인식 모델(WeSpeaker, `.onnx`)을 적습니다.
