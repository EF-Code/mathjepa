"""Tests for locked holds, outside-training symbols, and replayable search paths."""
import hashlib,json
from pathlib import Path
import unittest
from .domain import apply,ball,cert,from_json,moves,train_trajectories
from .run import HOLDOUT_SHA,bidir,search
from .transfer import available,distances

class LadderTests(unittest.TestCase):
    def test_locked_distance_and_split(self):
        p=Path(__file__).with_name("holdout.json")
        raw=p.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),HOLDOUT_SHA)
        rows=json.loads(raw)
        self.assertEqual(len(rows),72)
        train={s for ss,_ in train_trajectories() for s in ss}
        pairs=set()
        for r in rows:
            x,y=map(from_json,(r["src"],r["dst"]))
            self.assertNotIn(x,train);self.assertNotIn(y,train)
            self.assertNotIn((x,y),pairs);self.assertNotIn((y,x),pairs)
            pairs.add((x,y))
            self.assertEqual(ball(x,r["distance"])[y],r["distance"])
    def test_budgeted_search_paths_replay(self):
        rows=json.loads(Path(__file__).with_name("holdout.json").read_bytes())
        for r in rows[:12]:
            x,y=map(from_json,(r["src"],r["dst"]))
            for plan,n in (search(x,y,None,24),bidir(x,y,24)):
                self.assertLessEqual(n,24)
                if plan:
                    z=x
                    for a in plan:
                        self.assertIn(a,moves(z))
                        z=apply(z,a)
                    self.assertEqual(z,y)
                    self.assertIn("calc",cert(r["id"],x,y,plan))
    def test_transfer_exact_distance_and_append_mask(self):
        rows=json.loads(Path(__file__).with_name("transfer-holdout.json").read_bytes())
        self.assertEqual(len(rows),48)
        for r in rows:
            x,y=map(from_json,(r["src"],r["dst"]))
            self.assertEqual(distances(x,r["distance"],r["family"])[y],r["distance"])
            if r["family"]=="list_append": self.assertTrue(all(a[1] for a in available(x,r["family"])))

if __name__=="__main__": unittest.main()
