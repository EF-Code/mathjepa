import Lean

theorem proof_0 (a b c d : Nat) : ((c + d) + (((a + a) + 0) + b)) = (a + ((a + (b + c)) + d)) := by omega
#print axioms proof_0

theorem proof_1 (a b c d : Nat) : (b + (b + (d + (c + d)))) = ((c + (d + b)) + (b + d)) := by omega
#print axioms proof_1

theorem proof_2 (a b c d : Nat) : (((b + 0) + d) + (a + (b + d))) = (b + ((b + (a + d)) + d)) := by omega
#print axioms proof_2

theorem proof_3 (a b c d : Nat) : (((b + (b + b)) + (0 + c)) + b) = (b + (b + (c + (b + b)))) := by omega
#print axioms proof_3

theorem proof_4 (a b c d : Nat) : (c + ((b + (b + a)) + d)) = ((((b + c) + a) + d) + b) := by omega
#print axioms proof_4

theorem proof_5 (a b c d : Nat) : ((d + (a + a)) + (d + a)) = ((a + d) + ((a + d) + a)) := by omega
#print axioms proof_5

theorem proof_6 (a b c d : Nat) : (d + (((a + d) + a) + a)) = ((a + (a + a)) + (d + d)) := by omega
#print axioms proof_6

theorem proof_7 (a b c d : Nat) : (d + ((a + d) + (b + d))) = (((d + d) + (b + a)) + d) := by omega
#print axioms proof_7

theorem proof_8 (a b c d : Nat) : ((a + (d + b)) + (d + d)) = (d + ((d + a) + (d + b))) := by omega
#print axioms proof_8

theorem proof_9 (a b c d : Nat) : (c + ((b + (0 + c)) + (d + c))) = ((c + c) + (d + (b + c))) := by omega
#print axioms proof_9

theorem proof_10 (a b c d : Nat) : ((c + c) + ((0 + (c + c)) + b)) = (((b + c) + c) + (c + c)) := by omega
#print axioms proof_10

theorem proof_11 (a b c d : Nat) : ((b + (0 + c)) + (d + (c + a))) = ((a + (c + d)) + (c + b)) := by omega
#print axioms proof_11

theorem proof_12 (a b c d : Nat) : (((c + c) + c) + (c + (0 + b))) = ((c + (c + c)) + (b + c)) := by omega
#print axioms proof_12

theorem proof_13 (a b c d : Nat) : ((a + (0 + b)) + (b + (d + a))) = (((a + a) + b) + (b + d)) := by omega
#print axioms proof_13

theorem proof_14 (a b c d : Nat) : (((d + a) + (d + c)) + d) = (d + (d + ((c + a) + d))) := by omega
#print axioms proof_14

theorem proof_15 (a b c d : Nat) : (b + (((a + a) + c) + a)) = ((b + a) + (a + (a + c))) := by omega
#print axioms proof_15

theorem proof_16 (a b c d : Nat) : ((0 + c) + ((c + d) + (c + b))) = ((c + b) + ((d + c) + c)) := by omega
#print axioms proof_16

theorem proof_17 (a b c d : Nat) : (((d + c) + b) + (c + (b + 0))) = ((c + b) + (c + (b + d))) := by omega
#print axioms proof_17

theorem proof_18 (a b c d : Nat) : (((d + a) + (d + (a + 0))) + a) = (a + ((a + a) + (d + d))) := by omega
#print axioms proof_18

theorem proof_19 (a b c d : Nat) : (((b + d) + (0 + (c + d))) + c) = (((b + c) + (d + d)) + c) := by omega
#print axioms proof_19

theorem proof_20 (a b c d : Nat) : (d + ((a + c) + (a + b))) = (((c + a) + b) + (a + d)) := by omega
#print axioms proof_20

theorem proof_21 (a b c d : Nat) : (b + ((c + c) + (c + (0 + c)))) = ((c + c) + (c + (c + b))) := by omega
#print axioms proof_21

theorem proof_22 (a b c d : Nat) : ((b + b) + (c + (d + a))) = (((c + b) + a) + (b + d)) := by omega
#print axioms proof_22

theorem proof_23 (a b c d : Nat) : ((d + a) + (((a + b) + a) + 0)) = ((b + a) + ((d + a) + a)) := by omega
#print axioms proof_23
