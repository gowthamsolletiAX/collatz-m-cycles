import Collatz.Gelfond.Main

/-! Auditor's own check of the repo110 headline (not from the repo). -/

def myT (n : ℕ) : ℕ := if n % 2 = 0 then n / 2 else (3 * n + 1) / 2
example : myT = Collatz.T := rfl

#check @Collatz.Gelfond.main_statement_111_barina_only
#print Collatz.numLocalMin
#print Collatz.Reaches

theorem audit_main_111
    (hX : ∀ n, 0 < n → n ≤ 2 ^ 71 → ∃ k, myT^[k] n = 1) :
    ∀ x p : ℕ, 0 < x → 0 < p → myT^[p] x = x → x ≠ 1 → x ≠ 2 →
      112 ≤ ((Finset.range p).filter
        (fun i => myT^[i] x % 2 = 1 ∧ myT^[i + p - 1] x % 2 = 0)).card :=
  Collatz.Gelfond.main_statement_111_barina_only hX

#print axioms audit_main_111
#print axioms Collatz.Gelfond.main_statement_111_barina_only
#print axioms Collatz.no_111_cycle_2_71
