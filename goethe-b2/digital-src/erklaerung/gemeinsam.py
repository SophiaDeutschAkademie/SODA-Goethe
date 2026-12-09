# Goethe-Zertifikat B2 해설 — 모든 Modelltest가 함께 쓰는 글
# (함정 유형, 쓰기 채점 기준, 말하기의 고정된 과제와 요령)

# 시험지 20쪽 Kommentar의 함정 유형 여덟 가지. mtN.json의 kommentar.lesen / kommentar.hoeren 에 문항마다 글자가 붙어 있습니다.
FALLEN = [
    ("P", "바꿔 말하기", "Paraphrase", "정답은 본문이나 대본의 말을 그대로 쓰지 않고 다른 말로 바꿔서 나옵니다(übernachtet in der Küche → nachts in einem anderen Raum). 같은 단어가 아니라 같은 뜻을 찾아야 합니다."),
    ("W", "단어 함정", "Wortfalle", "본문이나 대본의 핵심 단어가 틀린 보기에 그대로 들어 있습니다. 단어가 같다고 고르면 틀립니다."),
    ("A", "기대와 결과", "Erwartung vs. Ergebnis", "man hatte erwartet, eigentlich wollten wir, am Anfang nur처럼 처음의 기대나 계획이 먼저 나오고, 실제 결과는 그 뒤에 나옵니다. 결과 쪽이 답입니다."),
    ("K", "양보", "Konzession", "zwar … aber, Das verstehe ich, trotzdem에서는 뒤쪽이 그 사람의 진짜 생각입니다."),
    ("I", "추론", "Implikation", "답이 글에 직접 쓰여 있지 않습니다. 주어진 내용에서 결론을 끌어내야 합니다(대신 일해 줄 사람이 있는 사람만 할 수 있다 → 특권이다)."),
    ("N", "부정·제한", "Negation / Einschränkung", "nicht etwa, kein … sondern, vorerst nicht, selten 같은 말 하나가 뜻을 뒤집거나 좁힙니다."),
    ("S", "말하는 사람·출처", "Sprecher / Quelle", "누가 한 말인지를 묻습니다. 진행자도 자기 의견을 말하고, 어떤 정보는 문항이 암시하는 사람이 아닌 다른 출처에서 나옵니다."),
    ("T", "글의 짜임", "Textgrammatik", "Lesen 2에서는 가리키는 말(das, dann, genau das)과 연결어(deshalb, allerdings)가 빈칸에 들어갈 문장을 정합니다."),
]

SCHREIBEN_INTRO = ("쓰기 시험은 75분이고 과제는 두 개입니다. Teil 1은 인터넷 포럼에 올리는 의견 글(Forumsbeitrag, 150단어 이상, 권장 50분), "
                   "Teil 2는 직장이나 공적인 상황에서 보내는 격식 있는 메시지(Nachricht, 100단어 이상, 권장 25분)입니다. 어느 과제부터 써도 됩니다. "
                   "두 과제 모두 내용 요소(Inhaltspunkt)가 네 개이고, 네 개를 모두 다루어야 합니다. "
                   "B2에서는 나열이 아니라 근거와 예를 붙인 설명을 보고, 문장과 문단이 연결어로 이어지는지를 봅니다.")

# 시험지 17쪽 „Schreiben“과 18쪽 „Was B2+ ausmacht“ 기준
SCHREIBEN_CRITERIA = [
    ["Erfüllung", "과제 수행", "네 내용 요소를 모두, 근거를 붙여 다루었는지(나열만 하면 부족합니다), 글의 종류와 말투가 맞는지(포럼은 중립, 메시지는 격식), 분량이 맞는지를 봅니다."],
    ["Kohärenz", "글의 연결", "도입과 맺음이 있는지, zum einen … zum anderen, hinzu kommt, dennoch, deshalb 같은 연결어로 문장과 문단이 이어지는지를 봅니다."],
    ["Wortschatz", "어휘", "주제에 맞는 어휘를 정확하고 다양하게 썼는지를 봅니다. machen, sagen 대신 정확한 동사와 고정 결합(eine Aufgabe übertragen, den Überblick verlieren)을 쓰면 좋습니다."],
    ["Strukturen", "문법", "수동태, 부탁하는 접속법 2식(Könnten Sie …?), 관계문, dass 문장 같은 구조를 정확하게 썼는지를 봅니다."],
]
SCHREIBEN_NOTE = ("Teil 1은 60점, Teil 2는 40점으로 합계 100점이고, 60점 이상이면 합격입니다. "
                  "기준마다 A–E 다섯 단계로 채점하며, Erfüllung이 E이면 그 과제는 0점입니다. "
                  "모범 답안 왼쪽의 숫자는 그 문단에서 다루는 Inhaltspunkt입니다(시험지 18쪽).")
POINTS_TITLE = {1: "Inhaltspunkt 네 개와 쓸 수 있는 문장", 2: "Inhaltspunkt 네 개와 쓸 수 있는 문장"}

SPRECHEN = {
    "head": "약 15분, 두 사람이 함께 · 준비 시간 15분",
    "intro": ("말하기 시험은 두 사람이 함께 봅니다. 시험 전에 15분 동안 혼자 준비하면서 메모를 만들 수 있습니다. "
              "시험에서는 메모를 읽지 말고 키워드만 보면서 자유롭게 말해야 합니다. "
              "Teil 1에서는 한 사람씩 약 4분 동안 발표하고 질문에 답합니다. Teil 2에서는 두 사람이 약 5분 동안 토론합니다."),
    "names": ["Vortrag halten", "Diskussion führen"],
    "meta": ["한 사람당 약 4분 + 질문 · 48점", "두 사람이 약 5분 · 40점"],
    "note": "모범 발표와 모범 토론은 시험지 19쪽에 있습니다. 발음(Aussprache)은 두 부분을 통틀어 12점으로 따로 채점합니다.",
    "t1": {
        "task": ("세미나에서 짧은 발표를 한다는 상황입니다. 두 사람은 서로 다른 주제 상자(A, B)를 받고, 상자 안의 두 주제 가운데 하나를 골라 "
                 "약 4분 동안 발표합니다. 발표는 도입, 본론(지시문 세 개), 마무리로 구성합니다. "
                 "발표가 끝나면 파트너와 시험관이 질문하고, 나도 파트너의 발표에 질문을 하나 합니다."),
        "ablauf": [
            ["Einleitung", "약 30초", "주제를 말하고 발표의 순서를 알립니다."],
            ["Hauptteil 1–3", "약 3분", "주제 상자의 지시문 세 개를 순서대로 다룹니다. 지시문 하나에 약 1분입니다."],
            ["Schluss", "약 30초", "한두 문장으로 정리하고 감사 인사를 합니다."],
            ["Fragen", "발표 뒤", "파트너와 시험관의 질문에 답합니다. 파트너가 발표를 마치면 나도 질문을 하나 합니다."],
        ],
        "points": [
            "지시문 세 개를 모두, 순서대로 다루십시오. 하나라도 빠지면 Erfüllung 점수가 내려갑니다.",
            "도입에서 발표의 순서를 먼저 알리십시오: Zunächst …, danach …, zum Schluss …",
            "‘여러 가지(mehrere)를 묘사하라’는 지시에는 세 가지 정도를 짧게 소개합니다. ‘하나를 자세히(genauer)’라는 지시에서는 내 경험이나 구체적인 예로 설명합니다.",
            "장단점(Vor- und Nachteile)은 나열로 끝내지 말고 마지막에 무게를 달아 평가하십시오(bewerten): Wenn ich beides abwäge, überwiegen für mich …",
            "4분은 생각보다 깁니다. 도입과 마무리 30초씩, 지시문마다 약 1분으로 나누어 메모하십시오. 메모는 문장이 아니라 키워드로 적습니다.",
            "질문을 받으면 짧게 답하고 이유나 예를 한 문장 붙이십시오. 파트너에게 하는 질문은 발표에서 들은 구체적인 내용과 이어지게 합니다.",
            "발표는 반격식(halbformell)으로 합니다. 파트너에게 질문할 때는 du와 Sie 가운데 하나를 정해 끝까지 쓰십시오. 시험지의 모범 예시도 회차에 따라 du나 Sie를 씁니다.",
        ],
        "redemittel": [
            ["In meinem Vortrag geht es um …", "도입 · 제 발표는 …에 관한 것입니다."],
            ["Zunächst stelle ich … vor, danach gehe ich auf … genauer ein, und zum Schluss wäge ich Vor- und Nachteile ab.", "도입 · 먼저 …을 소개하고, 그다음 …을 자세히 다루고, 끝으로 장단점을 따져 보겠습니다."],
            ["Wer …, hat heute viele Möglichkeiten: zum Beispiel …", "지시문 1 · …하려는 사람에게는 오늘날 선택지가 많습니다. 예를 들어 …"],
            ["Näher eingehen möchte ich auf …, weil ich selbst …", "지시문 2 · …을 더 자세히 다루겠습니다. 저 자신이 …하기 때문입니다."],
            ["Der größte Vorteil ist … Andererseits …", "지시문 3 · 가장 큰 장점은 …입니다. 반면에 …"],
            ["Wenn ich beides abwäge, überwiegen für mich die Vorteile – vorausgesetzt, …", "평가 · 둘을 따져 보면, …라는 조건에서 저에게는 장점이 더 큽니다."],
            ["Zusammenfassend lässt sich sagen: …", "마무리 · 정리하면 이렇게 말할 수 있습니다: …"],
            ["Vielen Dank für Ihre Aufmerksamkeit.", "마무리 · 들어 주셔서 감사합니다."],
            ["Du hast erzählt, dass … Wie …?", "질문 · …라고 했는데, …은 어떻게 …?"],
            ["Das ist eine gute Frage. Ich würde sagen, …", "대답 · 좋은 질문입니다. 제 생각에는 …"],
        ],
    },
    "t2": {
        "task": ("토론 동아리(Debattierclub)에서 한 가지 질문을 두고 토론한다는 상황입니다. 두 사람이 같은 질문을 받습니다. "
                 "약 5분 동안 ① 자기 입장과 근거를 말하고 ② 상대의 근거에 반응하고 ③ 마지막에 찬성인지 반대인지 정리합니다. "
                 "시험지의 Stichpunkte 네 개는 근거를 찾을 때 쓰는 도움말입니다."),
        "steps": [
            ["1", "Tauschen Sie Ihren Standpunkt und Ihre Argumente aus.", "입장과 근거를 주고받습니다."],
            ["2", "Reagieren Sie auf die Argumente Ihrer Gesprächspartnerin/Ihres Gesprächspartners.", "상대의 근거에 반응합니다."],
            ["3", "Fassen Sie am Ende zusammen: Sind Sie dafür oder dagegen?", "마지막에 정리합니다: 찬성입니까, 반대입니까?"],
        ],
        "points": [
            "처음에 입장을 분명히 밝히고 근거를 하나 이상 말하십시오: Ich bin eher dafür, weil …",
            "상대의 말을 그냥 넘기지 말고 짚어서 반응하십시오. 일부를 인정한 뒤 반박하는 것이 B2 수준입니다: Da hast du recht, was … angeht. Trotzdem …",
            "Stichpunkte 네 개를 모두 다룰 필요는 없습니다. 찬성 쪽 근거와 반대 쪽 근거가 섞여 있으므로 상대가 어떤 말을 할지 미리 생각해 둘 수 있습니다.",
            "조건이나 타협안을 하나 내 보십시오: Wie wäre es, wenn …? / Unter der Bedingung, dass …, könnte ich …",
            "마지막에는 꼭 정리하십시오: 찬성인지 반대인지, 그리고 왜 그런지. 토론하면서 생각이 조금 바뀌었다면 그것도 말해도 됩니다.",
            "파트너를 du로 부를지 Sie로 부를지 처음에 정하고 끝까지 지키십시오. 혼자 길게 말하지 말고 주고받으십시오. Interaktion도 10점입니다.",
        ],
        "redemittel": [
            ["Ich bin eher dafür, weil …", "입장 · … 때문에 저는 찬성하는 편이에요."],
            ["Ich sehe das etwas anders: …", "입장 · 저는 조금 다르게 봐요. …"],
            ["Das verstehe ich, aber warum …?", "반응 · 그건 이해해요. 그런데 왜 …?"],
            ["Da hast du recht, was … angeht. Trotzdem …", "반응 · …에 관해서는 맞는 말이에요. 그래도 …"],
            ["Ein interessanter Punkt. Ich frage mich nur, ob …", "반응 · 흥미로운 지적이에요. 다만 …인지 궁금해요."],
            ["Wie wäre es, wenn …?", "타협 · …하면 어떨까요?"],
            ["Mit … könnte ich mich eher anfreunden.", "타협 · …이라면 받아들일 수 있을 것 같아요."],
            ["Zusammenfassend bin ich dagegen, weil …", "정리 · 정리하면 … 때문에 저는 반대예요."],
            ["Grundsätzlich bleibe ich aber dabei: …", "정리 · 그래도 기본 생각은 그대로예요. …"],
        ],
    },
    # 시험지 19쪽 „Worauf die Prüfenden achten“
    "achten": [
        ["Teil 1", "지시문 세 개를 모두 다루고, 처음에 순서를 알리고, 내 예를 들고, 나열로 끝내지 않고 근거를 대어 평가합니다. 질문에는 구체적으로 답합니다."],
        ["Teil 2", "상대의 근거에 직접 반응하고(Da hast du recht, was … angeht. Trotzdem …), 조건이나 타협안을 검토하고, 마지막에 입장을 분명히 정리합니다."],
        ["B2+", "양보와 조건의 구조(zwar … aber, vorausgesetzt, dass), 명사화, 상황에 맞는 말투(발표는 반격식, 토론은 정한 호칭을 끝까지)를 씁니다."],
        ["Aussprache", "발음은 두 부분을 통틀어 12점입니다. 알아듣기 쉽게, 너무 빠르지 않게 말하십시오."],
    ],
}
