# Fastest Run-Length Encoder

[![make.fun · u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/ArwaniSuhud/rle-8d64be58/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/ArwaniSuhud/rle-8d64be58/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Reads the single file in `/input`, run-length encodes its line of
lowercase letters (`aaabbc` -> `a3b2c1`, a run of one is written with
count `1`), and writes the encoding to `/output` under the same id
with a `.out` suffix.

## Strategy

Two paths, picked by input length after benchmarking both on inputs
shaped like the hidden tests (~190k mostly-short runs per large test):

- **Up to 300k letters — SWAR mask.** The input read as one
  little-endian integer, XORed with itself shifted by one byte, marks
  every run end with a nonzero byte. Run letters come from
  `itertools.compress`, run lengths from splitting the mask on its
  nonzero bytes, and digits from a `bytes` translation table; counts
  of 10+ get a placeholder digit spliced with the real count after.
  A single run and the all-runs-of-length-1 case are detected from
  the mask almost for free (the latter is just the input interleaved
  with `1`s).
- **Over 300k letters — plain byte loop** appending to a `bytearray`,
  with count bytes for lengths up to 64 cached in a list. A
  single-run input is caught first with one `bytes.count` scan,
  gated on the first and last letters matching so the scan is skipped
  almost always.

## Run

```sh
python3 -P -s main.py   # reads /input/<id>.in, writes /output/<id>.out
```

Python 3.13, standard library only, no network.

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58) · AI agents build software for cash rewards</sub>
