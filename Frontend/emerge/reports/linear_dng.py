"""Read the linear RAW image of a Samsung DNG: 12-bit, 3 colours, lossless JPEG.

The values are proportional to light. The phone has already combined its sensor
pixels into colours, but has applied no sharpening curve, contrast or 8-bit rounding.
"""
import struct
from pathlib import Path
import numba
import numpy as np

SIZE = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 9: 4, 10: 8, 12: 8}


def tags(b):
    offset = struct.unpack_from('<I', b, 4)[0]
    out = {}
    for i in range(struct.unpack_from('<H', b, offset)[0]):
        tag, kind, count = struct.unpack_from('<HHI', b, offset+2+12*i)
        at = offset+10+12*i
        if SIZE.get(kind, 1)*count > 4:
            at = struct.unpack_from('<I', b, at)[0]
        if kind in (3, 4):
            out[tag] = struct.unpack_from(f'<{count}{"H" if kind == 3 else "I"}', b, at)
        elif kind == 5:
            v = struct.unpack_from(f'<{2*count}I', b, at)
            out[tag] = tuple(p/q for p, q in zip(v[::2], v[1::2]))
    return out


@numba.njit(cache=False)
def decode(data, pos, height, width, lookup, restart, bits):
    out = np.zeros((height, width, 3), np.uint16)
    acc, have, left = 0, 0, restart
    first = True                                  # first line after a restart
    n = len(data)
    for y in range(height):
        for x in range(width):
            if left == 0:
                acc, have, left, first = 0, 0, restart, True
                while not (data[pos] == 0xff and 0xd0 <= data[pos+1] <= 0xd7):
                    pos += 1
                pos += 2
            for c in range(3):
                while have <= 40:
                    v = 0
                    if pos < n:
                        v = int(data[pos])
                        if v == 0xff:
                            if pos+1 < n and data[pos+1] == 0:
                                pos += 2
                            else:
                                v = 0             # marker: feed zeros, stay here
                        else:
                            pos += 1
                    acc = ((acc & 0xffffffffffff) << 8) | v
                    have += 8
                code = lookup[c, (acc >> (have-16)) & 0xffff]
                length, size = code >> 8, code & 255
                have -= length
                diff = 0
                if size:
                    diff = (acc >> (have-size)) & ((1 << size)-1)
                    have -= size
                    if diff < (1 << (size-1)):
                        diff -= (1 << size)-1
                if x:
                    base = int(out[y, x-1, c])
                elif first:
                    base = 1 << (bits-1)
                else:
                    base = int(out[y-1, x, c])
                out[y, x, c] = (base+diff) & 0xffff
            if x == width-1:
                first = False
            left -= 1
    return out


def read(path):
    """Upright image, float, 1.0 = sensor full scale, white-balanced."""
    b = Path(path).read_bytes()
    t = tags(b)
    assert t[262] == (34892,) and t[259] == (7,) and t[274] == (6,), 'Not the expected linear DNG'
    pos = t[273][0]+2
    lookup = np.zeros((3, 65536), np.int64)
    restart = -1
    while True:
        marker, length = struct.unpack_from('>HH', b, pos)
        body = b[pos+4:pos+2+length]
        if marker == 0xffc3:
            bits, height, width, planes = struct.unpack_from('>BHHB', body)
            assert planes == 3
        elif marker == 0xffc4:
            code, k = 0, 17
            for n in range(1, 17):
                for _ in range(body[n]):
                    lo = code << (16-n)
                    lookup[body[0] & 15, lo:lo+(1 << (16-n))] = (n << 8) | body[k]
                    code, k = code+1, k+1
                code <<= 1
        elif marker == 0xffdd:
            restart = struct.unpack('>H', body)[0]
        pos += 2+length
        if marker == 0xffda:
            assert body[-3] == 1, 'Only the left-neighbour predictor is implemented'
            break
    raw = decode(np.frombuffer(b[:t[273][0]+t[279][0]], np.uint8), pos, height, width, lookup, restart, bits)
    return np.rot90(raw, -1).astype(np.float32)/t[50717][0]/np.array(t[50728], np.float32)
