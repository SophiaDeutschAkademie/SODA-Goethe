#!/usr/bin/env python3
"""Goethe-Zertifikat B2 Modelltest N 해설 — 단일 HTML 빌드.

python3 -I build.py <app-folder> <N> <font.ttf> <out.html> [web]
해설 데이터: erkN_lesen.py, erkN_hoeren.py (형식은 FORMAT.md), 모든 회차가 함께 쓰는 글: gemeinsam.py
본문·대본·Kommentar·말하기 과제: mtN.json (hoertexte, kommentar, sprechen은 pdf-texte.py가 시험지 PDF에서 옮겨 넣습니다)
web: 저장소용 — 시험 페이지로 돌아가는 버튼과 접속 집계 태그를 넣습니다. 없으면 학생에게 파일로 주는 오프라인판입니다.

빌드 전에 검사합니다(어긋나면 멈춤): 정답, Lesen·Hören 인용이 원문에 그대로 있는지,
Lesen 1·4는 정답인 사람·의견에서 가져온 인용이 있는지, Hören 3은 정답인 사람이 말한 인용이 있는지,
Inhaltspunkt, 모범 답안 문단 수, 말하기 주제.
"""
import base64
import html
import importlib
import importlib.util
import io
import itertools
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

APP, N, FONT, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
WEB = len(sys.argv) > 5 and sys.argv[5] == "web"
D = json.load(open(os.path.join(APP, "digital-src", "data", f"mt{N}.json"), encoding="utf-8"))
NR = D["id"]
G = importlib.import_module("gemeinsam")
_l = importlib.import_module(f"erk{N}_lesen")
_h = importlib.import_module(f"erk{N}_hoeren")
LESEN1, LESEN2, LESEN3, LESEN4, LESEN5 = _l.LESEN1, _l.LESEN2, _l.LESEN3, _l.LESEN4, _l.LESEN5
HOEREN1, HOEREN2, HOEREN3, HOEREN4, SCHREIBEN, SPRECHEN = (_h.HOEREN1, _h.HOEREN2, _h.HOEREN3, _h.HOEREN4,
                                                           _h.SCHREIBEN, _h.SPRECHEN)
L, H, S, HT, K, SP = D["lesen"], D["hoeren"], D["schreiben"], D["hoertexte"], D["kommentar"], D["sprechen"]

spec = importlib.util.spec_from_file_location("sodatheme", os.path.join(APP, "..", "tools", "soda-theme.py"))
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)

e = html.escape
WORD = {"R": "Richtig", "F": "Falsch"}


def de(s):
    return f'<span lang="de">{e(s)}</span>'


# ---------- 검사 ----------
def same(name, mine, ref):
    got = {i["no"]: i["ans"] for i in mine}
    want = {i["no"]: i["answer"] for i in ref}
    if got != want:
        sys.exit(f"{name} 정답 불일치: {got} != {want}")


def need(text, basis, where):
    for b in basis:
        if b[0] not in text:
            sys.exit(f"{where}: 원문에 없는 인용: {b[0][:80]}")


same("Lesen 1", LESEN1["items"], L["t1"]["items"])
same("Lesen 2", LESEN2["items"], L["t2"]["items"])
same("Lesen 3", LESEN3["items"], L["t3"]["items"])
same("Lesen 4", LESEN4["items"], L["t4"]["items"])
same("Lesen 5", LESEN5["items"], L["t5"]["items"])
for x in range(5):
    same(f"Hören 1 Text {x + 1}", HOEREN1["texts"][x]["items"], H["t1"]["texts"][x]["items"])
same("Hören 2", HOEREN2["items"], H["t2"]["items"])
same("Hören 3", HOEREN3["items"], H["t3"]["items"])
same("Hören 4", HOEREN4["items"], H["t4"]["items"])


def piece_of(pieces, q, where, what):
    """인용이 들어 있는 한 칸(글쓴이, 의견)의 글자."""
    for k, t in pieces.items():
        if q in t:
            return k
    sys.exit(f"{where}: {what} 한 칸 안에 없는 인용: {q[:80]}")


forum = L["t1"]["forum"]
POSTS = {p["letter"]: " ".join([p.get("name", ""), *p["paragraphs"]]) for p in forum["posts"]}
PNAME = {p["letter"]: p["name"] for p in forum["posts"]}
for it in LESEN1["items"]:
    for b in it["basis"]:
        piece_of(POSTS, b[0], f"Lesen {it['no']}", "글")
    if not any(b[0] in POSTS[it["ans"]] for b in it["basis"]):
        sys.exit(f"Lesen {it['no']}: 정답인 사람({it['ans']})의 글에서 가져온 인용이 없습니다")
if set(LESEN1["people"]) != set(POSTS):
    sys.exit(f"Lesen 1: people의 글자가 글쓴이와 다릅니다: {sorted(LESEN1['people'])}")

t2 = L["t2"]
ART2 = " ".join([t2["title"], t2.get("lead", ""), *t2["paragraphs"]])
SENT = t2["sentences"]
for it in LESEN2["items"]:
    for b in it["basis"]:
        if b[0] not in ART2 and not any(b[0] in s for s in SENT.values()):
            sys.exit(f"Lesen {it['no']}: 기사에도 보기 문장에도 없는 인용: {b[0][:80]}")
    if not any(f"[{it['no']}]" in p for p in t2["paragraphs"]):
        sys.exit(f"Lesen {it['no']}: 기사에 빈칸 [{it['no']}]이 없습니다")

t3 = L["t3"]
ART3 = " ".join([t3["title"], t3.get("lead", ""), *t3["paragraphs"]])
for it in LESEN3["items"]:
    need(ART3, it["basis"], f"Lesen {it['no']}")

t4 = L["t4"]
AEU = {x["letter"]: x["text"] for x in t4["texts"]}
BYLINE = {x["letter"]: x["byline"] for x in t4["texts"]}
for it in LESEN4["items"]:
    for b in it["basis"]:
        piece_of(AEU, b[0], f"Lesen {it['no']}", "의견")
    if not any(b[0] in AEU[it["ans"]] for b in it["basis"]):
        sys.exit(f"Lesen {it['no']}: 정답 의견 {it['ans']}에서 가져온 인용이 없습니다")

t5 = L["t5"]
for it, q in zip(LESEN5["items"], t5["items"]):
    need(" ".join(q["paragraphs"]), it["basis"], f"Lesen {it['no']} ({q['label']})")


def who_of(turns, b, where):
    """인용이 들어 있는 발화의 말하는 사람. basis의 셋째 칸에 이름을 적으면 그 사람의 발화에서 찾습니다."""
    want = b[2] if len(b) > 2 else None
    for u in turns:
        if b[0] in u["text"] and (want is None or u["who"] == want):
            return u["who"]
    sys.exit(f"{where}: 한 사람의 발화 안에 없는 인용: {b[0][:80]}")


for x in range(5):
    for it in HOEREN1["texts"][x]["items"]:
        for b in it["basis"]:
            who_of(HT["t1"]["texts"][x]["turns"], b, f"Hören {it['no']}")
for it in HOEREN2["items"]:
    for b in it["basis"]:
        who_of(HT["t2"]["turns"], b, f"Hören {it['no']}")
SPK = H["t3"]["speakers"]
for it in HOEREN3["items"]:
    whos = [who_of(HT["t3"]["turns"], b, f"Hören {it['no']}") for b in it["basis"]]
    if not any(w in SPK[it["ans"]] for w in whos):
        sys.exit(f"Hören {it['no']}: 정답({SPK[it['ans']]})이 말한 인용이 없습니다: {whos}")
H4TXT = " ".join(HT["t4"]["paragraphs"])
for it in HOEREN4["items"]:
    need(H4TXT, it["basis"], f"Hören {it['no']}")

paras = [t["model"]["text"].split("\n\n") for t in S["tasks"]]
for k, t in enumerate(SCHREIBEN["tasks"]):
    if len(paras[k]) != len(t["model_ko"]):
        sys.exit(f"Schreiben {k + 1}: model_ko {len(t['model_ko'])}개, 모범 답안 문단 {len(paras[k])}개")
    if len(paras[k]) != len(t["lp"]):
        sys.exit(f"Schreiben {k + 1}: lp {len(t['lp'])}개, 모범 답안 문단 {len(paras[k])}개")
    if [p[0] for p in t["points"]] != S["tasks"][k]["points"]:
        sys.exit(f"Schreiben {k + 1}: Inhaltspunkt가 시험지와 다릅니다")

if [x["title"] for x in SPRECHEN["t1"]["themen"]] != [v["title"] for v in SP["vortrag"]]:
    sys.exit("Sprechen Teil 1: 주제 제목이 시험지와 다릅니다")
for th, v in zip(SPRECHEN["t1"]["themen"], SP["vortrag"]):
    if not len(th["ideas"]) == len(th["points_ko"]) == len(v["points"]):
        sys.exit(f"Sprechen Teil 1 {v['title']}: ideas {len(th['ideas'])}개, points_ko {len(th['points_ko'])}개, 지시문 {len(v['points'])}개")
if SPRECHEN["t2"].get("frage") and SPRECHEN["t2"]["frage"] != SP["diskussion"]["frage"]:
    sys.exit("Sprechen Teil 2: 토론 질문이 시험지와 다릅니다")
if len(SPRECHEN["t2"]["stich_ko"]) != len(SP["diskussion"]["stichpunkte"]):
    sys.exit("Sprechen Teil 2: stich_ko 수가 Stichpunkte와 다릅니다")


# ---------- 조각 ----------
def quotes(basis, label=None):
    out = []
    for b in basis:
        lab = label(b) if label else ""
        out.append(f'<blockquote><p class="q">{lab}{de(b[0])}</p><p class="tr">{e(b[1])}</p></blockquote>')
    return "".join(out)


def vocab(v):
    if not v:
        return ""
    return '<div class="voc"><h5>어휘</h5><ul>' + "".join(f'<li><b lang="de">{e(a)}</b><span>{e(b)}</span></li>' for a, b in v) + "</ul></div>"


def card(no, ans_html, head, body):
    return (f'<article class="card" id="a{no}"><header><span class="no">{no}</span>'
            f'<span class="ans">{ans_html}</span><div class="hd">{head}</div></header>'
            f'<div class="exp">{body}</div></article>')


def tip(t):
    return f'<p class="tip"><b>푸는 요령</b>{e(t)}</p>'


def opts(options, ans, wrong):
    return '<ol class="opts">' + "".join(
        f'<li class="{"ok" if k == ans else ""}"><b>{k}</b><span lang="de">{e(v)}</span>'
        + (f'<em>{e(wrong[k])}</em>' if k in wrong else "") + "</li>" for k, v in options.items()) + "</ol>"


def trap(t, label="함정"):
    return f'<p class="trap"><b>{label}</b>{e(t)}</p>' if t else ""


def why(t):
    return f"<p>{e(t)}</p>"


FT = {t[0]: t for t in G.FALLEN}
# 문항에 "ft": "N"처럼 적으면 Kommentar의 유형 대신 그 유형을 표시합니다(Kommentar가 틀렸을 때만).
for _part, _data in (("lesen", (LESEN1, LESEN2, LESEN3, LESEN4, LESEN5)), ("hoeren", (HOEREN1, HOEREN2, HOEREN3, HOEREN4))):
    for _d in _data:
        for _it in ([i for t in _d["texts"] for i in t["items"]] if "texts" in _d else _d["items"]):
            if _it.get("ft"):
                if _it["ft"] not in FT:
                    sys.exit(f"{_part} {_it['no']}: 모르는 함정 유형 {_it['ft']}")
                K[_part][_it["no"]] = dict(K[_part].get(_it["no"], {}), type=_it["ft"])


def ft(part, no):
    """Kommentar의 함정 유형 표시."""
    k = K[part].get(str(no))
    if not k or k["type"] not in FT:
        return ""
    _, ko, name, _ = FT[k["type"]]
    return f'<p class="ft"><b>함정 유형</b><span>{e(ko)}</span><i lang="de">{e(name)}</i></p>'


def section(sid, small, title, intro, tipt):
    return (f'<section id="{sid}"><h2><small>{small}</small>{title}</h2>'
            + (f'<p class="intro">{e(intro)}</p>' if intro else "") + tip(tipt))


def full(summary, inner):
    return f'<details class="full"><summary>{summary}</summary><div class="letter">{inner}</div></details>'


def ctx(t):
    return f'<p class="ctx" lang="de">{e(t)}</p>' if t else ""


def jn(a):
    return f'<b class="jn">{WORD[a]}</b>'


def used_label(k, used, ex):
    """보기 칸 위의 표시: 예시, 몇 번 문항, 쓰이지 않음."""
    if k in ex:
        return "예시 0", "ex"
    if k in used:
        return " · ".join(f"{n}번" for n in used[k]), ""
    return "쓰이지 않음", "un"


def grid(cells):
    return '<div class="adts">' + "".join(cells) + "</div>"


def gcell(k, use, cls, inner):
    return f'<figure class="adt {cls}"><figcaption><b>{k}</b><span class="use">{use}</span></figcaption>{inner}</figure>'


# ---------- Lesen ----------
t1 = L["t1"]
used1 = {}
for i in t1["items"]:
    used1.setdefault(i["answer"], []).append(i["no"])
forum_html = (f'<p class="ttl" lang="de">{e(forum["title"])}</p>'
              + "".join(f'<p class="meta" lang="de"><b>{p["letter"]} · {e(p["name"])}</b>{(" · " + e(p["time"])) if p.get("time") else ""}</p>'
                        + "".join(f'<p lang="de">{e(x)}</p>' for x in p["paragraphs"]) for p in forum["posts"]))
people = grid(gcell(k, " · ".join(f"{n}번" for n in used1.get(k, [])) + (" · 예시 0" if k == t1["example"]["answer"] else ""), "",
                    f'<p class="ad-title" lang="de">{e(PNAME[k])}</p><p>{e(LESEN1["people"][k])}</p>') for k in POSTS)
p = [section("l1", "Lesen", f'Teil 1 · 포럼 <span lang="de">„{e(forum["title"])}“</span>', LESEN1.get("intro"), LESEN1["tip"]),
     ctx(t1.get("instruction")), people, full("포럼 글 a–d 전체 보기", forum_html),
     f'<p class="note exnote">예시 0 · {de(t1["example"]["text"])} → {t1["example"]["answer"]} {de(PNAME[t1["example"]["answer"]])}</p>']
for it, q in zip(LESEN1["items"], t1["items"]):
    head = f'<p class="pick">{de(q["text"])}</p><p class="tr">{e(it["stko"])}</p>'
    lab = lambda b, no=it["no"]: f'<b class="who">{piece_of(POSTS, b[0], no, "글")} {e(PNAME[piece_of(POSTS, b[0], no, "글")])}</b>'  # noqa: E731
    ans = f'<b>{it["ans"]}</b><i lang="de">{e(PNAME[it["ans"]])}</i>'
    p.append(card(it["no"], ans, head, ft("lesen", it["no"]) + quotes(it["basis"], lab) + why(it["why"]) + trap(it.get("trap")) + vocab(it.get("vocab"))))
SEC_L1 = "".join(p) + "</section>"


def gap_par(par, no=None, fill=None):
    """빈칸 [10] … 을 칸 표시로 바꿉니다. fill이 있으면 그 빈칸에 문장을 넣어 표시합니다. [0]에는 예시 문장을 넣습니다."""
    def rep(m):
        k = m.group(1)
        if k == "0":
            return f'<span class="gap0">{e(t2["example"]["text"])}</span>'
        if fill is not None and k == no:
            return f'<mark>{e(fill)}</mark>'
        return f'<span class="gap{" on" if k == no else ""}">{k}</span>'
    return re.sub(r"\[(\d+)\]", rep, e(par))


used2 = {i["answer"]: [i["no"]] for i in t2["items"]}
ans2 = {i["no"]: i["answer"] for i in t2["items"]}
art2_html = (f'<p class="ttl" lang="de">{e(t2["title"])}</p>' + (f'<p lang="de"><b>{e(t2["lead"])}</b></p>' if t2.get("lead") else "")
             + "".join('<p lang="de">' + re.sub(r'<span class="gap">(\d+)</span>', lambda m: f'<mark>{e(SENT[ans2[m.group(1)]])}</mark>', gap_par(x)) + "</p>"
                       for x in t2["paragraphs"])
             + (f'<p class="meta" lang="de">{e(t2["source"])}</p>' if t2.get("source") else ""))
sent_grid = grid(gcell(k, *used_label(k, used2, ()), f'<p lang="de">{e(v)}</p>') for k, v in SENT.items())
p = [section("l2", "Lesen", f'Teil 2 · 빈칸에 문장 넣기 <span lang="de">„{e(t2["title"])}“</span>', LESEN2.get("intro"), LESEN2["tip"]),
     ctx(t2.get("instruction")), sent_grid,
     f'<details class="full ansfull"><summary>정답 문장을 넣은 기사 전체 보기</summary><div class="letter">{art2_html}</div></details>']
for it, q in zip(LESEN2["items"], t2["items"]):
    par = next(x for x in t2["paragraphs"] if f"[{it['no']}]" in x)
    head = f'<p class="pick gp" lang="de">{gap_par(par, it["no"])}</p>'
    fill = f'<p class="fill"><b>넣는 문장</b>{de(SENT[it["ans"]])}</p><p class="tr fill-tr">{e(it["stko"])}</p>'
    p.append(card(it["no"], f'<b>{it["ans"]}</b>', head, ft("lesen", it["no"]) + fill + quotes(it["basis"]) + why(it["why"]) + trap(it.get("trap")) + vocab(it.get("vocab"))))
p.append(f'<p class="note">{e(LESEN2["unused"])}</p>')
SEC_L2 = "".join(p) + "</section>"

art3_html = (f'<p class="ttl" lang="de">{e(t3["title"])}</p>' + (f'<p lang="de"><b>{e(t3["lead"])}</b></p>' if t3.get("lead") else "")
             + "".join(f'<p lang="de">{e(x)}</p>' for x in t3["paragraphs"])
             + (f'<p class="meta" lang="de">{e(t3["source"])}</p>' if t3.get("source") else ""))
ex3 = t3["example"]
p = [section("l3", "Lesen", f'Teil 3 · 신문 기사 <span lang="de">„{e(t3["title"])}“</span>', LESEN3.get("intro"), LESEN3["tip"]),
     ctx(t3.get("instruction")), full("기사 전체 보기", art3_html),
     f'<p class="note exnote">예시 0 · {de(ex3["stem"])} → {ex3["answer"]} {de(ex3["options"][ex3["answer"]])}</p>']
for it, q in zip(LESEN3["items"], t3["items"]):
    head = f'<p class="pick">{de(q["stem"])}</p><p class="tr">{e(it["stko"])}</p>'
    p.append(card(it["no"], f'<b>{it["ans"]}</b>', head,
                  ft("lesen", it["no"]) + quotes(it["basis"]) + why(it["why"]) + opts(q["options"], it["ans"], it.get("wrong", {})) + vocab(it.get("vocab"))))
SEC_L3 = "".join(p) + "</section>"

used4 = {}
for i in t4["items"]:
    used4.setdefault(i["answer"], []).append(i["no"])
ex4 = t4["example"]
aeu_grid = grid(gcell(x["letter"], *used_label(x["letter"], used4, (ex4["answer"],)),
                      f'<p class="ad-sub" lang="de">{e(x["byline"])}</p><p lang="de">{e(x["text"])}</p>') for x in t4["texts"])
p = [section("l4", "Lesen", f'Teil 4 · 의견과 제목 <span lang="de">„{e(t4["title"])}“</span>', LESEN4.get("intro"), LESEN4["tip"]),
     ctx(t4.get("instruction")),
     f'<p class="note exnote">예시 0 · {de(ex4["text"])} → {ex4["answer"]} {de(BYLINE[ex4["answer"]])}</p>',
     f'<details class="full"><summary>의견 a–h 전체 보기</summary>{aeu_grid}</details>']
for it, q in zip(LESEN4["items"], t4["items"]):
    head = f'<p class="pick">{de(q["text"])}</p><p class="tr">{e(it["stko"])}</p>'
    lab = lambda b, no=it["no"]: f'<b class="who">{piece_of(AEU, b[0], no, "의견")}</b>'  # noqa: E731
    ans = f'<b>{it["ans"]}</b><i lang="de">{e(BYLINE[it["ans"]])}</i>'
    src = f'<details class="src"><summary>의견 {it["ans"]} 전체 보기</summary><p lang="de">{e(AEU[it["ans"]])}</p></details>'
    p.append(card(it["no"], ans, head, ft("lesen", it["no"]) + quotes(it["basis"], lab) + why(it["why"]) + trap(it.get("trap")) + src))
p.append(f'<p class="note">{e(LESEN4["unused"])}</p>')
SEC_L4 = "".join(p) + "</section>"

HEAD5 = t5["headings"]
used5 = {}
for i in t5["items"]:
    used5.setdefault(i["answer"], []).append(i["no"])
ex5 = t5["example"]
head_grid = grid(gcell(k, *used_label(k, used5, (ex5["answer"],)), f'<p lang="de">{e(v)}</p>') for k, v in HEAD5.items())
ex5_html = f'<b>{e(ex5["label"])}</b> ' + " ".join(e(x) for x in ex5["paragraphs"])
p = [section("l5", "Lesen", f'Teil 5 · 규정과 제목 <span lang="de">„{e(t5["title"])}“</span>', LESEN5.get("intro"), LESEN5["tip"]),
     ctx(t5.get("instruction")), head_grid,
     f'<details class="src"><summary>예시 {e(ex5["label"])} → {ex5["answer"]} {e(HEAD5[ex5["answer"]])}</summary><p lang="de">{ex5_html}</p></details>']
for it, q in zip(LESEN5["items"], t5["items"]):
    head = f'<p class="pick"><b>{e(q["label"])}</b></p>' + "".join(f'<p class="par5" lang="de">{e(x)}</p>' for x in q["paragraphs"])
    ans = f'<b>{it["ans"]}</b><i lang="de">{e(HEAD5[it["ans"]])}</i>'
    fill = f'<p class="fill"><b>정답 제목</b>{de(HEAD5[it["ans"]])}</p><p class="tr fill-tr">{e(it["stko"])}</p>'
    p.append(card(it["no"], ans, head, ft("lesen", it["no"]) + fill + quotes(it["basis"]) + why(it["why"]) + trap(it.get("trap"))))
p.append(f'<p class="note">{e(LESEN5["unused"])}</p>')
SEC_L5 = "".join(p) + "</section>"


# ---------- Hören ----------
def hsec(sid, k, title, data, times):
    return section(sid, "Hören", f"Teil {k} · {e(title)} ({times})", data.get("intro"), data["tip"])


def hcard(it, q, lab=None, extra=""):
    """Richtig/Falsch 문장 또는 a/b/c 문항 한 개."""
    if "options" in q:
        head = f'<p class="pick">{de(q["stem"])}</p><p class="tr">{e(it["stko"])}</p>'
        ans = f'<b>{it["ans"]}</b>'
        tail = opts(q["options"], it["ans"], it.get("wrong", {}))
    else:
        head = f'<p class="pick">{de(q["text"])}</p><p class="tr">{e(it["stko"])}</p>'
        ans = jn(it["ans"])
        tail = ""
    return card(it["no"], ans, head, ft("hoeren", it["no"]) + "<h6>들은 내용</h6>" + quotes(it["basis"], lab) + why(it["why"]) + tail + trap(it.get("trap")) + extra)


def turns_html(turns):
    return "".join(f'<p lang="de"><b>{e(u["who"])}:</b> {e(u["text"])}</p>' for u in turns)


def wholab(turns):
    return lambda b: f'<b class="who">{e(who_of(turns, b, "Hören"))}</b>'


p = [hsec("h1", 1, "짧은 글 다섯 개", HOEREN1, "각 1회"), ctx(H["t1"].get("instruction"))]
for x, (tx, mine, ht) in enumerate(zip(H["t1"]["texts"], HOEREN1["texts"], HT["t1"]["texts"]), 1):
    nos = [i["no"] for i in tx["items"]]
    p.append(f'<h3 class="txt">Text {x} · {e(mine["scene"])} <small>{nos[0]}–{nos[-1]}번</small></h3>'
             + full("대본 보기", f'<p class="meta" lang="de">{e(ht["scene"])}</p>' + turns_html(ht["turns"])))
    for it, q in zip(mine["items"], tx["items"]):
        p.append(hcard(it, q, wholab(ht["turns"])))
SEC_H1 = "".join(p) + "</section>"

p = [hsec("h2", 2, HOEREN2["title"], HOEREN2, "2회"), ctx(H["t2"].get("context")),
     full("대본 전체 보기", turns_html(HT["t2"]["turns"]))]
for it, q in zip(HOEREN2["items"], H["t2"]["items"]):
    p.append(hcard(it, q, wholab(HT["t2"]["turns"])))
SEC_H2 = "".join(p) + "</section>"

spk = "".join(f"<li><b>{k}</b><span lang=\"de\">{e(v)}</span></li>" for k, v in SPK.items())
ex3h = H["t3"]["example"]
p = [hsec("h3", 3, HOEREN3["title"], HOEREN3, "1회"), ctx(H["t3"].get("context")),
     f'<ul class="spk">{spk}</ul>',
     f'<p class="note exnote">예시 0 · {de(ex3h["text"])} → {ex3h["answer"]} {de(SPK[ex3h["answer"]])}</p>',
     full("대본 전체 보기", turns_html(HT["t3"]["turns"]))]
for it, q in zip(HOEREN3["items"], H["t3"]["items"]):
    head = f'<p class="pick">{de(q["text"])}</p><p class="tr">{e(it["stko"])}</p>'
    ans = f'<b>{it["ans"]}</b><i lang="de">{e(SPK[it["ans"]])}</i>'
    p.append(card(it["no"], ans, head, ft("hoeren", it["no"]) + "<h6>들은 내용</h6>" + quotes(it["basis"], wholab(HT["t3"]["turns"]))
                  + why(it["why"]) + trap(it.get("trap"))))
SEC_H3 = "".join(p) + "</section>"

p = [hsec("h4", 4, HOEREN4["title"], HOEREN4, "2회"), ctx(H["t4"].get("context")),
     full("대본 전체 보기", "".join(f'<p lang="de">{e(x)}</p>' for x in HT["t4"]["paragraphs"]))]
for it, q in zip(HOEREN4["items"], H["t4"]["items"]):
    p.append(hcard(it, q))
SEC_H4 = "".join(p) + "</section>"


# ---------- Schreiben ----------
def _tbl(rows, cls=""):
    return f'<table class="tbl {cls}"><tbody>' + "".join(f'<tr><td lang="de">{e(a)}</td><td>{e(b)}</td></tr>' for a, b in rows) + "</tbody></table>"


def dots(items):
    return '<ul class="dots">' + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"


blocks = [f'<section id="w"><h2><small>Schreiben</small>쓰기 · Teil 1–2</h2><p class="intro">{e(SCHREIBEN.get("intro") or G.SCHREIBEN_INTRO)}</p>']
for t, mine, ps in zip(S["tasks"], SCHREIBEN["tasks"], paras):
    model = "".join(f'<div class="mrow"><span class="lp">{e(lp)}</span><p lang="de">{e(x).replace(chr(10), "<br>")}</p><p class="tr">{e(k)}</p></div>'
                    for x, k, lp in zip(ps, mine["model_ko"], mine["lp"]))
    task_de = "".join(f"<p>{e(x)}</p>" for x in t["situation"])
    task_de += '<ul class="dots">' + "".join(f"<li>{e(x)}</li>" for x in t["points"]) + "</ul>"
    task_de += f"<p>{e(t['instruction'])}</p>"
    lps = "".join(f'<li><span class="n">{i}</span><div><p lang="de">{e(a)}</p><p class="tr">{e(b)}</p><p class="ex" lang="de">{e(c)}</p></div></li>'
                  for i, (a, b, c) in enumerate(mine["points"], 1))
    blocks.append(f"""<h3 class="task">Teil {t["no"]} · <span lang="de">{e(mine["title"])}</span> <small>{t["words"]}단어 이상 · 권장 {t["minutes"]}분</small></h3>
<p class="lead2">{e(mine["situation"])}</p>
<div class="box" lang="de"><h5>과제</h5>{task_de}</div>
<h4 class="sub3">{G.POINTS_TITLE[t["no"]]}</h4><ol class="lps">{lps}</ol>
<h4 class="sub3">자주 하는 실수</h4>{dots(mine["traps"])}
<h4 class="sub3">모범 답안 <small lang="de">{e(t["model"].get("label", ""))}</small></h4><div class="model">{model}</div>
<h4 class="sub3">쓸 수 있는 표현</h4>{_tbl(mine["redemittel"])}""")
blocks.append(f"""<h3>채점 기준</h3><table class="tbl crit"><tbody>{"".join(f'<tr><th lang="de">{e(a)}</th><td><b>{e(b)}</b><br>{e(c)}</td></tr>' for a, b, c in G.SCHREIBEN_CRITERIA)}</tbody></table>
<p class="note">{e(G.SCHREIBEN_NOTE)}</p></section>""")
SEC_W = "".join(blocks)


# ---------- Sprechen ----------
GS = G.SPRECHEN
sp1, sp2 = SPRECHEN["t1"], SPRECHEN["t2"]


def h3sp(k):
    return f'<h3 class="task">Teil {k} · <span lang="de">{e(GS["names"][k - 1])}</span> <small>{GS["meta"][k - 1]}</small></h3>'


M = [f'<section id="m"><h2><small>Sprechen</small>말하기 · {e(GS["head"])}</h2><p class="intro">{e(GS["intro"])}</p>']
ablauf = ('<table class="tbl abl"><tbody>' + "".join(f'<tr><th lang="de">{e(a)}</th><td><b>{e(b)}</b><br>{e(c)}</td></tr>' for a, b, c in GS["t1"]["ablauf"])
          + "</tbody></table>")
themen = ""
for v, th in zip(SP["vortrag"], sp1["themen"]):
    rows = "".join(f'<tr><th><span class="n">{i}</span></th><td><p lang="de" class="pt">{e(pt)}</p><p class="tr">{e(pk)}</p>'
                   f'<p lang="de" class="ex">{e(a)}</p><p class="tr">{e(b)}</p></td></tr>'
                   for i, (pt, pk, (a, b)) in enumerate(zip(v["points"], th["points_ko"], th["ideas"]), 1))
    themen += (f'<h4 class="sub3">{v["kandidat"]} · Thema {v["thema"]} · <span lang="de">{e(v["title"])}</span> <small>{e(th["ko"])}</small></h4>'
               f'<table class="tbl idea"><tbody>{rows}</tbody></table>')
M.append(h3sp(1) + f'<p class="lead2">{e(GS["t1"]["task"])}</p>' + ablauf
         + '<p class="note">주제 상자마다 지시문 세 개와, 각 지시문에 쓸 수 있는 예문입니다. 예문은 한두 문장이므로 실제 발표에서는 예와 근거를 더 붙여 약 1분을 채웁니다.</p>'
         + themen
         + '<h4 class="sub3">진행 요령</h4>' + dots(sp1.get("points", []) + GS["t1"]["points"])
         + f'<h4 class="sub3">모범 발표의 흐름 <small>시험지 19쪽</small></h4><p>{e(sp1["muster"])}</p>'
         + '<h4 class="sub3">이 시험의 주제로 할 수 있는 질문</h4>' + _tbl(sp1["fragen"])
         + '<h4 class="sub3">쓸 수 있는 표현</h4>' + _tbl(GS["t1"]["redemittel"]))
disk = SP["diskussion"]
steps = '<ol class="folien three">' + "".join(f'<li><b>{e(a)}</b><span lang="de">{e(b)}</span><em>{e(c)}</em></li>' for a, b, c in GS["t2"]["steps"]) + "</ol>"
stich = _tbl(list(zip(disk["stichpunkte"], sp2["stich_ko"])), "inbox")


def argcell(x):
    return "" if x is None else f'<p lang="de">{e(x[0])}</p><p class="tr">{e(x[1])}</p>'


args = ('<table class="tbl pc"><thead><tr><th>찬성 (dafür)</th><th>반대 (dagegen)</th></tr></thead><tbody>'
        + "".join(f"<tr><td>{argcell(a)}</td><td>{argcell(b)}</td></tr>" for a, b in itertools.zip_longest(sp2["pro"], sp2["contra"]))
        + "</tbody></table>")
M.append(h3sp(2) + f'<p class="lead2">{e(GS["t2"]["task"])}</p>'
         + f'<div class="box"><h5>토론 질문</h5><p class="frage2" lang="de">{e(disk["frage"])}</p><p class="tr">{e(sp2["ko"])}</p>'
         + '<h5>Stichpunkte</h5>' + stich + "</div>" + steps
         + '<h4 class="sub3">쓸 수 있는 근거</h4>' + args
         + '<h4 class="sub3">진행 요령</h4>' + dots(sp2.get("points", []) + GS["t2"]["points"])
         + f'<h4 class="sub3">모범 토론의 흐름 <small>시험지 19쪽</small></h4><p>{e(sp2["muster"])}</p>'
         + '<h4 class="sub3">쓸 수 있는 표현</h4>' + _tbl(GS["t2"]["redemittel"]))
M.append('<h3>시험관이 보는 것</h3><table class="tbl crit wide"><tbody>'
         + "".join(f'<tr><th lang="de">{e(a)}</th><td>{e(b)}</td></tr>' for a, b in GS["achten"]) + "</tbody></table>"
         + f'<p class="note">{e(GS["note"])}</p></section>')
SEC_M = "".join(M)


# ---------- 정답표 ----------
def krow(label, href, items, pre="a"):
    cells = "".join(f'<a href="#{pre}{n}"><span>{n}</span><b>{e(WORD.get(a, a))}</b></a>' for n, a in items)
    return f'<div class="krow"><h4><a href="{href}">{label}</a></h4><div class="kc">{cells}</div></div>'


def ks(items):
    return [(i["no"], i["answer"]) for i in items]


fallen = "".join(f'<tr><th><span class="ftc">{e(ko)}</span></th><td><span lang="de">{e(name)}</span><br>{e(desc)}</td></tr>' for _, ko, name, desc in G.FALLEN)
KEY = ('<section id="key"><h2><small>Lösungsschlüssel</small>정답표</h2><p class="intro">번호를 누르면 해설로 이동합니다. Lesen과 Hören은 번호가 각각 1번부터 시작합니다.</p>'
       + krow("Lesen Teil 1", "#l1", ks(L["t1"]["items"])) + krow("Lesen Teil 2", "#l2", ks(L["t2"]["items"]))
       + krow("Lesen Teil 3", "#l3", ks(L["t3"]["items"])) + krow("Lesen Teil 4", "#l4", ks(L["t4"]["items"]))
       + krow("Lesen Teil 5", "#l5", ks(L["t5"]["items"]))
       + krow("Hören Teil 1", "#h1", [x for t in H["t1"]["texts"] for x in ks(t["items"])], "ha")
       + krow("Hören Teil 2", "#h2", ks(H["t2"]["items"]), "ha") + krow("Hören Teil 3", "#h3", ks(H["t3"]["items"]), "ha")
       + krow("Hören Teil 4", "#h4", ks(H["t4"]["items"]), "ha")
       + """<table class="tbl pts"><thead><tr><th>모듈</th><th>구성</th><th>점수</th></tr></thead><tbody>
<tr><td>Lesen</td><td>30문항, 문항마다 같은 점수 (30문항 100점, 24문항 80점, 18문항 60점)</td><td>100점</td></tr>
<tr><td>Hören</td><td>30문항, 문항마다 같은 점수 (30문항 100점, 24문항 80점, 18문항 60점)</td><td>100점</td></tr>
<tr><td>Schreiben</td><td>Teil 1 60점 · Teil 2 40점</td><td>100점</td></tr>
<tr><td>Sprechen</td><td>Teil 1 48점 · Teil 2 40점 · Aussprache 12점</td><td>100점</td></tr>
</tbody></table><p class="note">모듈마다 100점 만점에 60점 이상이면 합격입니다. Lesen과 Hören은 30문항 가운데 18문항을 맞히면 60점입니다. 네 모듈은 따로 채점하고, 떨어진 모듈만 다시 볼 수 있습니다.</p>"""
       + f'<details class="full fallen"><summary>함정 유형 여덟 가지 <small>문항마다 붙어 있는 표시의 뜻</small></summary><table class="tbl"><tbody>{fallen}</tbody></table></details></section>')

# Lesen과 Hören 번호가 겹치므로 Hören 카드의 id는 ha1…ha30
SEC_H = (SEC_H1 + SEC_H2 + SEC_H3 + SEC_H4).replace('<article class="card" id="a', '<article class="card" id="ha')

body_html = KEY + SEC_L1 + SEC_L2 + SEC_L3 + SEC_L4 + SEC_L5 + SEC_H + SEC_W + SEC_M
chars = set(body_html) | set(f"Goethe-Zertifikat B2 Modelltest {NR} 해설 SODA Lehrwerk Sophia Deutsch Akademie 정답 가리기 보기 목차 정답표 위로 다크 모드 켜기 끄기 켜짐 꺼짐 누르면 라이트로 바뀌어요 페이지로 돌아가기 근거와 함정 모범 답안 진행 요령 문항")
from fontTools import subset  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
cps = set(range(0x20, 0x7F)) | {ord(c) for c in chars if ord(c) >= 0x20}
f = TTFont(FONT)
o = subset.Options()
o.flavor = "woff"
o.layout_features = ["kern", "liga", "calt", "locl", "tnum", "ccmp", "mark", "mkmk"]
o.notdef_outline = True
ss = subset.Subsetter(o)
ss.populate(unicodes=sorted(cps))
ss.subset(f)
f.flavor = "woff"
buf = io.BytesIO()
f.save(buf)
FONT64 = base64.b64encode(buf.getvalue()).decode()
LOGO64 = base64.b64encode(open(os.path.join(APP, "digital-src", "logo-small.png"), "rb").read()).decode()
# 독일어 글씨체 SODA Deutsch(저장소의 assets/schrift/deutsch.css): 저장소용은 그 파일을 부르고, 오프라인판은 파일 안에 넣습니다
DEUTSCH = ('<link rel="stylesheet" href="../assets/schrift/deutsch.css">' if WEB else
           "<style>" + open(os.path.join(APP, "..", "assets", "schrift", "deutsch.css"), encoding="utf-8").read() + "</style>")
CSS = open(os.path.join(HERE, "style.css"), encoding="utf-8").read().replace("__FONT__", FONT64)
NAV = [("key", "정답표"), ("l1", "Lesen 1"), ("l2", "Lesen 2"), ("l3", "Lesen 3"), ("l4", "Lesen 4"), ("l5", "Lesen 5"),
       ("h1", "Hören 1"), ("h2", "Hören 2"), ("h3", "Hören 3"), ("h4", "Hören 4"), ("w", "Schreiben"), ("m", "Sprechen")]
nav = "".join(f'<a href="#{a}">{b}</a>' for a, b in NAV)
if WEB:
    back = (st.TOC_JS.replace("__HREF__", f"index.html#{N}").replace("목차로 돌아가기", f"Modelltest {NR} 페이지로 돌아가기")
            .replace("</svg>목차", f"</svg>Modelltest {NR}"))
    theme_js = st.THEME_JS.replace("__TOC__", back)
    EXTRA_HEAD = st.ANALYTICS_TAG
else:
    theme_js = st.THEME_JS.replace("__TOC__", "")
    EXTRA_HEAD = ""

page = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
{theme_js}
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#14181E">
<title>Goethe B2 Modelltest {NR} 해설 | SODA Modelltest</title>
{st.TITLE_JS}
{DEUTSCH}
<style>{CSS}</style>
{EXTRA_HEAD}<style id="soda-dark">{st.BUTTON_CSS}</style>
</head>
<body>
<header class="cover">
<div class="brand"><img src="data:image/png;base64,{LOGO64}" alt=""><b>Sophia Deutsch Akademie</b></div>
<p class="eyebrow">SODA Lehrwerk · Goethe-Zertifikat B2</p>
<h1>Modelltest {NR}</h1>
<p class="sub">해설</p>
<p class="lead">Lesen · Hören 60문항의 근거와 함정, Schreiben 모범 답안, Sprechen 진행 요령</p>
</header>
<nav class="nav" aria-label="목차"><div class="navin">{nav}<button type="button" id="hide" aria-pressed="false">정답 가리기</button></div></nav>
<main>{body_html}</main>
<footer class="foot"><span>© Sophia Deutsch Akademie · Goethe B2 Modelltest {NR} 해설</span><a href="#top" onclick="scrollTo(0,0);return false">위로</a></footer>
<script>
(function(){{
  var b=document.getElementById('hide'), d=document.body;
  b.addEventListener('click',function(){{
    var on=!d.classList.contains('hide'); d.classList.toggle('hide',on); b.setAttribute('aria-pressed',on?'true':'false');
    b.textContent=on?'정답 보기':'정답 가리기';
    document.querySelectorAll('.card.open').forEach(function(c){{c.classList.remove('open');}});
  }});
  document.addEventListener('click',function(ev){{
    if(!d.classList.contains('hide')) return;
    var c=ev.target.closest('.card'); if(c && !ev.target.closest('a')) c.classList.add('open');
  }});
}})();
</script>
</body>
</html>
"""
open(OUT, "w", encoding="utf-8").write(page)
print(OUT, os.path.getsize(OUT), "bytes,", len(cps), "glyphs")
if WEB:     # 저장소용: 검색용 태그와 sitemap.xml (tools/seo.py)
    subprocess.run([sys.executable, os.path.join(APP, "..", "tools", "seo.py"), OUT], check=True)
