"""Factor batches of up to 128 integers below 2^62 into primes, fast.

Strategy: strip small prime factors with one gcd against the primorial of
the primes up to 1000, decide primality of the remainder with deterministic
Miller-Rabin (base sets tiered by size, proven for every value that can
occur here), split perfect squares/cubes directly, and crack the remaining
composites with Brent's variant of Pollard's rho (batched gcd, fixed
polynomial sequence, so runs are byte-identical). Once rho has run long
enough to prove the smallest factor is large, a Pollard p-1 attempt with
exponent lcm(1..1500), later extended to lcm(1..5000), often cracks it
first: the modular exponentiation runs in C and succeeds whenever the
order of 2 modulo a factor is smooth enough.
"""

import os
import sys
from math import gcd, isqrt, prod


def _small_primes(limit=1000):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            sieve[i * i:limit + 1:i] = b"\x00" * ((limit - i * i) // i + 1)
    return [i for i in range(2, limit + 1) if sieve[i]]


SMALL = _small_primes()
PRIMORIAL = prod(SMALL)


def _is_prime(m):
    """Deterministic primality for m with no prime factor <= 1000."""
    if m < 1000000:
        return True
    if m < 4759123141:
        bases = (2, 7, 61)
    elif m < 2152302898747:
        bases = (2, 3, 5, 7, 11)
    elif m < 3474749660383:
        bases = (2, 3, 5, 7, 11, 13)
    else:
        # Seven bases proven to decide every integer below 2^64.
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    d = m - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in bases:
        if a >= m:
            a %= m
            if a == 0:
                continue
        x = pow(a, d, m)
        if x == 1 or x == m - 1:
            continue
        for _ in range(s - 1):
            x = x * x % m
            if x == m - 1:
                break
        else:
            return False
    return True


_P1_STAGES = None


def _p1_stages():
    """(rho phase, exponent ratio) pairs for staged Pollard p-1 attempts.

    The cumulative exponents are lcm(1..1500) and lcm(1..5000); each stage
    raises the previous residue to the ratio, so no work is repeated.
    Built lazily so easy inputs never pay for it.
    """
    global _P1_STAGES
    if _P1_STAGES is None:
        exponents = []
        for limit in (1500, 5000):
            parts = []
            for p in _small_primes(limit):
                power = p
                while power * p <= limit:
                    power *= p
                parts.append(power)
            exponents.append(prod(parts))
        _P1_STAGES = ((512, exponents[0]),
                      (8192, exponents[1] // exponents[0]))
    return _P1_STAGES


def _rho(n):
    """One nontrivial factor of composite n via Brent's Pollard rho."""
    stages = None
    stage = 0
    base = 2
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        while g == 1:
            if stage < 2 and r >= (512 if stage == 0 else 8192):
                if stages is None:
                    stages = _p1_stages()
                base = pow(base, stages[stage][1], n)
                stage += 1
                g = gcd(base - 1, n)
                if 1 < g < n:
                    return g
                g = 1
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r:
                ys = y
                lim = 256 if r - k > 256 else r - k
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                if g > 1:
                    break
                k += 256
            r <<= 1
        if g < n:
            return g
        # The batch caught every factor at once; replay it step by step.
        g = 1
        while g == 1:
            ys = (ys * ys + c) % n
            g = gcd(x - ys, n)
        if g < n:
            return g
        c += 1


def _factor_rest(m, out):
    """Append the prime factors of m (no factor <= 1000) to out."""
    stack = [m]
    while stack:
        v = stack.pop()
        if v == 1:
            continue
        root = isqrt(v)
        if root * root == v:
            stack.append(root)
            stack.append(root)
            continue
        if _is_prime(v):
            out.append(v)
            continue
        # A prime cube would waste rho iterations; spot it directly.
        guess = round(v ** (1.0 / 3.0))
        for cand in (guess - 2, guess - 1, guess, guess + 1, guess + 2):
            if cand > 1 and cand * cand * cand == v:
                stack.append(cand)
                stack.append(cand)
                stack.append(cand)
                break
        else:
            d = _rho(v)
            stack.append(d)
            stack.append(v // d)


def factor(n):
    """Sorted list of the prime factors of n, with multiplicity."""
    out = []
    g = gcd(n, PRIMORIAL)
    if g > 1:
        rem = g
        for p in SMALL:
            if rem == 1:
                break
            if p * p > rem:
                while n % rem == 0:
                    out.append(rem)
                    n //= rem
                rem = 1
                break
            if rem % p == 0:
                rem //= p
                while n % p == 0:
                    out.append(p)
                    n //= p
        if rem > 1:
            while n % rem == 0:
                out.append(rem)
                n //= rem
    if n > 1:
        _factor_rest(n, out)
    out.sort()
    return out


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    count = nums[0]
    cache = {}
    lines = []
    for x in nums[1:1 + count]:
        facs = cache.get(x)
        if facs is None:
            facs = factor(x)
            cache[x] = facs
        lines.append(" ".join(map(str, facs)))
    return ("\n".join(lines) + "\n").encode()


def main():
    try:
        names = [name for name in os.listdir("/input")
                 if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join("/input", name), "rb") as handle:
            data = handle.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", name[:-3] + ".out"), "wb") as handle:
            handle.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
