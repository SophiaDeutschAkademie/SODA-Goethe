#!/usr/bin/env python3
"""Goethe B2 Modelltest PDF의 Kommentar(20–21쪽), Hörtexte(22–24쪽), 말하기 과제(14–16쪽)를 mtN.json에 넣습니다.

python3 -I digital-src/erklaerung/pdf-texte.py . 1 2 3 4 5 6 7      (앱 폴더 goethe-b2/ 에서)

- mtN.json에 "kommentar", "hoertexte", "sprechen"을 넣거나 새로 씁니다. 다른 칸은 건드리지 않습니다.
- 세 칸은 해설(build.py)만 씁니다. build-digital.py는 시험 화면에 넣지 않습니다.
- 두 단 편집이라 왼쪽 단(x 0–297)을 다 읽고 오른쪽 단(x 297–595)을 읽습니다. 줄 끝 하이픈은 다음 줄이
  소문자로 시작할 때만 지웁니다(und·oder 앞은 남김). pdftotext(poppler)가 필요합니다.
"""
import json
import os
import re
import subprocess
import sys

APP = sys.argv[1]
NUMS = [int(x) for x in sys.argv[2:]]
PAGE_K, PAGE_H = (20, 21), (22, 23, 24)


def col(pdf, page, left):
    x, w = (0, 297) if left else (297, 298)
    out = subprocess.run(["pdftotext", "-f", str(page), "-l", str(page), "-x", str(x), "-y", "0", "-W", str(w), "-H", "842",
                          "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout
    return [ln.rstrip() for ln in out.splitlines()]


def full(pdf, page):
    out = subprocess.run(["pdftotext", "-f", str(page), "-l", str(page), "-layout", pdf, "-"],
                         capture_output=True, text=True, check=True).stdout
    return out.splitlines()


def join(lines):
    """줄을 이어 한 문단으로. 줄 끝 하이픈 처리."""
    s = ""
    for ln in (x.strip() for x in lines):
        if not ln:
            continue
        if not s:
            s = ln
        elif s.endswith("-") and not s.endswith(" -") and ln[:1].islower() and not re.match(r"(und|oder|bzw\.|sowie)\b", ln):
            s = s[:-1] + ln
        elif s.endswith("-") and not s.endswith(" -") and (ln[:1].isupper() or ln[:1].isdigit()):
            s = s + ln
        else:
            s = s + " " + ln
    return s


def bbox_lines(pdf, page, left):
    """좌표판(-bbox-layout)에서 한 단의 줄을 읽습니다. 글 덩어리가 바뀌는 줄 앞에는 '¶'를 붙입니다."""
    import html as _h
    out = subprocess.run(["pdftotext", "-f", str(page), "-l", str(page), "-bbox-layout", pdf, "-"],
                         capture_output=True, text=True, check=True).stdout
    res = []
    for b in re.finditer(r'<block xMin="([\d.]+)" yMin="[\d.]+" xMax="([\d.]+)"[^>]*>(.*?)</block>', out, re.S):
        cx = (float(b.group(1)) + float(b.group(2))) / 2
        if (cx < 297.5) != left:
            continue
        first = True
        for ln in re.findall(r"<line[^>]*>(.*?)</line>", b.group(3), re.S):
            t = " ".join(_h.unescape(w) for w in re.findall(r">([^<]*)</word>", ln)).strip()
            if not t or re.fullmatch(r"\d{1,2}", t):
                continue
            res.append(("¶" if first else "") + t)
            first = False
    return res


def body_lines(lines):
    """쪽 번호와 빈 줄 제거, 들여쓰기 제거."""
    out = []
    for ln in lines:
        t = ln.strip()
        if not t or re.fullmatch(r"\d{1,2}", t):
            continue
        out.append(t)
    return out


# ---------- Kommentar ----------
ITEM = re.compile(r"^(\d{1,2})\s+([a-hRF])\s+([PWAKINST])\s+(.*)$")
SEC = re.compile(r"^(Lesen|Hören), Teil (\d)(?:\s*·\s*(.*))?$")


FALLNAME = re.compile(r"^([PWAKINST]) (Paraphrase|Wortfalle|Erwartung|Konzession|Implikation|Negation|Sprecher|Textgrammatik)\b")


def kommentar(pdf):
    lines = []
    for p in PAGE_K:
        for left in (True, False):
            lines.append("<<SPALTE>>")      # 단이 바뀌면 이어 붙이지 않음
            lines += body_lines(col(pdf, p, left))
    # 첫 문단(두 단에 걸침)은 쪽 전체 글에서
    fl = [x.strip() for x in full(pdf, PAGE_K[0])]
    i0 = next(i for i, x in enumerate(fl) if x == "Kommentar")
    i1 = next(i for i, x in enumerate(fl) if x.startswith("Acht Fallentypen"))
    intro = join(fl[i0 + 1:i1])
    k = {"intro": intro, "fallen": {}, "lesen": {}, "hoeren": {}, "teile": {}, "anhang": []}
    part, cur, fall = None, None, None
    stop = False
    for ln in lines:
        if ln == "<<SPALTE>>":
            cur = fall = None
            if part == "fallen":
                part = None
            continue
        if ln.startswith("Textlängen im Vergleich"):
            stop = True
        if stop:
            k["anhang"].append(ln)
            continue
        m = SEC.match(ln)
        if m:
            part = "lesen" if m.group(1) == "Lesen" else "hoeren"
            k["teile"][f"{part}{m.group(2)}"] = (m.group(3) or "").strip()
            cur = fall = None
            continue
        if ln.startswith("Acht Fallentypen"):
            part = "fallen"
            continue
        m = FALLNAME.match(ln)
        if m:
            part, fall = "fallen", m.group(1)
            k["fallen"][fall] = [ln[2:]]
            continue
        if part == "fallen":
            if fall:
                k["fallen"][fall].append(ln)
            continue
        if part in ("lesen", "hoeren"):
            m = ITEM.match(ln)
            if m:
                cur = m.group(1)
                k[part][cur] = {"answer": m.group(2), "type": m.group(3), "note": [m.group(4)]}
            elif cur:
                k[part][cur]["note"].append(ln)
    for part in ("lesen", "hoeren"):
        for v in k[part].values():
            v["note"] = join(v["note"])
    k["fallen"] = {a: join(b) for a, b in k["fallen"].items()}
    return k


# ---------- Hörtexte ----------
SPEAKER = re.compile(r"^([A-ZÄÖÜ][\wÄÖÜäöüß.\-]*(?: [A-ZÄÖÜ][\wÄÖÜäöüß.\-]*)?):\s+(.*)$")
TEXTHEAD = re.compile(r"^(Beispiel|Text (\d))\s*·\s*(.+)$")


def speaker_labels(pdf):
    """말하는 사람 이름: PDF에서 본문과 떨어진 한 조각으로만 쓰인 'Name:' (pdftohtml -xml)."""
    import tempfile
    names = set()
    with tempfile.TemporaryDirectory() as tmp:
        for p in PAGE_H:
            base = os.path.join(tmp, f"p{p}")
            subprocess.run(["pdftohtml", "-xml", "-i", "-q", "-f", str(p), "-l", str(p), pdf, base], check=True)
            x = open(base + ".xml", encoding="utf-8").read()
            for t in re.findall(r"<text [^>]*>(.*?)</text>", x):
                t = re.sub(r"\s+", " ", re.sub(r"</?b>", "", t)).strip()
                m = re.fullmatch(r"([A-ZÄÖÜ][^:<>]{0,30}):", t)
                if m:
                    names.add(m.group(1))
    return names


LABELS = set()


def turns_of(lines):
    out = []
    for ln in lines:
        m = SPEAKER.match(ln)
        if m and m.group(1) in LABELS:
            out.append({"who": m.group(1), "lines": [m.group(2)]})
        elif out:
            out[-1]["lines"].append(ln)
        else:
            raise ValueError(f"말하는 사람 없이 시작: {ln}")
    return [{"who": t["who"], "text": join(t["lines"])} for t in out]


def paragraphs_of(raw, newblock=None):
    """말하는 사람이 없는 강연: 글 덩어리가 바뀌는 곳과 짧게 끝난 줄(문장 부호로 끝남)에서 문단을 나눕니다."""
    width = max((len(x.strip()) for x in raw), default=60)
    paras, cur = [], []
    for q, ln in enumerate(raw):
        t = ln.strip()
        if not t:
            continue
        if newblock and newblock[q] and cur and re.search(r"[.!?“\"]$", cur[-1]):
            paras.append(join(cur))
            cur = []
        cur.append(t)
        if len(t) < width * 0.72 and re.search(r"[.!?“\"]$", t):
            paras.append(join(cur))
            cur = []
    if cur:
        paras.append(join(cur))
    return paras


def hoertexte(pdf):
    LABELS.clear()
    LABELS.update(speaker_labels(pdf))
    raw = []
    for p in PAGE_H:
        raw += bbox_lines(pdf, p, True) + bbox_lines(pdf, p, False)
    # 줄 앞 '¶'는 강연 문단 나누기에만 쓰고, 나머지에서는 지웁니다
    lines = [x.lstrip("¶") for x in raw]
    marks = [x.startswith("¶") for x in raw]
    i = lines.index("Hörtexte")
    T4 = {}
    parts, cur = {}, None
    for j, ln in enumerate(lines[i + 1:], i + 1):
        m = re.match(r"^Hören, Teil (\d)$", ln)
        if m:
            cur = f"t{m.group(1)}"
            parts[cur] = []
            continue
        if cur:
            parts[cur].append(ln)
            if cur == "t4":
                T4[len(parts[cur]) - 1] = marks[j]

    def split_instr(ls):
        """지시문(첫 문단)은 'Zeit.'로 끝납니다."""
        for j, x in enumerate(ls):
            if x.endswith("Zeit.") or x == "Zeit.":
                return join(ls[:j + 1]), ls[j + 1:]
        raise ValueError("지시문 끝(Zeit.)을 찾지 못함")

    ht = {}
    instr, rest = split_instr(parts["t1"])
    blocks, cur = [], None
    for ln in rest:
        m = TEXTHEAD.match(ln)
        if m:
            cur = {"scene": m.group(3).strip(), "lines": []}
            blocks.append(cur)
        elif cur is not None:
            cur["lines"].append(ln)
    ex = blocks[0]
    ht["t1"] = {"instruction": instr,
                "example": {"scene": ex["scene"], "turns": turns_of(ex["lines"])},
                "texts": [{"scene": b["scene"], "turns": turns_of(b["lines"])} for b in blocks[1:]]}
    for t in ("t2", "t3"):
        instr, rest = split_instr(parts[t])
        ht[t] = {"instruction": instr, "turns": turns_of(rest)}
    instr, rest = split_instr(parts["t4"])
    off = len(parts["t4"]) - len(rest)
    ht["t4"] = {"instruction": instr, "paragraphs": paragraphs_of(rest, [T4.get(off + q, False) for q in range(len(rest))])}
    return ht


# ---------- Sprechen (14–16쪽) ----------
def page_lines(pdf, page):
    """좌표판에서 줄마다 (x, y, 글)."""
    import html as _h
    out = subprocess.run(["pdftotext", "-f", str(page), "-l", str(page), "-bbox-layout", pdf, "-"],
                         capture_output=True, text=True, check=True).stdout
    res = []
    for ln in re.finditer(r'<line xMin="([\d.]+)" yMin="([\d.]+)"[^>]*>(.*?)</line>', out, re.S):
        t = " ".join(_h.unescape(w) for w in re.findall(r">([^<]*)</word>", ln.group(3))).strip()
        if t and not re.fullmatch(r"(?:\S ){3,}\S", t):   # 세로로 찍힌 쪽 표시(n e h c e r p S)는 뺌
            res.append((float(ln.group(1)), float(ln.group(2)), t))
    return res


def themen(pdf, page):
    """한 쪽의 THEMA 1, THEMA 2 상자에서 번호 1–3의 지시문."""
    L = page_lines(pdf, page)
    xs = sorted(x for x, y, t in L if re.fullmatch(r"THEMA [12]", t))
    if len(xs) != 2:
        raise ValueError(f"{page}쪽: THEMA 상자를 찾지 못함")
    res = []
    for c, X in enumerate(xs):
        right = xs[1] if c == 0 else 600
        nums = sorted((y, t) for x, y, t in L if t in ("1", "2", "3") and abs(x - X) < 20)
        notiz = min(y for x, y, t in L if t == "NOTIZEN" and abs(x - X) < 20)
        pts = [[] for _ in nums]
        for x, y, t in sorted(L, key=lambda z: z[1]):
            if X + 12 < x < right - 5 and nums[0][0] - 4 <= y < notiz - 2 and t not in ("1", "2", "3"):
                k = max(i for i, (ny, _) in enumerate(nums) if y >= ny - 4)
                pts[k].append(t)
        res.append([join(p) for p in pts])
    return res


def sprechen(pdf, d):
    idx = d["index"]["sprechen"]
    a, b = themen(pdf, 14), themen(pdf, 15)
    vortrag = []
    for k, (kand, nr, pts) in enumerate([("A", 1, a[0]), ("A", 2, a[1]), ("B", 1, b[0]), ("B", 2, b[1])]):
        vortrag.append({"kandidat": kand, "thema": nr, "title": idx["vortrag"][k], "points": pts})
    L = page_lines(pdf, 16)
    y0 = next(y for x, y, t in L if t.startswith("SIE KÖNNEN DIESE STICHPUNKTE"))
    y1 = next(y for x, y, t in L if t == "Dafür")
    sp = [t for x, y, t in sorted(L, key=lambda z: (round(z[1] / 10), z[0])) if y0 + 5 < y < y1 - 5 and t != "…"]
    return {"vortrag": vortrag, "diskussion": {"frage": idx["diskussion"], "stichpunkte": sp}}


for n in NUMS:
    pdf = os.path.join(APP, f"Goethe B2 Modelltest {n}.pdf")
    path = os.path.join(APP, "digital-src", "data", f"mt{n}.json")
    raw = open(path, encoding="utf-8").read()
    d = json.loads(raw)
    _m = re.match(r"\{\n( +)\"", raw)                 # 원래 파일의 들여쓰기와 끝 줄바꿈을 그대로 둡니다
    indent, last_nl = (len(_m.group(1)) if _m else 2), raw.endswith("\n")
    d["kommentar"] = kommentar(pdf)
    d["hoertexte"] = hoertexte(pdf)
    d["sprechen"] = sprechen(pdf, d)
    # 정답 대조: Kommentar의 정답이 mtN.json과 같은지
    want = {}
    for t in ("t1", "t2", "t3", "t4", "t5"):
        for it in d["lesen"][t]["items"]:
            want[("lesen", it["no"])] = it["answer"]
    for t in ("t1",):
        for tx in d["hoeren"][t]["texts"]:
            for it in tx["items"]:
                want[("hoeren", it["no"])] = it["answer"]
    for t in ("t2", "t3", "t4"):
        for it in d["hoeren"][t]["items"]:
            want[("hoeren", it["no"])] = it["answer"]
    bad = [(p, no, v["answer"], want.get((p, no))) for p in ("lesen", "hoeren") for no, v in d["kommentar"][p].items()
           if want.get((p, no)) != v["answer"]]
    miss = [k for k in want if k[1] not in d["kommentar"][k[0]]]
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=indent)
        if last_nl:
            fh.write("\n")
    h = d["hoertexte"]
    print(f"mt{n}: Kommentar Lesen {len(d['kommentar']['lesen'])} · Hören {len(d['kommentar']['hoeren'])} · Fallen {''.join(d['kommentar']['fallen'])}"
          f" | Hören 1 Texte {len(h['t1']['texts'])} · t2 {len(h['t2']['turns'])} Beiträge · t3 {len(h['t3']['turns'])} · t4 {len(h['t4']['paragraphs'])} Absätze"
          + (f" | 정답 다름 {bad}" if bad else "") + (f" | Kommentar 없음 {miss}" if miss else ""))
