theorem proof_0 (a b c d : Nat) : ((c + d) + (((a + a) + 0) + b)) = (a + ((a + (b + c)) + d)) := by
  calc
    ((c + d) + (((a + a) + 0) + b)) = ((c + d) + ((a + a) + b)) := congrArg (fun hole : Nat => ((c + d) + (hole + b))) (Nat.add_zero (a + a))
    _ = (c + (d + ((a + a) + b))) := Nat.add_assoc c d ((a + a) + b)
    _ = (c + (((a + a) + b) + d)) := congrArg (fun hole : Nat => (c + hole)) (Nat.add_comm d ((a + a) + b))
    _ = (c + ((a + (a + b)) + d)) := congrArg (fun hole : Nat => (c + (hole + d))) (Nat.add_assoc a a b)
    _ = (((a + (a + b)) + d) + c) := Nat.add_comm c ((a + (a + b)) + d)
    _ = ((a + (a + b)) + (d + c)) := Nat.add_assoc (a + (a + b)) d c
    _ = (a + ((a + b) + (d + c))) := Nat.add_assoc a (a + b) (d + c)
    _ = (a + ((a + b) + (c + d))) := congrArg (fun hole : Nat => (a + ((a + b) + hole))) (Nat.add_comm d c)
    _ = (a + (((a + b) + c) + d)) := congrArg (fun hole : Nat => (a + hole)) ((Nat.add_assoc (a + b) c d).symm)
    _ = (a + ((a + (b + c)) + d)) := congrArg (fun hole : Nat => (a + (hole + d))) (Nat.add_assoc a b c)
#print axioms proof_0

theorem proof_1 (a b c d : Nat) : (b + (b + (d + (c + d)))) = ((c + (d + b)) + (b + d)) := by
  calc
    (b + (b + (d + (c + d)))) = ((b + (d + (c + d))) + b) := Nat.add_comm b (b + (d + (c + d)))
    _ = (((d + (c + d)) + b) + b) := congrArg (fun hole : Nat => (hole + b)) (Nat.add_comm b (d + (c + d)))
    _ = ((((c + d) + d) + b) + b) := congrArg (fun hole : Nat => ((hole + b) + b)) (Nat.add_comm d (c + d))
    _ = (((c + d) + (d + b)) + b) := congrArg (fun hole : Nat => (hole + b)) (Nat.add_assoc (c + d) d b)
    _ = (((c + d) + (b + d)) + b) := congrArg (fun hole : Nat => (((c + d) + hole) + b)) (Nat.add_comm d b)
    _ = ((c + d) + ((b + d) + b)) := Nat.add_assoc (c + d) (b + d) b
    _ = ((c + d) + (b + (b + d))) := congrArg (fun hole : Nat => ((c + d) + hole)) (Nat.add_comm (b + d) b)
    _ = (((c + d) + b) + (b + d)) := (Nat.add_assoc (c + d) b (b + d)).symm
    _ = ((c + (d + b)) + (b + d)) := congrArg (fun hole : Nat => (hole + (b + d))) (Nat.add_assoc c d b)
#print axioms proof_1

theorem proof_2 (a b c d : Nat) : (((b + 0) + d) + (a + (b + d))) = (b + ((b + (a + d)) + d)) := by
  calc
    (((b + 0) + d) + (a + (b + d))) = ((b + 0) + (d + (a + (b + d)))) := Nat.add_assoc (b + 0) d (a + (b + d))
    _ = (b + (0 + (d + (a + (b + d))))) := Nat.add_assoc b 0 (d + (a + (b + d)))
    _ = (b + ((0 + d) + (a + (b + d)))) := congrArg (fun hole : Nat => (b + hole)) ((Nat.add_assoc 0 d (a + (b + d))).symm)
    _ = (b + ((a + (b + d)) + (0 + d))) := congrArg (fun hole : Nat => (b + hole)) (Nat.add_comm (0 + d) (a + (b + d)))
    _ = (b + ((a + (d + b)) + (0 + d))) := congrArg (fun hole : Nat => (b + ((a + hole) + (0 + d)))) (Nat.add_comm b d)
    _ = (b + (((a + (d + b)) + 0) + d)) := congrArg (fun hole : Nat => (b + hole)) ((Nat.add_assoc (a + (d + b)) 0 d).symm)
    _ = (b + ((a + (d + b)) + d)) := congrArg (fun hole : Nat => (b + (hole + d))) (Nat.add_zero (a + (d + b)))
    _ = (b + ((a + (b + d)) + d)) := congrArg (fun hole : Nat => (b + ((a + hole) + d))) (Nat.add_comm d b)
    _ = (b + (((b + d) + a) + d)) := congrArg (fun hole : Nat => (b + (hole + d))) (Nat.add_comm a (b + d))
    _ = (b + ((b + (d + a)) + d)) := congrArg (fun hole : Nat => (b + (hole + d))) (Nat.add_assoc b d a)
    _ = (b + ((b + (a + d)) + d)) := congrArg (fun hole : Nat => (b + ((b + hole) + d))) (Nat.add_comm d a)
#print axioms proof_2

theorem proof_3 (a b c d : Nat) : (((b + (b + b)) + (0 + c)) + b) = (b + (b + (c + (b + b)))) := by
  calc
    (((b + (b + b)) + (0 + c)) + b) = (b + ((b + (b + b)) + (0 + c))) := Nat.add_comm ((b + (b + b)) + (0 + c)) b
    _ = (b + ((b + (b + b)) + c)) := congrArg (fun hole : Nat => (b + ((b + (b + b)) + hole))) (Nat.zero_add c)
    _ = (b + (b + ((b + b) + c))) := congrArg (fun hole : Nat => (b + hole)) (Nat.add_assoc b (b + b) c)
    _ = (b + (b + (c + (b + b)))) := congrArg (fun hole : Nat => (b + (b + hole))) (Nat.add_comm (b + b) c)
#print axioms proof_3

theorem proof_5 (a b c d : Nat) : ((d + (a + a)) + (d + a)) = ((a + d) + ((a + d) + a)) := by
  calc
    ((d + (a + a)) + (d + a)) = (((d + a) + a) + (d + a)) := congrArg (fun hole : Nat => (hole + (d + a))) ((Nat.add_assoc d a a).symm)
    _ = ((d + a) + ((d + a) + a)) := Nat.add_comm ((d + a) + a) (d + a)
    _ = ((d + a) + ((a + d) + a)) := congrArg (fun hole : Nat => ((d + a) + (hole + a))) (Nat.add_comm d a)
    _ = ((a + d) + ((a + d) + a)) := congrArg (fun hole : Nat => (hole + ((a + d) + a))) (Nat.add_comm d a)
#print axioms proof_5

theorem proof_7 (a b c d : Nat) : (d + ((a + d) + (b + d))) = (((d + d) + (b + a)) + d) := by
  calc
    (d + ((a + d) + (b + d))) = (((a + d) + (b + d)) + d) := Nat.add_comm d ((a + d) + (b + d))
    _ = (((d + a) + (b + d)) + d) := congrArg (fun hole : Nat => ((hole + (b + d)) + d)) (Nat.add_comm a d)
    _ = ((((d + a) + b) + d) + d) := congrArg (fun hole : Nat => (hole + d)) ((Nat.add_assoc (d + a) b d).symm)
    _ = (((d + (a + b)) + d) + d) := congrArg (fun hole : Nat => ((hole + d) + d)) (Nat.add_assoc d a b)
    _ = ((d + (d + (a + b))) + d) := congrArg (fun hole : Nat => (hole + d)) (Nat.add_comm (d + (a + b)) d)
    _ = ((d + (d + (b + a))) + d) := congrArg (fun hole : Nat => ((d + (d + hole)) + d)) (Nat.add_comm a b)
    _ = (((d + d) + (b + a)) + d) := congrArg (fun hole : Nat => (hole + d)) ((Nat.add_assoc d d (b + a)).symm)
#print axioms proof_7

theorem proof_8 (a b c d : Nat) : ((a + (d + b)) + (d + d)) = (d + ((d + a) + (d + b))) := by
  calc
    ((a + (d + b)) + (d + d)) = ((d + d) + (a + (d + b))) := Nat.add_comm (a + (d + b)) (d + d)
    _ = (d + (d + (a + (d + b)))) := Nat.add_assoc d d (a + (d + b))
    _ = (d + ((d + a) + (d + b))) := congrArg (fun hole : Nat => (d + hole)) ((Nat.add_assoc d a (d + b)).symm)
#print axioms proof_8

theorem proof_9 (a b c d : Nat) : (c + ((b + (0 + c)) + (d + c))) = ((c + c) + (d + (b + c))) := by
  calc
    (c + ((b + (0 + c)) + (d + c))) = (c + ((b + c) + (d + c))) := congrArg (fun hole : Nat => (c + ((b + hole) + (d + c)))) (Nat.zero_add c)
    _ = (c + ((d + c) + (b + c))) := congrArg (fun hole : Nat => (c + hole)) (Nat.add_comm (b + c) (d + c))
    _ = (c + ((c + d) + (b + c))) := congrArg (fun hole : Nat => (c + (hole + (b + c)))) (Nat.add_comm d c)
    _ = (c + (c + (d + (b + c)))) := congrArg (fun hole : Nat => (c + hole)) (Nat.add_assoc c d (b + c))
    _ = ((c + c) + (d + (b + c))) := (Nat.add_assoc c c (d + (b + c))).symm
#print axioms proof_9

theorem proof_10 (a b c d : Nat) : ((c + c) + ((0 + (c + c)) + b)) = (((b + c) + c) + (c + c)) := by
  calc
    ((c + c) + ((0 + (c + c)) + b)) = ((c + c) + ((c + c) + b)) := congrArg (fun hole : Nat => ((c + c) + (hole + b))) (Nat.zero_add (c + c))
    _ = (((c + c) + b) + (c + c)) := Nat.add_comm (c + c) ((c + c) + b)
    _ = ((b + (c + c)) + (c + c)) := congrArg (fun hole : Nat => (hole + (c + c))) (Nat.add_comm (c + c) b)
    _ = (((b + c) + c) + (c + c)) := congrArg (fun hole : Nat => (hole + (c + c))) ((Nat.add_assoc b c c).symm)
#print axioms proof_10

theorem proof_11 (a b c d : Nat) : ((b + (0 + c)) + (d + (c + a))) = ((a + (c + d)) + (c + b)) := by
  calc
    ((b + (0 + c)) + (d + (c + a))) = ((b + c) + (d + (c + a))) := congrArg (fun hole : Nat => ((b + hole) + (d + (c + a)))) (Nat.zero_add c)
    _ = ((d + (c + a)) + (b + c)) := Nat.add_comm (b + c) (d + (c + a))
    _ = (((c + a) + d) + (b + c)) := congrArg (fun hole : Nat => (hole + (b + c))) (Nat.add_comm d (c + a))
    _ = ((c + (a + d)) + (b + c)) := congrArg (fun hole : Nat => (hole + (b + c))) (Nat.add_assoc c a d)
    _ = (((a + d) + c) + (b + c)) := congrArg (fun hole : Nat => (hole + (b + c))) (Nat.add_comm c (a + d))
    _ = ((a + (d + c)) + (b + c)) := congrArg (fun hole : Nat => (hole + (b + c))) (Nat.add_assoc a d c)
    _ = ((a + (d + c)) + (c + b)) := congrArg (fun hole : Nat => ((a + (d + c)) + hole)) (Nat.add_comm b c)
    _ = ((a + (c + d)) + (c + b)) := congrArg (fun hole : Nat => ((a + hole) + (c + b))) (Nat.add_comm d c)
#print axioms proof_11

theorem proof_12 (a b c d : Nat) : (((c + c) + c) + (c + (0 + b))) = ((c + (c + c)) + (b + c)) := by
  calc
    (((c + c) + c) + (c + (0 + b))) = (((c + c) + c) + (c + b)) := congrArg (fun hole : Nat => (((c + c) + c) + (c + hole))) (Nat.zero_add b)
    _ = (((c + c) + c) + (b + c)) := congrArg (fun hole : Nat => (((c + c) + c) + hole)) (Nat.add_comm c b)
    _ = ((c + (c + c)) + (b + c)) := congrArg (fun hole : Nat => (hole + (b + c))) (Nat.add_comm (c + c) c)
#print axioms proof_12

theorem proof_14 (a b c d : Nat) : (((d + a) + (d + c)) + d) = (d + (d + ((c + a) + d))) := by
  calc
    (((d + a) + (d + c)) + d) = (d + ((d + a) + (d + c))) := Nat.add_comm ((d + a) + (d + c)) d
    _ = (d + (d + (a + (d + c)))) := congrArg (fun hole : Nat => (d + hole)) (Nat.add_assoc d a (d + c))
    _ = (d + (d + (a + (c + d)))) := congrArg (fun hole : Nat => (d + (d + (a + hole)))) (Nat.add_comm d c)
    _ = (d + (d + ((a + c) + d))) := congrArg (fun hole : Nat => (d + (d + hole))) ((Nat.add_assoc a c d).symm)
    _ = (d + (d + ((c + a) + d))) := congrArg (fun hole : Nat => (d + (d + (hole + d)))) (Nat.add_comm a c)
#print axioms proof_14

theorem proof_15 (a b c d : Nat) : (b + (((a + a) + c) + a)) = ((b + a) + (a + (a + c))) := by
  calc
    (b + (((a + a) + c) + a)) = (b + ((a + a) + (c + a))) := congrArg (fun hole : Nat => (b + hole)) (Nat.add_assoc (a + a) c a)
    _ = (b + ((a + a) + (a + c))) := congrArg (fun hole : Nat => (b + ((a + a) + hole))) (Nat.add_comm c a)
    _ = (b + (a + (a + (a + c)))) := congrArg (fun hole : Nat => (b + hole)) (Nat.add_assoc a a (a + c))
    _ = ((b + a) + (a + (a + c))) := (Nat.add_assoc b a (a + (a + c))).symm
#print axioms proof_15

theorem proof_16 (a b c d : Nat) : ((0 + c) + ((c + d) + (c + b))) = ((c + b) + ((d + c) + c)) := by
  calc
    ((0 + c) + ((c + d) + (c + b))) = ((0 + c) + ((c + b) + (c + d))) := congrArg (fun hole : Nat => ((0 + c) + hole)) (Nat.add_comm (c + d) (c + b))
    _ = ((0 + c) + ((c + b) + (d + c))) := congrArg (fun hole : Nat => ((0 + c) + ((c + b) + hole))) (Nat.add_comm c d)
    _ = (c + ((c + b) + (d + c))) := congrArg (fun hole : Nat => (hole + ((c + b) + (d + c)))) (Nat.zero_add c)
    _ = (((c + b) + (d + c)) + c) := Nat.add_comm c ((c + b) + (d + c))
    _ = ((c + b) + ((d + c) + c)) := Nat.add_assoc (c + b) (d + c) c
#print axioms proof_16

theorem proof_17 (a b c d : Nat) : (((d + c) + b) + (c + (b + 0))) = ((c + b) + (c + (b + d))) := by
  calc
    (((d + c) + b) + (c + (b + 0))) = (((d + c) + b) + (c + b)) := congrArg (fun hole : Nat => (((d + c) + b) + (c + hole))) (Nat.add_zero b)
    _ = ((c + b) + ((d + c) + b)) := Nat.add_comm ((d + c) + b) (c + b)
    _ = ((c + b) + (d + (c + b))) := congrArg (fun hole : Nat => ((c + b) + hole)) (Nat.add_assoc d c b)
    _ = ((c + b) + ((c + b) + d)) := congrArg (fun hole : Nat => ((c + b) + hole)) (Nat.add_comm d (c + b))
    _ = ((c + b) + (c + (b + d))) := congrArg (fun hole : Nat => ((c + b) + hole)) (Nat.add_assoc c b d)
#print axioms proof_17

theorem proof_19 (a b c d : Nat) : (((b + d) + (0 + (c + d))) + c) = (((b + c) + (d + d)) + c) := by
  calc
    (((b + d) + (0 + (c + d))) + c) = (((b + d) + (c + d)) + c) := congrArg (fun hole : Nat => (((b + d) + hole) + c)) (Nat.zero_add (c + d))
    _ = (((c + d) + (b + d)) + c) := congrArg (fun hole : Nat => (hole + c)) (Nat.add_comm (b + d) (c + d))
    _ = ((c + (d + (b + d))) + c) := congrArg (fun hole : Nat => (hole + c)) (Nat.add_assoc c d (b + d))
    _ = ((c + ((b + d) + d)) + c) := congrArg (fun hole : Nat => ((c + hole) + c)) (Nat.add_comm d (b + d))
    _ = ((c + (b + (d + d))) + c) := congrArg (fun hole : Nat => ((c + hole) + c)) (Nat.add_assoc b d d)
    _ = (((c + b) + (d + d)) + c) := congrArg (fun hole : Nat => (hole + c)) ((Nat.add_assoc c b (d + d)).symm)
    _ = (((b + c) + (d + d)) + c) := congrArg (fun hole : Nat => ((hole + (d + d)) + c)) (Nat.add_comm c b)
#print axioms proof_19

theorem proof_20 (a b c d : Nat) : (d + ((a + c) + (a + b))) = (((c + a) + b) + (a + d)) := by
  calc
    (d + ((a + c) + (a + b))) = (((a + c) + (a + b)) + d) := Nat.add_comm d ((a + c) + (a + b))
    _ = (((a + c) + (b + a)) + d) := congrArg (fun hole : Nat => (((a + c) + hole) + d)) (Nat.add_comm a b)
    _ = ((a + c) + ((b + a) + d)) := Nat.add_assoc (a + c) (b + a) d
    _ = ((a + c) + (b + (a + d))) := congrArg (fun hole : Nat => ((a + c) + hole)) (Nat.add_assoc b a d)
    _ = (((a + c) + b) + (a + d)) := (Nat.add_assoc (a + c) b (a + d)).symm
    _ = (((c + a) + b) + (a + d)) := congrArg (fun hole : Nat => ((hole + b) + (a + d))) (Nat.add_comm a c)
#print axioms proof_20

theorem proof_21 (a b c d : Nat) : (b + ((c + c) + (c + (0 + c)))) = ((c + c) + (c + (c + b))) := by
  calc
    (b + ((c + c) + (c + (0 + c)))) = (b + ((c + c) + ((c + 0) + c))) := congrArg (fun hole : Nat => (b + ((c + c) + hole))) ((Nat.add_assoc c 0 c).symm)
    _ = ((b + (c + c)) + ((c + 0) + c)) := (Nat.add_assoc b (c + c) ((c + 0) + c)).symm
    _ = (((c + c) + b) + ((c + 0) + c)) := congrArg (fun hole : Nat => (hole + ((c + 0) + c))) (Nat.add_comm b (c + c))
    _ = (((c + c) + b) + (c + (c + 0))) := congrArg (fun hole : Nat => (((c + c) + b) + hole)) (Nat.add_comm (c + 0) c)
    _ = ((c + c) + (b + (c + (c + 0)))) := Nat.add_assoc (c + c) b (c + (c + 0))
    _ = ((c + c) + (b + ((c + c) + 0))) := congrArg (fun hole : Nat => ((c + c) + (b + hole))) ((Nat.add_assoc c c 0).symm)
    _ = ((c + c) + (((c + c) + 0) + b)) := congrArg (fun hole : Nat => ((c + c) + hole)) (Nat.add_comm b ((c + c) + 0))
    _ = ((c + c) + ((c + c) + b)) := congrArg (fun hole : Nat => ((c + c) + (hole + b))) (Nat.add_zero (c + c))
    _ = ((c + c) + (c + (c + b))) := congrArg (fun hole : Nat => ((c + c) + hole)) (Nat.add_assoc c c b)
#print axioms proof_21

theorem proof_23 (a b c d : Nat) : ((d + a) + (((a + b) + a) + 0)) = ((b + a) + ((d + a) + a)) := by
  calc
    ((d + a) + (((a + b) + a) + 0)) = ((d + a) + ((a + (a + b)) + 0)) := congrArg (fun hole : Nat => ((d + a) + (hole + 0))) (Nat.add_comm (a + b) a)
    _ = ((d + a) + (a + ((a + b) + 0))) := congrArg (fun hole : Nat => ((d + a) + hole)) (Nat.add_assoc a (a + b) 0)
    _ = ((d + a) + (a + ((b + a) + 0))) := congrArg (fun hole : Nat => ((d + a) + (a + (hole + 0)))) (Nat.add_comm a b)
    _ = ((d + a) + (((b + a) + 0) + a)) := congrArg (fun hole : Nat => ((d + a) + hole)) (Nat.add_comm a ((b + a) + 0))
    _ = ((d + a) + ((b + a) + a)) := congrArg (fun hole : Nat => ((d + a) + (hole + a))) (Nat.add_zero (b + a))
    _ = (((b + a) + a) + (d + a)) := Nat.add_comm (d + a) ((b + a) + a)
    _ = ((b + a) + (a + (d + a))) := Nat.add_assoc (b + a) a (d + a)
    _ = ((b + a) + ((d + a) + a)) := congrArg (fun hole : Nat => ((b + a) + hole)) (Nat.add_comm a (d + a))
#print axioms proof_23
