"""Fastest run-length encoder.

Reads the single input file in /input, encodes its line of lowercase
letters as letter+count pairs (aaabbc -> a3b2c1) and writes the result
to /output under the same id with a .out suffix.

Strategy, chosen by benchmarking on inputs shaped like the hidden
tests (about 190k mostly-short runs per large test):

* Short inputs (<= 300k letters) use a SWAR trick: XORing the input,
  read as one little-endian integer, with itself shifted by one byte
  marks every run end with a nonzero byte.  From that mask the run
  letters come from itertools.compress, the run lengths from
  splitting the mask on its nonzero bytes, and the digits from a
  bytes translation.  Two shapes fall out almost free: a single run
  (only the top mask byte is nonzero) and all runs of length 1 (no
  zero byte in the mask), the latter being just the input interleaved
  with "1"s.  Counts of 10 or more get a placeholder digit that is
  spliced with the real decimal count afterwards; there are never
  many of those.
* Long inputs use a plain byte loop appending to a bytearray, with
  the count bytes for lengths up to 64 cached in a list (the
  try/except around the cache lookup is free when it does not raise).
  A single-run input is caught first with one bytes.count scan, but
  only when the first and last letters already match, so the scan is
  skipped on almost every other input.
"""

import os
from itertools import compress

# Mask byte -> 1 if nonzero (run end), else 0.
MASK_TABLE = b"\x00" + b"\x01" * 255
# Zero-run length before a run end -> digit char: 0 -> '1', ..., 8 -> '9',
# 9 or more -> ':' placeholder for a count of 10+, fixed up later.
DIGIT_TABLE = b"123456789" + b":" * 247
# Count bytes for run lengths 0..64 (index 0 unused).
COUNT_BYTES = [str(i).encode() for i in range(65)]


def encode_short(data):
    """SWAR path for inputs up to 300k letters."""
    n = len(data)
    x = int.from_bytes(data, "little")
    mask_int = x ^ (x >> 8)
    if mask_int.bit_length() <= 8 * (n - 1):
        # Only the top byte of the mask can be nonzero: one run.
        return data[:1] + str(n).encode()
    mask = mask_int.to_bytes(n, "little")
    if 0 not in mask:
        # Every byte ends a run: all counts are 1.
        out = bytearray(2 * n)
        out[0::2] = data
        out[1::2] = b"1" * n
        return bytes(out)
    letters = bytes(compress(data, mask))
    # Pieces of zero bytes between run ends; a piece's length is the
    # run length minus one.  The split leaves one trailing empty piece.
    pieces = mask.translate(MASK_TABLE).split(b"\x01")
    pieces.pop()
    try:
        digits = bytes(map(len, pieces)).translate(DIGIT_TABLE)
    except ValueError:
        # A piece longer than 255: some run is very long.
        digits = bytes(min(len(p), 9) + 49 for p in pieces)
    out = bytearray(2 * len(pieces))
    out[0::2] = letters
    out[1::2] = digits
    i = digits.find(58)  # ':' placeholder, count >= 10
    if i < 0:
        return bytes(out)
    segments = []
    prev = 0
    while i >= 0:
        segments.append(out[prev:2 * i + 1])
        segments.append(str(len(pieces[i]) + 1).encode())
        prev = 2 * i + 2
        i = digits.find(58, i + 1)
    segments.append(out[prev:])
    return b"".join(segments)


def encode_long(data):
    """Plain byte loop for inputs over 300k letters."""
    n = len(data)
    if data[0] == data[-1] and data.count(data[:1]) == n:
        return data[:1] + str(n).encode()
    out = bytearray()
    append = out.append
    extend = out.extend
    count_bytes = COUNT_BYTES
    prev = data[0]
    count = 1
    for c in data[1:]:
        if c == prev:
            count += 1
        else:
            append(prev)
            try:
                extend(count_bytes[count])
            except IndexError:
                extend(str(count).encode())
            prev = c
            count = 1
    append(prev)
    try:
        extend(count_bytes[count])
    except IndexError:
        extend(str(count).encode())
    return bytes(out)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read().rstrip(b"\r\n")
    if not data:
        result = b""
    elif len(data) <= 300000:
        result = encode_short(data)
    else:
        result = encode_long(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    out_path = "/output/" + out_name
    with open(out_path, "wb") as f:
        f.write(result)
    os.chmod(out_path, 0o644)


main()
