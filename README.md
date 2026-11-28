# Modular Hadamard matrices at every order divisible by four for moduli 17 and 19

This work is preserved in the [supporting research archive](https://github.com/4ndrxxs/formal-combinatorics/blob/main/archive/README.md#further-modular-hadamard-results). The related active repository addresses [Kuperberg’s Conjecture 5.1](https://github.com/4ndrxxs/kuperberg-modular-hadamard).

For each modulus $m$ in $\{17,19\}$ and every natural number $k$, there is a $4k$ by $4k$ integer sign matrix $H$ with $HH^{\mathsf T} \equiv 4kI \pmod m$. This includes every positive multiple of four and the empty matrix at $k=0$. The proofs verify finite starting matrices and extend them along arithmetic progressions.

| Modulus | Lean theorem | Read the proof |
| --- | --- | --- |
| 17 | `HadamardMod.seventeen_all_integer` | [Seventeen.lean](theorems/Seventeen.lean) |
| 19 | `HadamardMod.nineteen_all_integer` | [Nineteen.lean](theorems/Nineteen.lean) |

## Reproduce the proof

Install Python 3.8 or later, Git and the Lean toolchain manager [elan](https://github.com/leanprover/elan). Run the extractor from the repository root. It verifies the archive, all 674 entries in its checksum manifest and the two readable proof copies. It creates missing files under `formal-proof/` and reports a conflict if an existing file differs.

On Windows, run

```powershell
py -3 verify_certificate.py
```

On Linux or macOS, run

```sh
python3 verify_certificate.py
```

Add `--verify-only` to either command to check the package without extracting it. After extraction, the following commands work in PowerShell and in a POSIX shell.

```sh
cd formal-proof
lake exe cache get
lake build Quantum.Hadamard.Seventeen Quantum.Hadamard.Nineteen
lake env leanchecker -v Quantum.Hadamard.Seventeen
lake env leanchecker -v Quantum.Hadamard.Nineteen
```

The standalone project contains 670 Lean modules. Its toolchain file selects Lean 4.36.0 and its Lake manifest pins mathlib to `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`.

## Source

The certificate and endpoint files reproduce the published bytes from commit `1024b8d` of `4ndrxxs/formal-combinatorics`. The original project credits AI assistance with proofs and exposition. [Certificate in this repository](certificates/17-and-19-lean.zip) · [Original archive at the pinned commit](https://github.com/4ndrxxs/formal-combinatorics/blob/1024b8d59eca29300691c87cb92c1c1fa51940c6/certificates/17-and-19-lean.zip) · [Original project notes](https://github.com/4ndrxxs/formal-combinatorics/blob/1024b8d59eca29300691c87cb92c1c1fa51940c6/README.md)

Archive SHA-256

```text
6037bc6a41664c48594ed73bdf492deffc89c9c7d91f3b7c0bd71ae36ffb8642
```
