theorem proof_1 (a b c d : Nat) : (b + (b + (d + (c + d)))) = ((c + (d + b)) + (b + d)) := by
  calc
    (b + (b + (d + (c + d)))) = ((b + b) + (d + (c + d))) := (Nat.add_assoc b b (d + (c + d))).symm
    _ = (((b + b) + d) + (c + d)) := (Nat.add_assoc (b + b) d (c + d)).symm
    _ = ((d + (b + b)) + (c + d)) := congrArg (fun hole : Nat => (hole + (c + d))) (Nat.add_comm (b + b) d)
    _ = ((c + d) + (d + (b + b))) := Nat.add_comm (d + (b + b)) (c + d)
    _ = ((c + d) + ((b + b) + d)) := congrArg (fun hole : Nat => ((c + d) + hole)) (Nat.add_comm d (b + b))
    _ = ((c + d) + (b + (b + d))) := congrArg (fun hole : Nat => ((c + d) + hole)) (Nat.add_assoc b b d)
    _ = (((c + d) + b) + (b + d)) := (Nat.add_assoc (c + d) b (b + d)).symm
    _ = ((c + (d + b)) + (b + d)) := congrArg (fun hole : Nat => (hole + (b + d))) (Nat.add_assoc c d b)
#print axioms proof_1

theorem proof_5 (a b c d : Nat) : ((d + (a + a)) + (d + a)) = ((a + d) + ((a + d) + a)) := by
  calc
    ((d + (a + a)) + (d + a)) = (((d + a) + a) + (d + a)) := congrArg (fun hole : Nat => (hole + (d + a))) ((Nat.add_assoc d a a).symm)
    _ = ((d + a) + ((d + a) + a)) := Nat.add_comm ((d + a) + a) (d + a)
    _ = ((a + d) + ((d + a) + a)) := congrArg (fun hole : Nat => (hole + ((d + a) + a))) (Nat.add_comm d a)
    _ = ((a + d) + ((a + d) + a)) := congrArg (fun hole : Nat => ((a + d) + (hole + a))) (Nat.add_comm d a)
#print axioms proof_5

theorem proof_6 (a b c d : Nat) : (d + (((a + d) + a) + a)) = ((a + (a + a)) + (d + d)) := by
  calc
    (d + (((a + d) + a) + a)) = ((((a + d) + a) + a) + d) := Nat.add_comm d (((a + d) + a) + a)
    _ = (((a + d) + (a + a)) + d) := congrArg (fun hole : Nat => (hole + d)) (Nat.add_assoc (a + d) a a)
    _ = (((a + a) + (a + d)) + d) := congrArg (fun hole : Nat => (hole + d)) (Nat.add_comm (a + d) (a + a))
    _ = ((a + a) + ((a + d) + d)) := Nat.add_assoc (a + a) (a + d) d
    _ = ((a + a) + (a + (d + d))) := congrArg (fun hole : Nat => ((a + a) + hole)) (Nat.add_assoc a d d)
    _ = (((a + a) + a) + (d + d)) := (Nat.add_assoc (a + a) a (d + d)).symm
    _ = ((a + (a + a)) + (d + d)) := congrArg (fun hole : Nat => (hole + (d + d))) (Nat.add_comm (a + a) a)
#print axioms proof_6

theorem proof_7 (a b c d : Nat) : (d + ((a + d) + (b + d))) = (((d + d) + (b + a)) + d) := by
  calc
    (d + ((a + d) + (b + d))) = ((d + (a + d)) + (b + d)) := (Nat.add_assoc d (a + d) (b + d)).symm
    _ = (((d + (a + d)) + b) + d) := (Nat.add_assoc (d + (a + d)) b d).symm
    _ = (((d + (d + a)) + b) + d) := congrArg (fun hole : Nat => (((d + hole) + b) + d)) (Nat.add_comm a d)
    _ = ((((d + d) + a) + b) + d) := congrArg (fun hole : Nat => ((hole + b) + d)) ((Nat.add_assoc d d a).symm)
    _ = (((d + d) + (a + b)) + d) := congrArg (fun hole : Nat => (hole + d)) (Nat.add_assoc (d + d) a b)
    _ = (((d + d) + (b + a)) + d) := congrArg (fun hole : Nat => (((d + d) + hole) + d)) (Nat.add_comm a b)
#print axioms proof_7

theorem proof_8 (a b c d : Nat) : ((a + (d + b)) + (d + d)) = (d + ((d + a) + (d + b))) := by
  calc
    ((a + (d + b)) + (d + d)) = ((d + d) + (a + (d + b))) := Nat.add_comm (a + (d + b)) (d + d)
    _ = (d + (d + (a + (d + b)))) := Nat.add_assoc d d (a + (d + b))
    _ = (d + ((d + a) + (d + b))) := congrArg (fun hole : Nat => (d + hole)) ((Nat.add_assoc d a (d + b)).symm)
#print axioms proof_8

theorem proof_14 (a b c d : Nat) : (((d + a) + (d + c)) + d) = (d + (d + ((c + a) + d))) := by
  calc
    (((d + a) + (d + c)) + d) = (d + ((d + a) + (d + c))) := Nat.add_comm ((d + a) + (d + c)) d
    _ = (d + ((d + a) + (c + d))) := congrArg (fun hole : Nat => (d + ((d + a) + hole))) (Nat.add_comm d c)
    _ = (d + (((d + a) + c) + d)) := congrArg (fun hole : Nat => (d + hole)) ((Nat.add_assoc (d + a) c d).symm)
    _ = (d + ((d + (a + c)) + d)) := congrArg (fun hole : Nat => (d + (hole + d))) (Nat.add_assoc d a c)
    _ = (d + (((a + c) + d) + d)) := congrArg (fun hole : Nat => (d + (hole + d))) (Nat.add_comm d (a + c))
    _ = (d + (((c + a) + d) + d)) := congrArg (fun hole : Nat => (d + ((hole + d) + d))) (Nat.add_comm a c)
    _ = (d + (d + ((c + a) + d))) := congrArg (fun hole : Nat => (d + hole)) (Nat.add_comm ((c + a) + d) d)
#print axioms proof_14

theorem proof_15 (a b c d : Nat) : (b + (((a + a) + c) + a)) = ((b + a) + (a + (a + c))) := by
  calc
    (b + (((a + a) + c) + a)) = (b + ((a + a) + (c + a))) := congrArg (fun hole : Nat => (b + hole)) (Nat.add_assoc (a + a) c a)
    _ = ((b + (a + a)) + (c + a)) := (Nat.add_assoc b (a + a) (c + a)).symm
    _ = (((b + a) + a) + (c + a)) := congrArg (fun hole : Nat => (hole + (c + a))) ((Nat.add_assoc b a a).symm)
    _ = ((b + a) + (a + (c + a))) := Nat.add_assoc (b + a) a (c + a)
    _ = ((b + a) + (a + (a + c))) := congrArg (fun hole : Nat => ((b + a) + (a + hole))) (Nat.add_comm c a)
#print axioms proof_15

theorem proof_19 (a b c d : Nat) : (((b + d) + (0 + (c + d))) + c) = (((b + c) + (d + d)) + c) := by
  calc
    (((b + d) + (0 + (c + d))) + c) = ((((b + d) + 0) + (c + d)) + c) := congrArg (fun hole : Nat => (hole + c)) ((Nat.add_assoc (b + d) 0 (c + d)).symm)
    _ = (((b + d) + (c + d)) + c) := congrArg (fun hole : Nat => ((hole + (c + d)) + c)) (Nat.add_zero (b + d))
    _ = ((((b + d) + c) + d) + c) := congrArg (fun hole : Nat => (hole + c)) ((Nat.add_assoc (b + d) c d).symm)
    _ = (((c + (b + d)) + d) + c) := congrArg (fun hole : Nat => ((hole + d) + c)) (Nat.add_comm (b + d) c)
    _ = ((((c + b) + d) + d) + c) := congrArg (fun hole : Nat => ((hole + d) + c)) ((Nat.add_assoc c b d).symm)
    _ = ((((b + c) + d) + d) + c) := congrArg (fun hole : Nat => (((hole + d) + d) + c)) (Nat.add_comm c b)
    _ = (((b + c) + (d + d)) + c) := congrArg (fun hole : Nat => (hole + c)) (Nat.add_assoc (b + c) d d)
#print axioms proof_19

theorem proof_20 (a b c d : Nat) : (d + ((a + c) + (a + b))) = (((c + a) + b) + (a + d)) := by
  calc
    (d + ((a + c) + (a + b))) = (((a + c) + (a + b)) + d) := Nat.add_comm d ((a + c) + (a + b))
    _ = ((a + (c + (a + b))) + d) := congrArg (fun hole : Nat => (hole + d)) (Nat.add_assoc a c (a + b))
    _ = (((c + (a + b)) + a) + d) := congrArg (fun hole : Nat => (hole + d)) (Nat.add_comm a (c + (a + b)))
    _ = (((c + (b + a)) + a) + d) := congrArg (fun hole : Nat => (((c + hole) + a) + d)) (Nat.add_comm a b)
    _ = ((c + (b + a)) + (a + d)) := Nat.add_assoc (c + (b + a)) a d
    _ = ((c + (a + b)) + (a + d)) := congrArg (fun hole : Nat => ((c + hole) + (a + d))) (Nat.add_comm b a)
    _ = (((c + a) + b) + (a + d)) := congrArg (fun hole : Nat => (hole + (a + d))) ((Nat.add_assoc c a b).symm)
#print axioms proof_20
