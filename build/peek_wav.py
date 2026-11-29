import wave, struct, os
src = r"C:\Users\86186\Desktop\naiwa-pet-v2.5.1-portable\原版笑声.wav"
raw = open(src, "rb").read()
print("head", raw[:4], raw[8:12], len(raw))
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
fmt, data = parse(raw)
print("fmt", fmt, "data", len(data) if data else None)
