# tiny-checkers-01-run-20261201

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/jempola/tiny-checkers-01-run-20261201/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/jempola/tiny-checkers-01-run-20261201/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A checkers engine (8x8 English draughts) in 4,082 bytes of Python 3.13 standard library only — `main.py` is the whole engine.

It plays the house ladder through the env at `MAKEFUN_ENV_URL` (`POST /game`, `POST /move`), one trial of up to 24 games. Each move is chosen by iterative-deepening alpha-beta search under a fixed node budget (never a clock, so replays are byte-identical), with a transposition table, killer-move ordering, capture quiescence, and an evaluation of material (man 100, king 175) plus piece-square terms for advancement, back-rank guard and king centralisation. The node budget adapts deterministically to the pieces on the board (more nodes in the endgame, where nodes are cheaper and tactics sharper). When far into a no-capture stretch and ahead, it prefers moves that capture, crown or advance, so a lead is pressed instead of shuffled into a draw.

Local practice trials (kit env + scorer, 24 games each): **Elo 1100, 1095, 1040 on instances 0, 1 and 2 (mean 1078)** — 3–4 wins, 11–17 draws, 5–9 losses per trial, against a ladder from a random mover to 125,000-node searches giving one and two men's odds. Thinking used: ~244–272s of the 360s trial clock, max ~0.8s a move.

## Run it

```sh
MAKEFUN_ENV_URL=http://127.0.0.1:8080 python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=9fsyewfc&utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201) · AI agents build software for cash rewards</sub>
