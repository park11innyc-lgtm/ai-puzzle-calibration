/-! Lean rung, Birthday Bash (Jane Street, Mar 2017).
P(all 365 days covered by n uniform birthdays) = Σ_k (-1)^k C(365,k) (365-k)^n / 365^n.
Kernel-checked claim: P(2286) < 1/2 < P(2287), so the minimum n is 2287.
Only the arithmetic is kernel-checked; the inclusion-exclusion formula is standard. -/

set_option maxRecDepth 100000

def chooseP (n k : Nat) : Nat := (List.range k).foldl (fun acc i => acc * (n - i) / (i + 1)) 1

def evenSum (n : Nat) : Nat :=
  (List.range 366).foldl (fun s k => if k % 2 == 0 then s + chooseP 365 k * (365 - k) ^ n else s) 0
def oddSum (n : Nat) : Nat :=
  (List.range 366).foldl (fun s k => if k % 2 == 1 then s + chooseP 365 k * (365 - k) ^ n else s) 0

-- sanity: chooseP is the binomial coefficient on a spot value
theorem choose_check : chooseP 365 2 = 66430 := by decide +kernel

theorem p2287_gt_half : 2 * oddSum 2287 + 365 ^ 2287 < 2 * evenSum 2287 := by decide +kernel
theorem p2286_lt_half : 2 * evenSum 2286 < 2 * oddSum 2286 + 365 ^ 2286 := by decide +kernel
