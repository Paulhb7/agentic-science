/-
Trusted audit program of the NAME mathematics verifier.

Run with `lean --run Audit.lean <args>` and a `LEAN_PATH` that contains the pinned
Mathlib build, the separately compiled reference statement and the compiled submission.

It loads two environments read-only, without running any initializer and without loading
environment extensions (`loadExts := false`), so no code from the submission is executed:

* the reference environment: `Statement` (the claim, proved by `sorry`) + its imports;
* the submission environment: the submitted proof modules + their imports.

It then reports, as one JSON object on stdout:

* whether `main_theorem` exists in both and is a `theorem` in the submission;
* whether its type (and universe parameters) is identical to the reference statement,
  and whether every auxiliary definition introduced by `Statement.lean` that the statement
  depends on is defined identically in the submission;
* the axioms the main theorem depends on, computed by walking the proof terms
  (the precomputed axiom tables stored in the submitted `.olean` files are ignored);
* every declaration introduced by the submission that is an `axiom`, an `opaque`,
  `unsafe`, or depends on an axiom outside the allowed list (e.g. `sorryAx`).

Usage:
  lean --run Audit.lean --main <Name> --statement-module <Mod> --proof-modules <A,B,...>
                        [--allowed propext,Classical.choice,Quot.sound]
-/
import Lean

open Lean

structure Args where
  main : Name := .anonymous
  statementModule : Name := .anonymous
  proofModules : Array Name := #[]
  allowed : Array Name := #[`propext, `Classical.choice, `Quot.sound]
  /-- Accept the auxiliary axioms that `native_decide` declares (`<thm>._native.…`). -/
  allowNative : Bool := false

def splitNames (s : String) : Array Name :=
  ((s.splitOn ",").filter (· ≠ "")).toArray.map String.toName

partial def parseArgs : List String → Args → Except String Args
  | [], a => .ok a
  | "--main" :: v :: rest, a => parseArgs rest { a with main := v.toName }
  | "--statement-module" :: v :: rest, a => parseArgs rest { a with statementModule := v.toName }
  | "--proof-modules" :: v :: rest, a => parseArgs rest { a with proofModules := splitNames v }
  | "--allowed" :: v :: rest, a => parseArgs rest { a with allowed := splitNames v }
  | "--allow-native" :: rest, a => parseArgs rest { a with allowNative := true }
  | x :: _, _ => .error s!"unknown argument: {x}"

def kindOf : ConstantInfo → String
  | .axiomInfo _ => "axiom"
  | .defnInfo _ => "def"
  | .thmInfo _ => "theorem"
  | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quot"
  | .inductInfo _ => "inductive"
  | .ctorInfo _ => "constructor"
  | .recInfo _ => "recursor"

/-- Axioms reachable from a set of roots, by walking types and values. A shared `visited`
set makes this linear in the size of the dependency cone. -/
structure AxState where
  visited : NameSet := {}
  axioms : NameSet := {}
  missing : NameSet := {}

partial def collectAx (env : Environment) (c : Name) : StateM AxState Unit := do
  if (← get).visited.contains c then return
  modify fun s => { s with visited := s.visited.insert c }
  let some ci := env.find? c
    | modify fun s => { s with missing := s.missing.insert c }
  let go (e : Expr) : StateM AxState Unit := e.getUsedConstants.forM (collectAx env)
  match ci with
  | .axiomInfo v => modify (fun s => { s with axioms := s.axioms.insert c }); go v.type
  | .defnInfo v => go v.type; go v.value
  | .thmInfo v => go v.type; go v.value
  | .opaqueInfo v => go v.type; go v.value
  | .quotInfo _ => pure ()
  | .ctorInfo v => go v.type
  | .recInfo v => go v.type
  | .inductInfo v => go v.type; v.ctors.forM (collectAx env)

def axiomsOf (env : Environment) (roots : Array Name) : Array Name × Array Name :=
  let (_, s) := (roots.forM (collectAx env)).run {}
  (s.axioms.toArray.qsort Name.lt, s.missing.toArray.qsort Name.lt)

def moduleOf (env : Environment) (n : Name) : Option Name := do
  let idx ← env.getModuleIdxFor? n
  env.header.moduleNames[idx.toNat]?

/-- Constants declared by the given modules, read from the per-module data of the header
(cheap), with a full scan of the constant map as a fallback. -/
def constantsOfModules (env : Environment) (mods : Array Name) : Array (Name × ConstantInfo) := Id.run do
  let names := env.header.moduleNames
  let data := env.header.moduleData
  if data.size == names.size then
    let mut out := #[]
    for i in [:names.size] do
      if mods.contains names[i]! then
        for n in data[i]!.constNames do
          if let some ci := env.find? n then
            out := out.push (n, ci)
    return out
  else
    return env.constants.map₁.fold (init := #[]) fun acc n ci =>
      match moduleOf env n with
      | some m => if mods.contains m then acc.push (n, ci) else acc
      | none => acc

/-- Structural comparison of a reference declaration with the submitted one. Expressions are
compared with `==` (alpha-equivalence: binder names are ignored, everything else must match). -/
def sameDecl (r s : ConstantInfo) (compareValue : Bool) : Option String :=
  if kindOf r != kindOf s then some s!"kind differs ({kindOf r} vs {kindOf s})"
  else if r.levelParams != s.levelParams then some "universe parameters differ"
  else if !(r.type == s.type) then some "type differs"
  else match r, s with
    | .defnInfo a, .defnInfo b =>
      if compareValue && !(a.value == b.value) then some "definition body differs"
      else if a.safety != b.safety then some "safety differs" else none
    | .opaqueInfo a, .opaqueInfo b =>
      if compareValue && !(a.value == b.value) then some "opaque body differs" else none
    | .inductInfo a, .inductInfo b =>
      if a.numParams != b.numParams || a.numIndices != b.numIndices || a.all != b.all ||
         a.ctors != b.ctors || a.isRec != b.isRec || a.isUnsafe != b.isUnsafe ||
         a.isReflexive != b.isReflexive || a.numNested != b.numNested
      then some "inductive type differs" else none
    | .ctorInfo a, .ctorInfo b =>
      if a.induct != b.induct || a.cidx != b.cidx || a.numParams != b.numParams ||
         a.numFields != b.numFields || a.isUnsafe != b.isUnsafe
      then some "constructor differs" else none
    | _, _ => none

def usedBy (ci : ConstantInfo) (withValue : Bool) : Array Name :=
  let fromType := ci.type.getUsedConstants
  let fromValue := if withValue then (ci.value? (allowOpaque := true)).map (·.getUsedConstants) |>.getD #[] else #[]
  let extra := match ci with
    | .inductInfo v => v.ctors.toArray
    | .ctorInfo v => #[v.induct]
    | _ => #[]
  fromType ++ fromValue ++ extra

/-- Compares every declaration of the statement module that the reference statement depends
on (transitively) with the declaration of the same name in the submission. -/
partial def compareStatementDeps (refEnv subEnv : Environment) (stmtMod : Name)
    (todo : List Name) (seen : NameSet) (acc : Array Json) : Array Json :=
  match todo with
  | [] => acc
  | n :: rest =>
    if seen.contains n || moduleOf refEnv n != some stmtMod then
      compareStatementDeps refEnv subEnv stmtMod rest (seen.insert n) acc
    else
      let seen := seen.insert n
      match refEnv.find? n with
      | none => compareStatementDeps refEnv subEnv stmtMod rest seen acc
      | some r =>
        let isThm := r matches .thmInfo _
        let acc := match subEnv.find? n with
          | none => acc.push (Json.mkObj [("name", toString n), ("problem", "missing in submission")])
          | some s => match sameDecl r s (compareValue := !isThm) with
            | some why => acc.push (Json.mkObj [("name", toString n), ("problem", why)])
            | none => acc
        let next := (usedBy r (withValue := !isThm)).toList
        compareStatementDeps refEnv subEnv stmtMod (next ++ rest) seen acc

/-- Auxiliary axiom generated by `native_decide` / `decide +native`. -/
def isNativeAux (n : Name) : Bool :=
  n.components.any (·.toString == "_native")

def Args.axiomOk (a : Args) (n : Name) : Bool :=
  a.allowed.contains n || (a.allowNative && isNativeAux n)

def namesJson (ns : Array Name) : Json := Json.arr (ns.map fun n => Json.str (toString n))

unsafe def run (a : Args) : IO Json := do
  initSearchPath (← findSysroot)
  let refEnv ← importModules #[{ module := a.statementModule }] {} (loadExts := false)
  let subEnv ← importModules (a.proofModules.map fun m => { module := m }) {} (loadExts := false)
  let main := a.main
  let refCi? := refEnv.find? main
  let subCi? := subEnv.find? main
  let refMod := refCi?.bind fun _ => moduleOf refEnv main
  let subMod := subCi?.bind fun _ => moduleOf subEnv main
  -- statement comparison
  let (typeMatch, mismatch) : Bool × String := match refCi?, subCi? with
    | some r, some s =>
      if !(r.type == s.type) then (false, "the type of the main theorem differs from Statement.lean")
      else if r.levelParams != s.levelParams then (false, "universe parameters differ from Statement.lean")
      else (true, "")
    | none, _ => (false, "main theorem not found in Statement.lean")
    | _, none => (false, "main theorem not found in the submitted files")
  let depProblems := match refCi? with
    | some r => compareStatementDeps refEnv subEnv a.statementModule (usedBy r false).toList {} #[]
    | none => #[]
  -- axioms of the main theorem (walking proof terms; no precomputed tables)
  let (mainAxioms, mainMissing) := axiomsOf subEnv #[main]
  -- audit of every declaration introduced by the submission
  let subDecls := constantsOfModules subEnv a.proofModules
  let mut bad : Array Json := #[]
  for (n, ci) in subDecls do
    let mut why : Array String := #[]
    if ci matches .axiomInfo _ then
      unless a.allowNative && isNativeAux n do why := why.push "declares an axiom"
    if ci matches .opaqueInfo _ then why := why.push "declares an opaque constant"
    if ci.isUnsafe then why := why.push "is unsafe"
    unless ci matches .axiomInfo _ do
      let (axs, _) := axiomsOf subEnv #[n]
      let extra := axs.filter (!a.axiomOk ·)
      unless extra.isEmpty do
        why := why.push s!"depends on non-standard axioms: {extra.toList}"
    unless why.isEmpty do
      bad := bad.push (Json.mkObj [("name", toString n), ("kind", kindOf ci),
        ("problems", Json.arr (why.map Json.str))])
  -- audit of the reference statement module (only the main theorem may use `sorry`)
  let stmtDecls := constantsOfModules refEnv #[a.statementModule]
  let mut stmtBad : Array Json := #[]
  for (n, ci) in stmtDecls do
    if n == main then continue
    let mut why : Array String := #[]
    if ci matches .axiomInfo _ then why := why.push "declares an axiom"
    if ci matches .opaqueInfo _ then why := why.push "declares an opaque constant"
    if ci.isUnsafe then why := why.push "is unsafe"
    unless ci matches .axiomInfo _ do
      let (axs, _) := axiomsOf refEnv #[n]
      let extra := axs.filter (!a.allowed.contains ·)
      unless extra.isEmpty do
        why := why.push s!"depends on non-standard axioms: {extra.toList}"
    unless why.isEmpty do
      stmtBad := stmtBad.push (Json.mkObj [("name", toString n), ("kind", kindOf ci),
        ("problems", Json.arr (why.map Json.str))])
  return Json.mkObj [
    ("main", toString main),
    ("reference_found", refCi?.isSome),
    ("reference_kind", (refCi?.map kindOf).getD ""),
    ("reference_module", (refMod.map toString).getD ""),
    ("submission_found", subCi?.isSome),
    ("submission_kind", (subCi?.map kindOf).getD ""),
    ("submission_module", (subMod.map toString).getD ""),
    ("submission_module_is_submitted", (subMod.map (a.proofModules.contains ·)).getD false),
    ("type_match", typeMatch),
    ("type_mismatch", mismatch),
    ("statement_dependency_problems", Json.arr depProblems),
    ("main_axioms", namesJson mainAxioms),
    ("main_missing_constants", namesJson mainMissing),
    ("submission_declarations", subDecls.size),
    ("submission_problems", Json.arr bad),
    ("statement_problems", Json.arr stmtBad)
  ]

unsafe def main (args : List String) : IO UInt32 := do
  match parseArgs args {} with
  | .error e => IO.eprintln e; return 2
  | .ok a =>
    if a.main.isAnonymous || a.statementModule.isAnonymous || a.proofModules.isEmpty then
      IO.eprintln "missing --main, --statement-module or --proof-modules"
      return 2
    let j ← run a
    IO.println j.compress
    return 0
