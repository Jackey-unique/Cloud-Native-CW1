import base64, json, os, tempfile, threading, unittest, urllib.request
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parents[1] / 'prototype'))
import server

class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); server.DATA=Path(cls.tmp.name); server.FILES=server.DATA/'files'; server.FILES.mkdir(); server.DB=server.DATA/'assets.db'
        with server.connect() as db: db.execute('CREATE TABLE assets (id TEXT PRIMARY KEY, title TEXT NOT NULL, description TEXT NOT NULL, media_type TEXT NOT NULL, file_name TEXT NOT NULL, uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)')
        cls.http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler); threading.Thread(target=cls.http.serve_forever,daemon=True).start(); cls.base=f'http://127.0.0.1:{cls.http.server_port}'
    @classmethod
    def tearDownClass(cls): cls.http.shutdown(); cls.tmp.cleanup()
    def call(self,path,method='GET',payload=None):
        data=json.dumps(payload).encode() if payload is not None else None; req=urllib.request.Request(self.base+path,data=data,method=method,headers={'Content-Type':'application/json'}); return urllib.request.urlopen(req)
    def test_crud_and_search(self):
        payload={'title':'Alps','description':'snow walk','fileName':'a.jpg','mediaType':'image/jpeg','content':base64.b64encode(b'abc').decode()}
        created=json.load(self.call('/api/assets','POST',payload)); aid=created['id']; self.assertEqual(json.load(self.call('/api/assets?q=snow'))[0]['id'],aid)
        self.assertEqual(json.load(self.call('/api/assets/'+aid))['title'],'Alps'); self.assertEqual(self.call('/api/assets/'+aid,'PUT',{'title':'Alps edited','description':'new'}).status,200); self.assertEqual(self.call('/api/assets/'+aid,'DELETE').status,200)
    def test_translation_preview(self):
        data=json.load(self.call('/api/translate','POST',{'text':'hello','targetLanguage':'es'})); self.assertIn('translatedText',data)

if __name__=='__main__': unittest.main()
