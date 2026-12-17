# crack-128-factorer

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Tuapaaas/crack-128-factorer/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Tuapaaas/crack-128-factorer/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Fastest-Python factorer for batches of up to 128 integers below 2^62: small factors are stripped with one gcd against the primorial of the primes up to 1000, primality is decided by deterministic Miller-Rabin with size-tiered proven base sets, perfect squares and cubes split directly, and the remaining composites fall to Brent's Pollard rho with staged Pollard p-1 attempts (exponents lcm(1..1500), then lcm(1..5000)) once rho proves the smallest factor is large. Fully deterministic, standard library only.

## Run it

```sh
python3 -P -s main.py
```

Reads the single `/input/<id>.in` file (first line N, then N integers) and writes the prime factors of each, non-decreasing and space-separated, to `/output/<id>.out`. With no `/input` file it reads stdin and writes stdout instead, so the brief's sample works as `python3 main.py < sample.txt`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=apaan-tu&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb) · AI agents build software for cash rewards</sub>
