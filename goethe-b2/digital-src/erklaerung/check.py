#!/usr/bin/env python3
"""Goethe B2 해설 데이터 점검 — 의심스러운 곳을 알려 줍니다(멈추지 않음).

python3 -I check.py <app-folder> <N> [<N> …]      N을 생략하면 erkN_lesen.py가 있는 모든 회차

살펴보는 것
  1. 해설 글(why, wrong, trap, unused, tip, intro) 속의 „…“ 인용이 그 시험의 본문·대본·문항에 있는지
  2. 반말, ‘~다’ 체, 해요체가 설명 글에 섞였는지, 인용 해석(basis)에 반말이 있는지 / ‘von Beruf’, 낮은 따옴표 ‚, 곧은 따옴표
  3. 빠진 키, 빈 글, 문항 수, wrong 보기, vocab 수
  4. Lesen 2·4·5의 unused가 실제로 쓰이지 않는 보기를 모두 말하는지
  5. tip이 ‘문항 순서와 … 순서가 같다’고 하는데 실제 인용 위치가 어긋나는지
"""
import glob
import importlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
APP = sys.argv[1]
NS = [int(x) for x in sys.argv[2:]] or sorted(int(re.search(r"erk(\d+)_lesen", f).group(1)) for f in glob.glob(os.path.join(HERE, "erk*_lesen.py")))


def flat(o):
    """dict·list 안의 모든 문자열."""
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from flat(v)
    elif isinstance(o, (list, tuple)):
        for v in o:
            yield from flat(v)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


BAD_END = re.compile(r"(?<![니까])다[.!]?$")          # ~한다. ~이다. (합니다/입니다는 통과)
YO_END = re.compile(r"[요죠][.!?]?$")
POLITE_END = re.compile(r"(요|죠|니다|니까|시오|세요)[.!?]?$")   # 해석 문장은 합니다체나 해요체


def sentences(t):
    t = re.sub(r"„[^“]*“", "Q", t)                    # 독일어 인용은 뺍니다
    t = re.sub(r"‘[^’]*’", "q", t)                    # 뜻풀이 따옴표 안은 뺍니다
    t = re.sub(r"\([^)]*\)", "", t)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", t) if s.strip()]


def tone(W, where, text):
    for s in sentences(text or ""):
        if BAD_END.search(s):
            W(f"{where}: ‘~다’ 체? … {s[-40:]}")
        if YO_END.search(s):
            W(f"{where}: 해요체? … {s[-40:]}")


total = 0
for N in NS:
    warn = []
    W = warn.append
    D = json.load(open(os.path.join(APP, "digital-src", "data", f"mt{N}.json"), encoding="utf-8"))
    for m in (f"erk{N}_lesen", f"erk{N}_hoeren"):
        sys.modules.pop(m, None)
    le = importlib.import_module(f"erk{N}_lesen")
    ho = importlib.import_module(f"erk{N}_hoeren")
    corpus = norm(" ".join(flat({k: D[k] for k in ("lesen", "hoeren", "hoertexte", "schreiben")})))

    def items(part):
        if "texts" in part:
            return [i for t in part["texts"] for i in t["items"]]
        return part["items"]

    def gq(where, t):
        for q in re.findall(r"„([^“]+)“", t or ""):
            for piece in re.split(r"\s*…\s*", q):
                piece = piece.strip(" .,;:!?")
                if len(piece) >= 8 and norm(piece) not in corpus:
                    W(f"{where}: 원문에 없는 „…“: {piece[:70]}")

    STEMS = {}
    for _p, _k in (("L", "lesen"), ("H", "hoeren")):
        for _t in D[_k].values():
            if isinstance(_t, dict):
                for _i in _t.get("items", []) + [x for tx in _t.get("texts", []) if isinstance(tx, dict) for x in tx.get("items", [])]:
                    if isinstance(_i, dict) and "stem" in _i:
                        STEMS[(_p, _i["no"])] = _i["stem"]
    parts = [("L1", le.LESEN1), ("L2", le.LESEN2), ("L3", le.LESEN3), ("L4", le.LESEN4), ("L5", le.LESEN5),
             ("H1", ho.HOEREN1), ("H2", ho.HOEREN2), ("H3", ho.HOEREN3), ("H4", ho.HOEREN4)]
    want = {"L1": 9, "L2": 6, "L3": 6, "L4": 6, "L5": 3, "H1": 10, "H2": 6, "H3": 6, "H4": 8}
    nvoc = {"L1": 2, "L2": 2, "L3": 3}
    for name, part in parts:
        its = items(part)
        if len(its) != want[name]:
            W(f"{name}: 문항 {len(its)}개 (기대 {want[name]})")
        for k in ("intro", "tip"):
            if not part.get(k):
                W(f"{name}: {k} 없음")
            gq(f"{name} {k}", part.get(k))
            tone(W, f"{name} {k}", part.get(k))
        if name in ("L2", "L4", "L5"):
            if not part.get("unused"):
                W(f"{name}: unused 없음")
            gq(f"{name} unused", part.get("unused"))
            tone(W, f"{name} unused", part.get("unused"))
        if name in ("H2", "H3", "H4") and not part.get("title"):
            W(f"{name}: title 없음")
        for it in its:
            where = f"{name} {it['no']}"
            for k in ("basis", "why", "stko"):
                if not it.get(k):
                    W(f"{where}: {k} 없음")
            abc = name in ("L3", "H2", "H4") or (name == "H1" and it["ans"] in "abc")
            if abc:
                w = it.get("wrong", {})
                if sorted(w) != sorted(set("abc") - {it["ans"]}):
                    W(f"{where}: wrong 보기 {sorted(w)} (정답 {it['ans']})")
                stem = STEMS.get((name[0], it["no"]), "")
                if "…" in stem and "…" not in it["stko"]:
                    W(f"{where}: 줄기에 …가 있는데 번역에 …가 없음")
            if name in nvoc and len(it.get("vocab", [])) != nvoc[name]:
                W(f"{where}: vocab {len(it.get('vocab', []))}개 (기대 {nvoc[name]})")
            if name in ("L1", "L4", "L5", "H3") and "trap" not in it:
                W(f"{where}: trap 키 없음(없으면 \"\")")
            texts = [("why", it.get("why", "")), ("trap", it.get("trap", "") or "")] + [(f"wrong {a}", b) for a, b in it.get("wrong", {}).items()]
            for k, t in texts:
                gq(f"{where} {k}", t)
                tone(W, f"{where} {k}", t)
            if it.get("stko"):
                for s in sentences(it["stko"]):
                    if BAD_END.search(s) or YO_END.search(s):
                        W(f"{where} stko: 합니다체가 아님 … {s[-40:]}")
            for b in it.get("basis", []):
                for s in sentences(b[1] if len(b) > 1 else ""):
                    if re.search(r"[가-힣][.!?]?$", s) and not POLITE_END.search(s):
                        W(f"{where} basis 해석: 반말? (친구끼리의 대화도 해요체) … {s[-40:]}")
    # Lesen 1 people
    posts = {p["letter"] for p in D["lesen"]["t1"]["forum"]["posts"]}
    if set(le.LESEN1.get("people", {})) != posts:
        W("L1 people: 글쓴이 글자와 다름")
    for k, v in le.LESEN1.get("people", {}).items():
        tone(W, f"L1 people {k}", v)
    # 4. unused
    L = D["lesen"]
    for name, part, pool, ex in (("L2", le.LESEN2, L["t2"]["sentences"], None),
                                 ("L4", le.LESEN4, {x["letter"]: 1 for x in L["t4"]["texts"]}, L["t4"]["example"]["answer"]),
                                 ("L5", le.LESEN5, L["t5"]["headings"], L["t5"]["example"]["answer"])):
        t = L["t" + name[1]]
        used = {i["answer"] for i in t["items"]} | ({ex} if ex else set())
        for k in pool:
            if k not in used and not re.search(rf"(?<![a-zA-Zäöü]){k}(?![a-zA-Zäöü])", part.get("unused", "")):
                W(f"{name} unused: 쓰이지 않는 {k}에 대한 말이 없음")
        if sorted(k for k in pool if k not in used) != sorted(t.get("unused", [])):
            W(f"{name}: 데이터의 unused {t.get('unused')}와 실제가 다름")
    # 5. 문항 순서
    HT = D["hoertexte"]
    src = {"L3": " ".join(L["t3"]["paragraphs"]),
           "H2": " ".join(u["text"] for u in HT["t2"]["turns"]),
           "H3": " ".join(u["text"] for u in HT["t3"]["turns"]),
           "H4": " ".join(HT["t4"]["paragraphs"])}
    for name, part in parts:
        if name not in src:
            continue
        pos = []
        for it in part["items"]:
            ps = [x for x in (src[name].find(b[0]) for b in it["basis"]) if x >= 0] or [-1]
            pos.append((it["no"], min(ps), max(ps)))
        bad = [f"{b[0]}번이 {a[0]}번보다 먼저" for a, b in zip(pos, pos[1:]) if 0 <= b[2] < a[1]]
        if bad and re.search(r"순서(가|와)[^.]*같습니다|순서대로 나옵니다", part.get("tip", "")) and "대체로" not in part.get("tip", ""):
            W(f"{name} tip: 순서가 같다고 했지만 원문에서는 {', '.join(bad)} 나옵니다")
        elif bad:
            print(f"   (참고) MT{N} {name}: 원문에서 {', '.join(bad)}")
    # 쓰기·말하기
    S, SP = ho.SCHREIBEN, ho.SPRECHEN
    for k, t in enumerate(S["tasks"], 1):
        for key in ("title", "situation", "points", "traps", "model_ko", "lp", "redemittel"):
            if not t.get(key):
                W(f"Schreiben {k}: {key} 없음")
        if len(t.get("points", [])) != 4:
            W(f"Schreiben {k}: points {len(t.get('points', []))}개")
        if sorted(x for x in t.get("lp", []) if x) != ["1", "2", "3", "4"]:
            W(f"Schreiben {k}: lp에 1–4가 한 번씩 있어야 함: {t.get('lp')}")
        tone(W, f"Schreiben {k} situation", t.get("situation"))
        for x in t.get("traps", []):
            tone(W, f"Schreiben {k} traps", x)
    t1, t2 = SP.get("t1", {}), SP.get("t2", {})
    if len(t1.get("themen", [])) != 4:
        W(f"Sprechen 1: themen {len(t1.get('themen', []))}개")
    for th in t1.get("themen", []):
        if len(th.get("ideas", [])) != 3 or len(th.get("points_ko", [])) != 3 or not th.get("ko"):
            W(f"Sprechen 1 {th.get('title')}: ko, points_ko 3개, ideas 3개가 필요함")
    for key in ("muster", "fragen"):
        if not t1.get(key):
            W(f"Sprechen 1: {key} 없음")
    for key in ("ko", "stich_ko", "pro", "contra", "muster"):
        if not t2.get(key):
            W(f"Sprechen 2: {key} 없음")
    for x in [t1.get("muster", ""), t2.get("muster", "")] + t1.get("points", []) + t2.get("points", []):
        tone(W, "Sprechen", x)
    # 공통
    blob = " ".join(flat([p for _, p in parts] + [S, SP]))
    if "von Beruf" in blob:
        W("‘von Beruf’ 표현이 있음")
    if "‚" in blob:
        W("낮은 따옴표 ‚ 가 있음")
    if re.search(r"[가-힣]'|'[가-힣]", blob):
        W("곧은 따옴표 ' 가 한국어에 붙어 있음 (‘ ’로)")
    if re.search(r'[가-힣]"|"[가-힣]', blob):
        W('곧은 따옴표 " 가 한국어에 붙어 있음')
    print(f"== Modelltest {N}: {len(warn)}건")
    for w in warn:
        print("  ·", w)
    total += len(warn)
print(f"합계 {total}건")
