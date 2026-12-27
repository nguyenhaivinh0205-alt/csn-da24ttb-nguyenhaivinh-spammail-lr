import json
import threading
import unittest
from urllib.request import urlopen, Request
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from model import SpamClassifier, preprocess, sigmoid, metrics_at
from main import Handler


class TestSpamMail(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = SpamClassifier()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = "http://127.0.0.1:" + str(cls.server.server_address[1])

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_preprocess(self):
        self.assertEqual(preprocess("<p>Hello</p> <script>bad()</script> HTTP://example.invalid 12"), "hello urltoken numbertoken")

    def test_spam_ham_examples(self):
        for item in self.model.info()["examples"][:4]:
            r=self.model.analyze(item["text"])
            self.assertEqual(r["class"], item["label"])
            self.assertAlmostEqual(r["probability"], sigmoid(r["logit"]), places=12)
            self.assertGreater(r["recognized_features"],0)

    def test_empty_and_unknown(self):
        with self.assertRaises(ValueError): self.model.analyze("")
        with self.assertRaises(ValueError): self.model.analyze("email", float("nan"))
        self.assertTrue(self.model.analyze("xqzzyzzqq")["insufficient"])

    def test_confusion_matrix(self):
        info=self.model.info()
        self.assertEqual(info["samples"], 5626)
        self.assertEqual(sum(info["metrics"]["matrix"].values()), info["test"])
        self.assertAlmostEqual(info["metrics"]["accuracy"], (808+285)/1126)
        self.assertEqual(info["metrics"]["matrix"],{"tn":808,"fp":9,"fn":24,"tp":285})

    def test_threshold(self):
        self.assertGreaterEqual(self.model.evaluate(0.2)["recall"],self.model.evaluate(0.8)["recall"])
        self.assertAlmostEqual(self.model.evaluate(0.2)["auc"],self.model.evaluate(0.8)["auc"])

    def test_api(self):
        for path in ["/", "/style.css", "/script.js", "/favicon.svg", "/api/info"]:
            with urlopen(self.base+path) as response: self.assertEqual(response.status,200)
        data=json.dumps({"text":"Congratulations, claim your free cash prize now!","threshold":0.5}).encode()
        with urlopen(Request(self.base+"/api/predict",data=data,headers={"Content-Type":"application/json"})) as response:
            result=json.load(response); self.assertEqual(result["class"],1)
        with self.assertRaises(HTTPError) as e:
            urlopen(Request(self.base+"/api/predict",data=b'{"text":""}',headers={"Content-Type":"application/json"}))
        self.assertEqual(e.exception.code,400)

if __name__=="__main__":
    unittest.main()
