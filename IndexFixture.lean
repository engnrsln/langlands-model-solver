namespace SolverSample
axiom assumptionA : 1 = 2
theorem dependent : 1 = 2 := assumptionA
theorem identity (n : Nat) : n = n := rfl
def doubles (n : Nat) := n+n
end SolverSample
#solver_index SolverSample.assumptionA SolverSample.dependent SolverSample.identity SolverSample.doubles
