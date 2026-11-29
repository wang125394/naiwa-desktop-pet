import wave, os, struct
def parse(raw):
    pos = 12; fmt = None; data = None
    while pos + 8 <= len(raw):
        cid = raw[pos:pos+4]; sz = struct.unpack("<I", raw[pos+4:pos+8])[0]
        body = raw[pos+8:pos+8+sz]
        if cid == b"fmt ":
            fmt = struct.unpack("<HHIIHH", body[:16])
        elif cid == b"data":
            data = body if sz and sz < 0x7FFFFFFF else raw[pos+8:]
            break
        pos += 8 + sz + (sz & 1)
    return fmt, data
for src, dst in {"build/new_whoosh.wav": "src/assets/whoosh.wav",
                 "build/new_ding.wav": "src/assets/ding.wav",
                 "build/new_step.wav": "src/assets/step.wav"}.items():
    raw = open(src, "rb").read()
    fmt, data = parse(raw)
    af, ch, sr, br, ba, bits = fmt
    w = wave.open(dst, "wb"); w.setnchannels(ch); w.setsampwidth(bits // 8); w.setframerate(sr)
    w.writeframes(data); w.close()
    r = wave.open(dst); print(dst, round(r.getnframes()/sr, 2), "s", os.path.getsize(dst))
