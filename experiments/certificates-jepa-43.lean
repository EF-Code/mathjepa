theorem proof_5 (a b c d : Nat) : ((d + (a + a)) + (d + a)) = ((a + d) + ((a + d) + a)) := by
  calc
    ((d + (a + a)) + (d + a)) = ((d + a) + (d + (a + a))) := Nat.add_comm (d + (a + a)) (d + a)
    _ = ((d + a) + ((d + a) + a)) := congrArg (fun hole : Nat => ((d + a) + hole)) ((Nat.add_assoc d a a).symm)
    _ = ((d + a) + ((a + d) + a)) := congrArg (fun hole : Nat => ((d + a) + (hole + a))) (Nat.add_comm d a)
    _ = ((a + d) + ((a + d) + a)) := congrArg (fun hole : Nat => (hole + ((a + d) + a))) (Nat.add_comm d a)
#print axioms proof_5

theorem proof_8 (a b c d : Nat) : ((a + (d + b)) + (d + d)) = (d + ((d + a) + (d + b))) := by
  calc
    ((a + (d + b)) + (d + d)) = ((d + d) + (a + (d + b))) := Nat.add_comm (a + (d + b)) (d + d)
    _ = (d + (d + (a + (d + b)))) := Nat.add_assoc d d (a + (d + b))
    _ = (d + ((d + a) + (d + b))) := congrArg (fun hole : Nat => (d + hole)) ((Nat.add_assoc d a (d + b)).symm)
#print axioms proof_8

theorem proof_11 (a b c d : Nat) : ((b + (0 + c)) + (d + (c + a))) = ((a + (c + d)) + (c + b)) := by
  calc
    ((b + (0 + c)) + (d + (c + a))) = ((d + (c + a)) + (b + (0 + c))) := Nat.add_comm (b + (0 + c)) (d + (c + a))
    _ = ((d + (c + a)) + (b + c)) := congrArg (fun hole : Nat => ((d + (c + a)) + (b + hole))) (Nat.zero_add c)
    _ = ((d + (c + a)) + (c + b)) := congrArg (fun hole : Nat => ((d + (c + a)) + hole)) (Nat.add_comm b c)
    _ = ((d + (a + c)) + (c + b)) := congrArg (fun hole : Nat => ((d + hole) + (c + b))) (Nat.add_comm c a)
    _ = (((a + c) + d) + (c + b)) := congrArg (fun hole : Nat => (hole + (c + b))) (Nat.add_comm d (a + c))
    _ = ((a + (c + d)) + (c + b)) := congrArg (fun hole : Nat => (hole + (c + b))) (Nat.add_assoc a c d)
#print axioms proof_11

theorem proof_12 (a b c d : Nat) : (((c + c) + c) + (c + (0 + b))) = ((c + (c + c)) + (b + c)) := by
  calc
    (((c + c) + c) + (c + (0 + b))) = ((c + (c + c)) + (c + (0 + b))) := congrArg (fun hole : Nat => (hole + (c + (0 + b)))) (Nat.add_assoc c c c)
    _ = ((c + (c + c)) + ((0 + b) + c)) := congrArg (fun hole : Nat => ((c + (c + c)) + hole)) (Nat.add_comm c (0 + b))
    _ = ((c + (c + c)) + (b + c)) := congrArg (fun hole : Nat => ((c + (c + c)) + (hole + c))) (Nat.zero_add b)
#print axioms proof_12

theorem proof_14 (a b c d : Nat) : (((d + a) + (d + c)) + d) = (d + (d + ((c + a) + d))) := by
  calc
    (((d + a) + (d + c)) + d) = (d + ((d + a) + (d + c))) := Nat.add_comm ((d + a) + (d + c)) d
    _ = (d + ((d + c) + (d + a))) := congrArg (fun hole : Nat => (d + hole)) (Nat.add_comm (d + a) (d + c))
    _ = (d + ((d + c) + (a + d))) := congrArg (fun hole : Nat => (d + ((d + c) + hole))) (Nat.add_comm d a)
    _ = (d + (d + (c + (a + d)))) := congrArg (fun hole : Nat => (d + hole)) (Nat.add_assoc d c (a + d))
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

theorem proof_17 (a b c d : Nat) : (((d + c) + b) + (c + (b + 0))) = ((c + b) + (c + (b + d))) := by
  calc
    (((d + c) + b) + (c + (b + 0))) = (((d + c) + b) + (c + b)) := congrArg (fun hole : Nat => (((d + c) + b) + (c + hole))) (Nat.add_zero b)
    _ = ((c + b) + ((d + c) + b)) := Nat.add_comm ((d + c) + b) (c + b)
    _ = ((c + b) + (b + (d + c))) := congrArg (fun hole : Nat => ((c + b) + hole)) (Nat.add_comm (d + c) b)
    _ = ((c + b) + (b + (c + d))) := congrArg (fun hole : Nat => ((c + b) + (b + hole))) (Nat.add_comm d c)
    _ = ((c + b) + ((b + c) + d)) := congrArg (fun hole : Nat => ((c + b) + hole)) ((Nat.add_assoc b c d).symm)
    _ = ((c + b) + ((c + b) + d)) := congrArg (fun hole : Nat => ((c + b) + (hole + d))) (Nat.add_comm b c)
    _ = ((c + b) + (c + (b + d))) := congrArg (fun hole : Nat => ((c + b) + hole)) (Nat.add_assoc c b d)
#print axioms proof_17

theorem proof_20 (a b c d : Nat) : (d + ((a + c) + (a + b))) = (((c + a) + b) + (a + d)) := by
  calc
    (d + ((a + c) + (a + b))) = (((a + c) + (a + b)) + d) := Nat.add_comm d ((a + c) + (a + b))
    _ = (((a + c) + (b + a)) + d) := congrArg (fun hole : Nat => (((a + c) + hole) + d)) (Nat.add_comm a b)
    _ = ((((a + c) + b) + a) + d) := congrArg (fun hole : Nat => (hole + d)) ((Nat.add_assoc (a + c) b a).symm)
    _ = (((a + c) + b) + (a + d)) := Nat.add_assoc ((a + c) + b) a d
    _ = (((c + a) + b) + (a + d)) := congrArg (fun hole : Nat => ((hole + b) + (a + d))) (Nat.add_comm a c)
#print axioms proof_20
