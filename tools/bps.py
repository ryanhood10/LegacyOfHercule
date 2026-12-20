"""BPS patches for the release (docs/release.md): create one from the base ROM and our built ROM, apply one, verify one.

    python -I tools/bps.py create BASE.gba TARGET.gba OUT.bps     write the patch (then applies it back and checks)
    python -I tools/bps.py apply  BASE.gba PATCH.bps OUT.gba      apply a patch (refuses a wrong base ROM)
    python -I tools/bps.py info   PATCH.bps                       sizes and the three CRC32s

Our own writer (Smart App Control blocks unsigned tools such as Flips here), from the public format (Flips' bps_spec.md):
"BPS1", varint source size, target size, metadata size (0), then actions, each a varint `kind | (length - 1) << 2`:
0 SourceRead (the base's bytes at the output's offset), 1 TargetRead (literal bytes follow), 2 SourceCopy (a signed
varint moves the source cursor, copy from the base), 3 TargetCopy (a signed varint moves the target cursor, copy from
output already written; overlapping, so a run). Varints are 7 bits a byte, the last byte has 0x80 set, and the value
drops by one after each byte that is not the last. The footer is three little-endian CRC32s: base, target, the patch
before them. The writer uses SourceRead where the bytes match the base at the same offset, TargetCopy for runs of one
byte (the 0xFF padding to 16 MiB), and TargetRead for the rest. A patch made here holds none of the base ROM's bytes
except where our code wrote them anew.
"""
import sys
import zlib

MAGIC = b"BPS1"
MIN_MATCH = 8          # a SourceRead shorter than this costs more than the literal bytes
MIN_RUN = 16           # a run of one byte this long becomes a TargetCopy


def varint(n):
    out = bytearray()
    while True:
        x = n & 0x7F
        n >>= 7
        if n == 0:
            out.append(0x80 | x)
            return bytes(out)
        out.append(x)
        n -= 1


def read_varint(b, i):
    data, shift = 0, 1
    while True:
        x = b[i]
        i += 1
        data += (x & 0x7F) * shift
        if x & 0x80:
            return data, i
        shift <<= 7
        data += shift


def signed(n):
    return varint((abs(n) << 1) | (1 if n < 0 else 0))


def create(src, dst):
    out = bytearray(MAGIC)
    out += varint(len(src)) + varint(len(dst)) + varint(0)
    n, i, lit = len(dst), 0, bytearray()
    tcur = 0                                    # the TargetCopy cursor (relative offsets)

    def flush():
        nonlocal lit
        if lit:
            out.extend(varint(1 | (len(lit) - 1) << 2))
            out.extend(lit)
            lit = bytearray()

    while i < n:
        # a match with the base at the same offset
        j = i
        while j < n and j < len(src) and src[j] == dst[j]:
            j += 1
        if j - i >= MIN_MATCH:
            flush()
            out += varint(0 | (j - i - 1) << 2)
            i = j
            continue
        # a run of one byte: write the byte once (literal), then TargetCopy it onwards
        j = i + 1
        while j < n and dst[j] == dst[i]:
            j += 1
        if j - i >= MIN_RUN:
            lit.append(dst[i])
            flush()
            start = i                           # copy from the byte just written, overlapping
            out += varint(3 | (j - i - 2) << 2) + signed(start - tcur)
            tcur = start + (j - i - 1)
            i = j
            continue
        lit.append(dst[i])
        i += 1
    flush()
    out += zlib.crc32(src).to_bytes(4, "little") + zlib.crc32(dst).to_bytes(4, "little")
    out += zlib.crc32(out).to_bytes(4, "little")
    return bytes(out)


def header(p):
    if p[:4] != MAGIC:
        raise ValueError("not a BPS patch")
    i = 4
    ssize, i = read_varint(p, i)
    tsize, i = read_varint(p, i)
    msize, i = read_varint(p, i)
    i += msize
    n = len(p)
    crcs = [int.from_bytes(p[n - 12 + 4 * k:n - 8 + 4 * k], "little") for k in range(3)]
    return ssize, tsize, i, crcs


def apply(src, p):
    ssize, tsize, i, (scrc, tcrc, pcrc) = header(p)
    if zlib.crc32(p[:-4]) != pcrc:
        raise ValueError("the patch file is damaged (its CRC32 does not match)")
    if len(src) != ssize or zlib.crc32(src) != scrc:
        raise ValueError("wrong base ROM: expected %d bytes, CRC32 %08x; got %d bytes, CRC32 %08x"
                         % (ssize, scrc, len(src), zlib.crc32(src)))
    out = bytearray()
    scur = tcur = 0
    end = len(p) - 12
    while i < end:
        v, i = read_varint(p, i)
        kind, length = v & 3, (v >> 2) + 1
        if kind == 0:
            o = len(out)
            out += src[o:o + length]
        elif kind == 1:
            out += p[i:i + length]
            i += length
        else:
            d, i = read_varint(p, i)
            d = -(d >> 1) if d & 1 else d >> 1
            if kind == 2:
                scur += d
                out += src[scur:scur + length]
                scur += length
            else:
                tcur += d
                for _ in range(length):         # byte by byte: the source may overlap the output
                    out.append(out[tcur])
                    tcur += 1
    if len(out) != tsize or zlib.crc32(out) != tcrc:
        raise ValueError("the result does not match the patch's target CRC32")
    return bytes(out)


def main(argv):
    if len(argv) >= 4 and argv[0] == "create":
        src, dst = open(argv[1], "rb").read(), open(argv[2], "rb").read()
        p = create(src, dst)
        if apply(src, p) != dst:
            raise SystemExit("self-check failed: the patch does not rebuild the target")
        open(argv[3], "wb").write(p)
        print("wrote %s: %d bytes (base %d, target %d bytes, target CRC32 %08x); applied back: identical"
              % (argv[3], len(p), len(src), len(dst), zlib.crc32(dst)))
    elif len(argv) >= 4 and argv[0] == "apply":
        out = apply(open(argv[1], "rb").read(), open(argv[2], "rb").read())
        open(argv[3], "wb").write(out)
        print("wrote %s: %d bytes, CRC32 %08x" % (argv[3], len(out), zlib.crc32(out)))
    elif len(argv) >= 2 and argv[0] == "info":
        p = open(argv[1], "rb").read()
        ssize, tsize, _, (scrc, tcrc, pcrc) = header(p)
        print("base %d bytes CRC32 %08x; target %d bytes CRC32 %08x; patch CRC32 %08x" % (ssize, scrc, tsize, tcrc, pcrc))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
