import unittest
from proofjepa import domain as d


class DomainTest(unittest.TestCase):
    def test_rules_are_local_and_reach_exact_state(self):
        t = (("a","0"),("b","c"))
        path = [((0,), "zero_r"), ((), "swap"), ((), "assoc_r")]
        u = t
        for a in path:
            self.assertIn(a,list(d.actions(u)))
            u = d.apply(u,a)
        self.assertEqual(u,("b",("c","a")))
        s=d.certificate(0,t,u,path)
        self.assertIn("congrArg",s)
        with self.assertRaises(ValueError):
            d.certificate(0,t,"a",path)

    def test_no_split_overlap_by_nonzero_leaves(self):
        def leaves(t):
            if isinstance(t,str):
                return t != "0"
            return leaves(t[0])+leaves(t[1])
        for a,_,b in d.train_edges(100):
            self.assertLessEqual(max(leaves(a),leaves(b)),4)
        for a,b,n in d.make_holdout(4):
            self.assertEqual((leaves(a),leaves(b)),(5,5))
            self.assertGreaterEqual(n,3)

    def test_ids_are_unique(self):
        t=(("a","b"),("c","0"))
        ids=[d.action_id(a) for a in d.actions(t)]
        self.assertEqual(len(ids),len(set(ids)))


if __name__ == "__main__":
    unittest.main()
