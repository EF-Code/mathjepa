theorem proof_3 (a b c d : Nat) : (((b + (b + b)) + (0 + c)) + b) = (b + (b + (c + (b + b)))) := by
  calc
    (((b + (b + b)) + (0 + c)) + b) = ((b + (b + b)) + ((0 + c) + b)) := Nat.add_assoc (b + (b + b)) (0 + c) b
    _ = (b + ((b + b) + ((0 + c) + b))) := Nat.add_assoc b (b + b) ((0 + c) + b)
    _ = (b + ((b + b) + (c + b))) := congrArg (fun hole : Nat => (b + ((b + b) + (hole + b)))) (Nat.zero_add c)
    _ = (b + (b + (b + (c + b)))) := congrArg (fun hole : Nat => (b + hole)) (Nat.add_assoc b b (c + b))
    _ = (b + (b + ((c + b) + b))) := congrArg (fun hole : Nat => (b + (b + hole))) (Nat.add_comm b (c + b))
    _ = (b + (b + (c + (b + b)))) := congrArg (fun hole : Nat => (b + (b + hole))) (Nat.add_assoc c b b)
#print axioms proof_3

theorem proof_5 (a b c d : Nat) : ((d + (a + a)) + (d + a)) = ((a + d) + ((a + d) + a)) := by
  calc
    ((d + (a + a)) + (d + a)) = ((d + a) + (d + (a + a))) := Nat.add_comm (d + (a + a)) (d + a)
    _ = ((d + a) + ((d + a) + a)) := congrArg (fun hole : Nat => ((d + a) + hole)) ((Nat.add_assoc d a a).symm)
    _ = ((d + a) + ((a + d) + a)) := congrArg (fun hole : Nat => ((d + a) + (hole + a))) (Nat.add_comm d a)
    _ = ((a + d) + ((a + d) + a)) := congrArg (fun hole : Nat => (hole + ((a + d) + a))) (Nat.add_comm d a)
#print axioms proof_5

theorem proof_14 (a b c d : Nat) : (((d + a) + (d + c)) + d) = (d + (d + ((c + a) + d))) := by
  calc
    (((d + a) + (d + c)) + d) = (d + ((d + a) + (d + c))) := Nat.add_comm ((d + a) + (d + c)) d
    _ = (d + (d + (a + (d + c)))) := congrArg (fun hole : Nat => (d + hole)) (Nat.add_assoc d a (d + c))
    _ = (d + (d + ((d + c) + a))) := congrArg (fun hole : Nat => (d + (d + hole))) (Nat.add_comm a (d + c))
    _ = (d + (d + (d + (c + a)))) := congrArg (fun hole : Nat => (d + (d + hole))) (Nat.add_assoc d c a)
    _ = (d + (d + ((c + a) + d))) := congrArg (fun hole : Nat => (d + (d + hole))) (Nat.add_comm d (c + a))
#print axioms proof_14

theorem proof_15 (a b c d : Nat) : (b + (((a + a) + c) + a)) = ((b + a) + (a + (a + c))) := by
  calc
    (b + (((a + a) + c) + a)) = ((b + ((a + a) + c)) + a) := (Nat.add_assoc b ((a + a) + c) a).symm
    _ = (a + (b + ((a + a) + c))) := Nat.add_comm (b + ((a + a) + c)) a
    _ = ((a + b) + ((a + a) + c)) := (Nat.add_assoc a b ((a + a) + c)).symm
    _ = ((a + b) + (a + (a + c))) := congrArg (fun hole : Nat => ((a + b) + hole)) (Nat.add_assoc a a c)
    _ = ((b + a) + (a + (a + c))) := congrArg (fun hole : Nat => (hole + (a + (a + c)))) (Nat.add_comm a b)
#print axioms proof_15

theorem proof_20 (a b c d : Nat) : (d + ((a + c) + (a + b))) = (((c + a) + b) + (a + d)) := by
  calc
    (d + ((a + c) + (a + b))) = (((a + c) + (a + b)) + d) := Nat.add_comm d ((a + c) + (a + b))
    _ = (((a + c) + (b + a)) + d) := congrArg (fun hole : Nat => (((a + c) + hole) + d)) (Nat.add_comm a b)
    _ = ((((a + c) + b) + a) + d) := congrArg (fun hole : Nat => (hole + d)) ((Nat.add_assoc (a + c) b a).symm)
    _ = (((a + c) + b) + (a + d)) := Nat.add_assoc ((a + c) + b) a d
    _ = (((c + a) + b) + (a + d)) := congrArg (fun hole : Nat => ((hole + b) + (a + d))) (Nat.add_comm a c)
#print axioms proof_20
