#!/usr/bin/env python3
"""음원이 준비된 Modelltest를 엽니다.

python3 digital-src/open-test.py 8 9     # 앱 폴더(goethe-b2/)에서. 음원 길이가 audio.json에 있거나 음원 저장소가 옆에 있어야 합니다

하는 일: PDF를 앱 폴더로, mtN.json을 data/로 옮기고(git mv), validate.py · build-digital.py · build-index.py와 저장소의
tools/add-sprechen-links.py · add-paper-submit.py · seo.py를 차례로 실행합니다. 이미 연 회차를 적으면 페이지만 다시 만듭니다.
그다음 순서는 in-arbeit/README.md에 있습니다.
"""
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
ROOT = os.path.dirname(APP)
sys.path.insert(0, HERE)
import audiolib  # noqa: E402


def main():
    neu = sorted(map(int, sys.argv[1:]))
    for n in neu:   # 먼저 확인하고, 다 있으면 옮깁니다
        audiolib.durations(n, APP)
        for a, b in ((f"digital-src/in-arbeit/Goethe B2 Modelltest {n}.pdf", f"Goethe B2 Modelltest {n}.pdf"), (f"digital-src/in-arbeit/mt{n}.json", f"digital-src/data/mt{n}.json")):
            if not any(os.path.exists(os.path.join(APP, p)) for p in (a, b)):
                sys.exit(f"없음: {a}")
    for n in neu:
        for a, b in ((f"digital-src/in-arbeit/Goethe B2 Modelltest {n}.pdf", f"Goethe B2 Modelltest {n}.pdf"), (f"digital-src/in-arbeit/mt{n}.json", f"digital-src/data/mt{n}.json")):
            if os.path.exists(os.path.join(APP, a)):
                subprocess.run(["git", "mv", a, b], check=True, cwd=APP)
    lauf = lambda *a, ort=APP: subprocess.run([sys.executable, *a], check=True, cwd=ort)
    lauf("digital-src/validate.py", *sorted(glob.glob(os.path.join(HERE, "data", "mt*.json"))))
    lauf("digital-src/build-digital.py")
    lauf("digital-src/build-index.py")
    lauf("tools/add-sprechen-links.py", ort=ROOT)
    lauf("tools/add-paper-submit.py", "goethe-b2", ort=ROOT)
    lauf("tools/seo.py", ort=ROOT)
    print("열림:", *neu)


if __name__ == "__main__":
    main()
