theorem proof_1 (a b c d : Nat) : (b + (b + (d + (c + d)))) = ((c + (d + b)) + (b + d)) := by
  calc
    (b + (b + (d + (c + d)))) = ((b + (d + (c + d))) + b) := Nat.add_comm b (b + (d + (c + d)))
    _ = ((b + ((c + d) + d)) + b) := congrArg (fun hole : Nat => ((b + hole) + b)) (Nat.add_comm d (c + d))
    _ = (((b + (c + d)) + d) + b) := congrArg (fun hole : Nat => (hole + b)) ((Nat.add_assoc b (c + d) d).symm)
    _ = ((((c + d) + b) + d) + b) := congrArg (fun hole : Nat => ((hole + d) + b)) (Nat.add_comm b (c + d))
    _ = (((c + d) + b) + (d + b)) := Nat.add_assoc ((c + d) + b) d b
    _ = ((c + (d + b)) + (d + b)) := congrArg (fun hole : Nat => (hole + (d + b))) (Nat.add_assoc c d b)
    _ = ((c + (d + b)) + (b + d)) := congrArg (fun hole : Nat => ((c + (d + b)) + hole)) (Nat.add_comm d b)
#print axioms proof_1

theorem proof_5 (a b c d : Nat) : ((d + (a + a)) + (d + a)) = ((a + d) + ((a + d) + a)) := by
  calc
    ((d + (a + a)) + (d + a)) = (((d + a) + a) + (d + a)) := congrArg (fun hole : Nat => (hole + (d + a))) ((Nat.add_assoc d a a).symm)
    _ = (((a + d) + a) + (d + a)) := congrArg (fun hole : Nat => ((hole + a) + (d + a))) (Nat.add_comm d a)
    _ = ((a + d) + (a + (d + a))) := Nat.add_assoc (a + d) a (d + a)
    _ = ((a + d) + ((a + d) + a)) := congrArg (fun hole : Nat => ((a + d) + hole)) ((Nat.add_assoc a d a).symm)
#print axioms proof_5

theorem proof_6 (a b c d : Nat) : (d + (((a + d) + a) + a)) = ((a + (a + a)) + (d + d)) := by
  calc
    (d + (((a + d) + a) + a)) = ((((a + d) + a) + a) + d) := Nat.add_comm d (((a + d) + a) + a)
    _ = ((a + ((a + d) + a)) + d) := congrArg (fun hole : Nat => (hole + d)) (Nat.add_comm ((a + d) + a) a)
    _ = ((a + (a + (a + d))) + d) := congrArg (fun hole : Nat => ((a + hole) + d)) (Nat.add_comm (a + d) a)
    _ = ((a + ((a + a) + d)) + d) := congrArg (fun hole : Nat => ((a + hole) + d)) ((Nat.add_assoc a a d).symm)
    _ = (((a + (a + a)) + d) + d) := congrArg (fun hole : Nat => (hole + d)) ((Nat.add_assoc a (a + a) d).symm)
    _ = ((a + (a + a)) + (d + d)) := Nat.add_assoc (a + (a + a)) d d
#print axioms proof_6

theorem proof_8 (a b c d : Nat) : ((a + (d + b)) + (d + d)) = (d + ((d + a) + (d + b))) := by
  calc
    ((a + (d + b)) + (d + d)) = ((d + d) + (a + (d + b))) := Nat.add_comm (a + (d + b)) (d + d)
    _ = (d + (d + (a + (d + b)))) := Nat.add_assoc d d (a + (d + b))
    _ = (d + ((d + a) + (d + b))) := congrArg (fun hole : Nat => (d + hole)) ((Nat.add_assoc d a (d + b)).symm)
#print axioms proof_8

theorem proof_14 (a b c d : Nat) : (((d + a) + (d + c)) + d) = (d + (d + ((c + a) + d))) := by
  calc
    (((d + a) + (d + c)) + d) = (d + ((d + a) + (d + c))) := Nat.add_comm ((d + a) + (d + c)) d
    _ = (d + (d + (a + (d + c)))) := congrArg (fun hole : Nat => (d + hole)) (Nat.add_assoc d a (d + c))
    _ = (d + (d + ((a + d) + c))) := congrArg (fun hole : Nat => (d + (d + hole))) ((Nat.add_assoc a d c).symm)
    _ = (d + (d + (c + (a + d)))) := congrArg (fun hole : Nat => (d + (d + hole))) (Nat.add_comm (a + d) c)
    _ = (d + (d + ((c + a) + d))) := congrArg (fun hole : Nat => (d + (d + hole))) ((Nat.add_assoc c a d).symm)
#print axioms proof_14

theorem proof_15 (a b c d : Nat) : (b + (((a + a) + c) + a)) = ((b + a) + (a + (a + c))) := by
  calc
    (b + (((a + a) + c) + a)) = ((b + ((a + a) + c)) + a) := (Nat.add_assoc b ((a + a) + c) a).symm
    _ = ((b + (a + (a + c))) + a) := congrArg (fun hole : Nat => ((b + hole) + a)) (Nat.add_assoc a a c)
    _ = (((b + a) + (a + c)) + a) := congrArg (fun hole : Nat => (hole + a)) ((Nat.add_assoc b a (a + c)).symm)
    _ = ((b + a) + ((a + c) + a)) := Nat.add_assoc (b + a) (a + c) a
    _ = ((b + a) + (a + (a + c))) := congrArg (fun hole : Nat => ((b + a) + hole)) (Nat.add_comm (a + c) a)
#print axioms proof_15
