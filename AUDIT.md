# Independent audit of collatz-m-cycles (m ≤ 111)

Audit of [LeeMarshall1113/collatz-m-cycles](https://github.com/LeeMarshall1113/collatz-m-cycles) at `main` = `4c5dfaf`,
rebuilt from scratch and checked in December 2026. Result: **the m ≤ 111 theorem checks**, with the two small build
changes listed below. **The Collatz conjecture is not proved by this work**, and the audit does not claim it is.

## What is proved (machine-checked by Lean's kernel)

```lean
theorem Collatz.Gelfond.main_statement_111_barina_only
    (hX : ∀ n, 0 < n → n ≤ 2 ^ 71 → Collatz.Reaches Collatz.T n 1) :
    ∀ x p, 0 < x → 0 < p → Collatz.T^[p] x = x → x ≠ 1 → x ≠ 2 →
      112 ≤ Collatz.numLocalMin x p
```

In words: *if* every number up to 2^71 reaches 1, then every Collatz cycle other than the trivial one (1, 2) has at
least 112 local minima. So no cycle has m ≤ 111 local minima. Here `T n = n/2` for even n and `(3n+1)/2` for odd n.

Checks run (all passed):

| Check | Result |
|---|---|
| `lake build Collatz Collatz.Gelfond.Main` (whole project) | built, no errors |
| grep for `sorry`, `native_decide`, `axiom` in the sources | none |
| `scripts/AxiomAudit.lean` (every `Collatz` declaration) | 64,120 declarations: only `propext`, `Classical.choice`, `Quot.sound` |
| same, importing `Collatz.Gelfond.Main` | 64,363 declarations: only those three |
| `scripts/Statement.lean` (m = 101 … 111 statements) | only those three |
| [`audit/AuditCheck111.lean`](audit/AuditCheck111.lean) (auditor's own restatement, own `T`, checked `= Collatz.T` by `rfl`) | only those three |

The root count is 16 more than the README's 64,104: these are exactly the 16 declarations added by the m = 102 split
below.

## What is assumed (not proved here)

* **`hX`, Bařina's computation**: every `0 < n ≤ 2^71` reaches 1 (D. Bařina, *J. Supercomput.* 81 (2025), art. 810).
  It enters as a hypothesis of the theorem, not as an axiom, and is not re-verified.
* **Lean 4 `v4.35.0-rc3`, Mathlib, and the kernel** are trusted, as for any Lean proof. The proofs use
  `decide +kernel` heavily (kernel evaluation), not `native_decide`.
* The older theorem `no_111_cycle_2_71` additionally takes `RhinBound` as a hypothesis; the Barina-only theorem
  above does not.

## What is not covered

* Cycles with 112 or more local minima.
* Divergent trajectories (numbers that grow forever). Cycle bounds say nothing about these.
* Hence the Collatz conjecture remains open.

## Changes made to build it (branch `audit-build`)

1. **Import cycle removed.** On `main`, `Collatz.lean` imports `Collatz.Gelfond.Main`, which imports `Collatz.NoRhin`,
   which imports `Collatz`. That is a cycle, so `lake build Collatz` cannot succeed as published. The line was added in
   `ed225a8`; the commit before it (`bd80b94`) built cleanly per its message. Fix used here: drop that line from
   `Collatz.lean` and build `Collatz.Gelfond.Main` as its own target.
2. **m = 102 split for memory.** `MCycle102Data` needed about 15 GB in one Lean process. Its certificate check was
   split into `MCycle102Shapes` and `MCycle102Certs1..7`, joined with the repo's own `certsOK_append`. `data102` and
   `no_102_cycle_of_floor` are unchanged.

Neither change alters any theorem statement.

## How it was run

* Locally (Apple Silicon, 16 GB): 193 of 1,925 modules built one at a time under a RAM guard, including all of
  m = 102. All passed.
* Full build on free GitHub Actions runners: [`.github/workflows/sharded.yml`](.github/workflows/sharded.yml) splits
  the build into 7 waves of 20 runners ([`ci/plan.py`](ci/plan.py) assigns modules), then a final job rebuilds the
  project from the wave outputs and runs every check above. Run
  [49712727013](https://github.com/gowthamsolletiAX/collatz-m-cycles/actions/runs/49712727013): 141 shard jobs and
  the final job passed, about 8 hours wall-clock.

## Reproduce

Fastest: fork this repo, push the `audit-build` branch, and the `sharded-build` workflow runs by itself (free for
public repos). The `final` job's log shows the results.

Locally (needs [elan](https://github.com/leanprover/elan) and time; build serially if RAM is under ~32 GB):

```sh
git clone -b audit-build https://github.com/gowthamsolletiAX/collatz-m-cycles
cd collatz-m-cycles
lake exe cache get
lake build Collatz Collatz.Gelfond.Main
lake env lean scripts/AxiomAudit.lean
lake env lean scripts/Statement.lean
lake env lean audit/AuditCheck111.lean
```
