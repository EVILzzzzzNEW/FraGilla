import json
import hashlib
import zipfile
import os

def main():
    with zipfile.ZipFile("work/FraGilla_delta.zip", "r") as zd:
        man = json.loads(zd.read("manifest.json").decode("utf-8"))
        lit = zd.read("literals.bin")

    lit_pos = 0
    h = hashlib.sha256()
    with open("work/FraGilla.apk", "rb") as fo, open("FraGilla.apk", "wb") as fn:
        for op in man["ops"]:
            if op[0] == 0:
                ln = op[1]
                chunk = lit[lit_pos:lit_pos + ln]
                lit_pos += ln
                fn.write(chunk)
                h.update(chunk)
            else:
                _, o_off, ln = op
                fo.seek(o_off)
                rem = ln
                while rem > 0:
                    c = fo.read(min(1024 * 1024, rem))
                    if not c:
                        raise RuntimeError("Unexpected EOF")
                    fn.write(c)
                    h.update(c)
                    rem -= len(c)

    if os.path.getsize("FraGilla.apk") != man["new_size"]:
        raise RuntimeError("Size mismatch")
    if h.hexdigest() != man["new_sha256"]:
        raise RuntimeError("SHA256 mismatch")
    print("Verified release asset SHA256:", h.hexdigest())

if __name__ == "__main__":
    main()
