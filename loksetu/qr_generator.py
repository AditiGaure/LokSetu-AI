"""
Pure-Python QR Code Generator (Byte mode, Error Correction Level M, Versions 1-14)
with minimal PNG writer using only Python standard library (zlib + struct).
Used as a zero-dependency fallback when the external `qrcode` package is not installed.
"""

import struct
import zlib
from typing import List


# GF(256) with primitive polynomial 0x11D
_EXP = [0] * 512
_LOG = [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i] = _x
    _EXP[_i + 255] = _x
    _LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
del _i, _x


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _EXP[_LOG[a] + _LOG[b]]


def _rs_generator_poly(deg: int) -> List[int]:
    poly = [1]
    for i in range(deg):
        nxt = [0] * (len(poly) + 1)
        factor = _EXP[i]
        for j, coeff in enumerate(poly):
            nxt[j] ^= coeff
            nxt[j + 1] ^= _gf_mul(coeff, factor)
        poly = nxt
    return poly


def _rs_encode(data: List[int], ec_count: int) -> List[int]:
    gen = _rs_generator_poly(ec_count)
    res = list(data) + [0] * ec_count
    for i in range(len(data)):
        coef = res[i]
        if coef != 0:
            for j in range(1, len(gen)):
                res[i + j] ^= _gf_mul(gen[j], coef)
    return res[len(data):]


# Error Correction Level M tables for Versions 1..14:
# (total_codewords, ec_per_block, [(num_blocks, data_codewords_per_block), ...])
_EC_M_TABLE = {
    1:  (26,  10, [(1, 16)]),
    2:  (44,  16, [(1, 28)]),
    3:  (70,  26, [(1, 44)]),
    4:  (100, 18, [(2, 32)]),
    5:  (134, 24, [(2, 43)]),
    6:  (172, 16, [(4, 27)]),
    7:  (196, 18, [(4, 31)]),
    8:  (242, 22, [(2, 38), (2, 39)]),
    9:  (292, 22, [(3, 36), (2, 37)]),
    10: (346, 26, [(4, 43), (1, 44)]),
    11: (404, 30, [(1, 50), (4, 51)]),
    12: (466, 22, [(6, 36), (2, 37)]),
    13: (532, 22, [(8, 37), (1, 38)]),
    14: (581, 24, [(4, 40), (5, 41)]),
}

_ALIGNMENT_POS = {
    1: [],
    2: [6, 18],
    3: [6, 22],
    4: [6, 26],
    5: [6, 30],
    6: [6, 34],
    7: [6, 22, 38],
    8: [6, 24, 42],
    9: [6, 26, 46],
    10: [6, 28, 50],
    11: [6, 30, 54],
    12: [6, 32, 58],
    13: [6, 34, 62],
    14: [6, 26, 46, 66],
}


def _total_data_capacity(version: int) -> int:
    _, _, groups = _EC_M_TABLE[version]
    return sum(cnt * dc for cnt, dc in groups)


def _choose_version(byte_len: int) -> int:
    for v in range(1, 15):
        cc_bits = 8 if v <= 9 else 16
        header_bits = 4 + cc_bits
        needed_bytes = (header_bits + byte_len * 8 + 7) // 8
        if needed_bytes <= _total_data_capacity(v):
            return v
    raise ValueError("Payload too long for pure-Python QR encoder (max ~410 bytes).")


def _encode_data_codewords(payload: bytes, version: int) -> List[int]:
    cap = _total_data_capacity(version)
    bits: List[int] = []

    def push_bits(val: int, length: int) -> None:
        for b in range(length - 1, -1, -1):
            bits.append((val >> b) & 1)

    push_bits(0b0100, 4)  # Byte mode
    push_bits(len(payload), 8 if version <= 9 else 16)
    for byte in payload:
        push_bits(byte, 8)

    max_bits = cap * 8
    terminator = min(4, max_bits - len(bits))
    bits.extend([0] * terminator)
    while len(bits) % 8 != 0:
        bits.append(0)

    codewords = []
    for i in range(0, len(bits), 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        codewords.append(b)

    pad_bytes = [0xEC, 0x11]
    idx = 0
    while len(codewords) < cap:
        codewords.append(pad_bytes[idx % 2])
        idx += 1
    return codewords


def _interleave_codewords(data_cw: List[int], version: int) -> List[int]:
    _, ec_per_block, groups = _EC_M_TABLE[version]
    data_blocks: List[List[int]] = []
    ec_blocks: List[List[int]] = []
    offset = 0
    for count, dc in groups:
        for _ in range(count):
            blk = data_cw[offset:offset + dc]
            offset += dc
            data_blocks.append(blk)
            ec_blocks.append(_rs_encode(blk, ec_per_block))

    out: List[int] = []
    max_dc = max(len(b) for b in data_blocks)
    for i in range(max_dc):
        for b in data_blocks:
            if i < len(b):
                out.append(b[i])
    for i in range(ec_per_block):
        for b in ec_blocks:
            out.append(b[i])
    return out


def _build_matrix(version: int, final_cw: List[int]) -> List[List[int]]:
    size = version * 4 + 17
    grid = [[-1] * size for _ in range(size)]
    reserved = [[False] * size for _ in range(size)]

    def set_mod(r: int, c: int, val: int, lock: bool = True) -> None:
        grid[r][c] = val
        if lock:
            reserved[r][c] = True

    def place_finder(r0: int, c0: int) -> None:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = r0 + dr, c0 + dc
                if 0 <= r < size and 0 <= c < size:
                    if dr in (-1, 7) or dc in (-1, 7):
                        set_mod(r, c, 0)
                    elif dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4):
                        set_mod(r, c, 1)
                    else:
                        set_mod(r, c, 0)

    place_finder(0, 0)
    place_finder(0, size - 7)
    place_finder(size - 7, 0)

    # Timing patterns
    for i in range(8, size - 8):
        v = 1 if i % 2 == 0 else 0
        if not reserved[6][i]:
            set_mod(6, i, v)
        if not reserved[i][6]:
            set_mod(i, 6, v)

    # Alignment patterns
    coords = _ALIGNMENT_POS[version]
    for r0 in coords:
        for c0 in coords:
            if reserved[r0][c0]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    val = 1 if (abs(dr) == 2 or abs(dc) == 2 or (dr == 0 and dc == 0)) else 0
                    set_mod(r0 + dr, c0 + dc, val)

    # Dark module & reserve format info areas
    set_mod(size - 8, 8, 1)
    for i in range(9):
        if not reserved[8][i]:
            set_mod(8, i, 0)
        if not reserved[i][8]:
            set_mod(i, 8, 0)
    for i in range(8):
        if not reserved[8][size - 1 - i]:
            set_mod(8, size - 1 - i, 0)
        if not reserved[size - 1 - i][8]:
            set_mod(size - 1 - i, 8, 0)

    # Reserve version info if version >= 7
    if version >= 7:
        for r in range(6):
            for c in range(size - 11, size - 8):
                set_mod(r, c, 0)
                set_mod(c, r, 0)

    # Place data bits
    bits = []
    for cw in final_cw:
        for b in range(7, -1, -1):
            bits.append((cw >> b) & 1)

    bit_idx = 0
    col = size - 1
    upward = True
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if upward else range(size)
        for r in rows:
            for dc in (0, -1):
                c = col + dc
                if not reserved[r][c]:
                    bit = bits[bit_idx] if bit_idx < len(bits) else 0
                    bit_idx += 1
                    grid[r][c] = bit
        col -= 2
        upward = not upward

    # Mask 0: (r + c) % 2 == 0
    mask_id = 0
    for r in range(size):
        for c in range(size):
            if not reserved[r][c] and (r + c) % 2 == 0:
                grid[r][c] ^= 1

    # Format info for EC Level M (00) + Mask 0 (000) -> 5-bit data = 0b00000
    # Precomputed BCH(15,5) masked with 0x5412 for (M, 0): 0x5412 -> wait:
    # Let's compute BCH(15,5) cleanly!
    fmt_data = (0b00 << 3) | mask_id  # EC=M is 00
    d = fmt_data << 10
    gen = 0b10100110111
    for i in range(14, 9, -1):
        if (d >> i) & 1:
            d ^= gen << (i - 10)
    fmt = ((fmt_data << 10) | d) ^ 0x5412

    for i in range(6):
        b = (fmt >> (14 - i)) & 1
        grid[8][i] = b
        grid[size - 1 - i][8] = b
    grid[8][7] = (fmt >> 8) & 1
    grid[8][8] = (fmt >> 7) & 1
    grid[7][8] = (fmt >> 6) & 1
    for i in range(6):
        grid[5 - i][8] = (fmt >> (5 - i)) & 1
    for i in range(8):
        b = (fmt >> (7 - i)) & 1
        grid[8][size - 8 + i] = b
    grid[size - 7][8] = (fmt >> 8) & 1

    # Version info for version >= 7
    if version >= 7:
        v = version << 12
        v_gen = 0b1111100100101
        for i in range(17, 11, -1):
            if (v >> i) & 1:
                v ^= v_gen << (i - 12)
        ver_bits = (version << 12) | v
        for i in range(18):
            bit = (ver_bits >> i) & 1
            r = i // 3
            c = size - 11 + (i % 3)
            grid[r][c] = bit
            grid[c][r] = bit

    return grid


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def save_qr_png(text: str, out_path: str, scale: int = 8, border: int = 4) -> str:
    payload = text.encode("utf-8")
    version = _choose_version(len(payload))
    data_cw = _encode_data_codewords(payload, version)
    final_cw = _interleave_codewords(data_cw, version)
    matrix = _build_matrix(version, final_cw)

    dim = len(matrix)
    img_size = (dim + 2 * border) * scale

    raw_rows = bytearray()
    for y in range(img_size):
        raw_rows.append(0)  # PNG filter type 0
        mr = (y // scale) - border
        for x in range(img_size):
            mc = (x // scale) - border
            is_dark = (0 <= mr < dim and 0 <= mc < dim and matrix[mr][mc] == 1)
            raw_rows.append(15 if is_dark else 255)

    ihdr = struct.pack(">IIBBBBB", img_size, img_size, 8, 0, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), 9)
    png_bytes = b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", idat) + _png_chunk(b"IEND", b"")

    with open(out_path, "wb") as f:
        f.write(png_bytes)
    return out_path
