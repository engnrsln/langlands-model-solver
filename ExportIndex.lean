import Lean

open Lean Meta Elab Command

/-- Emit one JSON line per requested declaration in an already loaded environment. -/
elab "#solver_index " ids:ident+ : command => do
  for id in ids do
    let name ← resolveGlobalConstNoOverload id
    let info ← getConstInfo name
    let ax ← collectAxioms name
    let ranges ← findDeclarationRanges? name
    let line := ranges.map fun r => r.range.pos.line
    let ty ← liftTermElabM do pure (← ppExpr info.type).pretty
    let kind := match info with
      | .axiomInfo _ => "axiom"
      | .thmInfo _ => "theorem"
      | .defnInfo _ => "definition"
      | _ => "other"
    let deps := info.getUsedConstantsAsSet.toList.map toString
    let env ← getEnv
    let modName := match env.getModuleIdxFor? name with
      | some i => env.header.moduleNames[i.toNat]!
      | none => env.mainModule
    let record := Json.mkObj [
      ("name", toJson name.toString), ("kind", toJson kind),
      ("type", toJson ty), ("dependencies", toJson deps),
      ("axioms", toJson (ax.map toString)), ("line", toJson line),
      ("module", toJson modName.toString), ("lean", toJson Lean.versionString)]
    IO.println ("SOLVER_INDEX " ++ record.compress)
