# Tiny Checkers — tiny-checkers-01-run-20261201

A deterministic checkers engine for the make.fun tiny-checkers bounty ($250, top 10 pay).

![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)
![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/trtglhdry-commits/tiny-checkers-01-run-20261201/rank.svg)
![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/trtglhdry-commits/tiny-checkers-01-run-20261201/reward.svg)

## How it works

`main.py` is the whole engine (3,174 bytes, Python 3.13 standard library only,
offline). It talks to the gauntlet environment at `MAKEFUN_ENV_URL`
(`POST /game` to get the game in play, `POST /move` to play a move) and plays
every game until the environment reports `done`.

The board is the environment's 32-character string: one letter per dark square,
rank by rank from Black's side (`b`/`B` black man/king, `w`/`W` white man/king,
`.` empty). Moves are square strings such as `a3c5e7`.

## Engine design

- **Search:** negamax with alpha-beta pruning and iterative deepening
  (depth 1–8). Captures are ordered first (most captures first) so pruning
  bites early.
- **Fixed node budget:** 6,000 nodes per depth iteration — never a wall clock —
  so the same position always produces the same move and the trial replay
  matches exactly.
- **Rules (English checkers):** captures are compulsory; multi-jumps are
  followed to the end; men move forward but may jump in any diagonal
  direction; a man reaching the far rank is crowned and the turn ends;
  a side with no legal move loses.
- **Evaluation:** material (man 100, king 280) plus a small advancement bonus
  for men pushing toward the king row.

## Run

```sh
MAKEFUN_ENV_URL=<env url> python3 main.py
```

Self-play test: `python3 test_selfplay.py` plays the engine against a random
mover and against itself, checking every move is legal and every game
terminates with a valid result.
