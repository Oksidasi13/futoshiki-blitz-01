# Futoshiki Blitz — queue-propagation bitmask solver with hidden singles

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Oksidasi13/futoshiki-blitz-01/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Oksidasi13/futoshiki-blitz-01/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fast Futoshiki solver in a single `main.py` (Python 3.13, standard library
only), for the [make.fun bounty](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989):
batches of 1–32 puzzles, grid sizes 4×4 to 8×8, each with givens and
inequality clues, every puzzle uniquely solvable.

## Approach

- Each cell's possible values are a bitmask (bit `v-1` = value `v`).
- Queue-driven propagation: a cell reduced to one value removes it from its
  row and column; each inequality `a < b` trims `a` below `b`'s largest
  remaining value and `b` above `a`'s smallest, carrying bounds through
  empty cells and along inequality chains.
- Hidden singles: a value that fits in only one cell of a row or column is
  assigned there, detected with once/twice bitmask counting. Only rows and
  columns touched since the last scan are rescanned.
- Branching picks the cell scoring fewest remaining values weighted by its
  inequality degree (2 per value, −1 per inequality), trying values in
  ascending order on a copied domain list.

## Running

In grading it reads the single batch file in `$MAKEFUN_INPUT_DIR`
(default `/input`) and writes the solved grids to `$MAKEFUN_OUTPUT_DIR`
(default `/output`) under the same basename with a `.out` extension.
Run by hand with no input directory, it reads the batch from standard
input and writes the grids to standard output:

```sh
python3 -P -s main.py < sample.txt
```

## License

MIT — see [LICENSE](LICENSE).
