#!/usr/bin/env python3
"""Extract Beautiful UI copy-paste components from beautifului.dev RSC payload.

Usage: curl -s https://www.beautifului.dev/ | python3 extract.py [outdir]
Default outdir: ./components
"""
import json
import os
import re
import sys

def main():
    raw = sys.stdin.read()
    outdir = sys.argv[1] if len(sys.argv) > 1 else "components"
    os.makedirs(outdir, exist_ok=True)

    payloads = re.findall(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', raw)
    alltext = ""
    for p in payloads:
        try:
            alltext += json.loads(p) + "\n"
        except Exception:
            pass

    blocks = re.findall(
        r'([A-Za-z0-9]+):T[0-9a-f]+,\s*("use client";.*?)(?=\s+[A-Za-z0-9]+:T[0-9a-f]+,|\s*$)',
        alltext, re.S,
    )
    saved = []
    for ref, code in blocks:
        code = code.strip()
        if "export default function" not in code:
            continue
        m = re.search(r"export default function\s+(\w+)", code)
        if not m:
            continue
        name = m.group(1)
        code = code[: code.rfind("}") + 1]
        # strip trailing flight-data junk (e.g. " 2d:I[...]" after the block)
        junk = re.search(r"\n\n\s*\d*[A-Za-z0-9]*:[IT]\d*\[", code)
        if junk:
            code = code[: junk.start()] + "\n"
        # trim to last real function close
        closes = [mm.start() for mm in re.finditer(r"\n  \);\n\}\n", code)]
        if closes:
            code = code[: closes[-1] + len("\n  );\n}\n")]
        fname = f"{name}.tsx"
        with open(os.path.join(outdir, fname), "w") as f:
            f.write(code + "\n")
        saved.append((name, len(code)))
    print(f"saved {len(saved)} components to {outdir}")
    for n, sz in saved:
        print(f"  {n}.tsx  {sz}")

if __name__ == "__main__":
    main()
