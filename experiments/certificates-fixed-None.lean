theorem proof_8 (a b c d : Nat) : ((a + (d + b)) + (d + d)) = (d + ((d + a) + (d + b))) := by
  calc
    ((a + (d + b)) + (d + d)) = ((d + d) + (a + (d + b))) := Nat.add_comm (a + (d + b)) (d + d)
    _ = (d + (d + (a + (d + b)))) := Nat.add_assoc d d (a + (d + b))
    _ = (d + ((d + a) + (d + b))) := congrArg (fun hole : Nat => (d + hole)) ((Nat.add_assoc d a (d + b)).symm)
#print axioms proof_8
