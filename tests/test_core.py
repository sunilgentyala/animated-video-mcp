import copy
import tempfile
import unittest
import uuid
from video_tool.core import validate,frame_plan,fingerprint,identifier
from video_tool.store import Store
from video_tool.security import sign,check_signature,artifact_path

def spec():
    return {"title":"Token journey","target_seconds":180,"scenes":[
        {"title":f"Scene {i}","narration":"A sentence becomes smaller pieces for a model.","tokens":["text","tokens","IDs"]} for i in range(12)]}

class CoreTests(unittest.TestCase):
    def test_valid(self):self.assertEqual(validate(spec())["target_seconds"],180)
    def test_duration(self):
        for duration in [8,179,241,True,180.0]:
            value=spec();value["target_seconds"]=duration
            with self.assertRaises(ValueError):validate(value)
    def test_extra_fields(self):
        value=spec();value["command"]="shell"
        with self.assertRaises(ValueError):validate(value)
    def test_text(self):
        value=spec();value["scenes"][0]["narration"]="hello\nworld"
        with self.assertRaises(ValueError):validate(value)
    def test_tokens(self):
        value=spec();value["scenes"][0]["tokens"]=["a"]*4
        with self.assertRaises(ValueError):validate(value)
    def test_scene_count(self):
        value=spec();value["scenes"]=[]
        with self.assertRaises(ValueError):validate(value)
    def test_exact_frames(self):
        for seconds in [180,181,210,239,240]:
            for count in range(6,25):
                value=spec();value["target_seconds"]=seconds
                value["scenes"]=[value["scenes"][0]]*count
                frames=frame_plan(value)
                self.assertEqual(sum(frames),seconds*12)
                self.assertLessEqual(max(frames)-min(frames),1)
    def test_hash(self):self.assertEqual(fingerprint(spec()),fingerprint(copy.deepcopy(spec())))
    def test_id(self):
        with self.assertRaises((ValueError,AttributeError)):identifier("../../file")
    def test_signature(self):
        jid=str(uuid.uuid4());signed=sign("key",jid,1100)
        self.assertTrue(check_signature("key",jid,1100,signed,now=1000))
        self.assertFalse(check_signature("wrong",jid,1100,signed,now=1000))
        self.assertFalse(check_signature("key",jid,1100,signed,now=1101))
        self.assertFalse(check_signature("key",jid,1400,sign("key",jid,1400),now=1000))

class StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.store=Store(self.temp.name)
        self.key=str(uuid.uuid4());self.job=self.store.create(spec(),self.key)
    def tearDown(self):self.temp.cleanup()
    def test_idempotent(self):self.assertEqual(self.job["id"],self.store.create(spec(),self.key)["id"])
    def test_conflict(self):
        value=spec();value["title"]="Changed"
        with self.assertRaises(ValueError):self.store.create(value,self.key)
    def test_approval_hash(self):
        with self.assertRaises(ValueError):self.store.approve(self.job["id"],"wrong")
        self.assertEqual(self.store.get(self.job["id"])["state"],"awaiting_approval")
    def test_state_gates(self):
        with self.assertRaises(ValueError):self.store.change(self.job["id"],"awaiting_approval","completed")
    def test_approval_and_claim(self):
        jid=self.job["id"];self.store.approve(jid,self.job["hash"])
        self.assertIn(jid,self.store.pending());self.store.change(jid,"queued","rendering")
        with self.assertRaises(ValueError):self.store.change(jid,"queued","rendering")
    def test_recovery(self):
        jid=self.job["id"];self.store.approve(jid,self.job["hash"])
        self.store.change(jid,"queued","rendering");self.store.recover()
        self.assertEqual(self.store.get(jid)["state"],"failed")
    def test_persistence(self):self.assertEqual(Store(self.temp.name).get(self.job["id"])["hash"],self.job["hash"])
    def test_human_review_gate(self):
        jid=self.job["id"];self.store.approve(jid,self.job["hash"])
        self.store.change(jid,"queued","rendering")
        with self.assertRaises(ValueError):self.store.change(jid,"rendering","completed")
    def test_path(self):
        with self.assertRaises(ValueError):artifact_path(self.temp.name,"../../secret")

if __name__=="__main__":unittest.main()
