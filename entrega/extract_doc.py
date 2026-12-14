import olefile
import re
import struct

path = r"C:\Users\Felipe Bortoto\Documents\GitHub\SmokeAhead\entrega\Modelo-Artigo-com-capa.doc"
ole = olefile.OleFileIO(path)
word = ole.openstream("WordDocument").read()
table = ole.openstream("1Table").read()

flags = struct.unpack_from("<H", word, 0x0A)[0]
print("flags", hex(flags))

# Try piece table at several offsets
candidates = []
for off in range(0x100, 0x400, 4):
    fc, lcb = struct.unpack_from("<II", word, off)
    if 0 < lcb < 50000 and 0 < fc < len(table):
        chunk = table[fc : fc + min(lcb, 40)]
        if chunk and chunk[0] in (0x01, 0x02):
            candidates.append((off, fc, lcb, chunk[:12].hex()))

print("candidates", len(candidates))
for c in candidates[:30]:
    print(c)

# Also dump utf16 readable from word stream using piece table if we find clxt 0x02
def try_extract(fc, lcb):
    clx = table[fc : fc + lcb]
    # find 0x02 Pcdt
    i = 0
    while i < len(clx):
        if clx[i] == 0x02 and i + 5 <= len(clx):
            lcb_plc = struct.unpack_from("<I", clx, i + 1)[0]
            plc = clx[i + 5 : i + 5 + lcb_plc]
            if len(plc) < 12:
                i += 1
                continue
            # n pieces: (lcb - 4) / 12?  (n+1)*4 + n*8 = lcb => 12n + 4 = lcb
            if (lcb_plc - 4) % 12 != 0:
                i += 1
                continue
            n = (lcb_plc - 4) // 12
            cps = [struct.unpack_from("<I", plc, j * 4)[0] for j in range(n + 1)]
            pcd_off = (n + 1) * 4
            texts = []
            for j in range(n):
                fc_pcd = struct.unpack_from("<I", plc, pcd_off + j * 8 + 2)[0]
                start, end = cps[j], cps[j + 1]
                length = end - start
                if fc_pcd & 0x40000000:
                    real = (fc_pcd & 0x3FFFFFFF) // 2
                    raw = word[real : real + length]
                    texts.append(raw.decode("cp1252", "replace"))
                else:
                    real = fc_pcd
                    raw = word[real : real + length * 2]
                    texts.append(raw.decode("utf-16le", "replace"))
            return n, "".join(texts)
        i += 1
    return None

for off, fc, lcb, _hx in candidates:
    result = try_extract(fc, lcb)
    if result:
        n, text = result
        print("HIT", hex(off), "pieces", n, "chars", len(text))
        out = r"C:\Users\Felipe Bortoto\Documents\GitHub\SmokeAhead\entrega\template-text.txt"
        open(out, "w", encoding="utf-8").write(text)
        print(text[:2500])
        break
