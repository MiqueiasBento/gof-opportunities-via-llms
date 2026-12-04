"""Testes locais de infraestrutura, sem acesso às APIs."""
import json
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
import coletar as c

class LimitesTests(unittest.TestCase):
    def body(self, daily=False):
        return json.dumps({'error': {'details': [
            {'violations': [{'quotaId': 'GenerateRequestsPerDayPerProject' if daily else 'GenerateRequestsPerMinutePerProject'}]},
            {'retryDelay': '86400s' if daily else '25.5s'}]}})

    def test_retry_info_respeitado(self):
        self.assertEqual(25.5, c.retry_delay({},1,2,self.body()))
        self.assertEqual(30, c.retry_delay({'Retry-After':'30'},1,2,self.body()))
        self.assertEqual((False,None),c.quota_details('invalid'))

    def test_cota_diaria_nao_repete_chamada(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec=c.make_spec('C05','gemini','P1',1,simulate=True)
            calls=[]
            def transport(*args):
                calls.append(1)
                return 429,{},self.body(True)
            status=c.collect_cell(spec,Path(tmp),transport=transport,sleep=lambda _:self.fail('Não aguardar cota diária'),collection_batch='teste')
            self.assertEqual('daily_quota_exhausted',status)
            self.assertEqual(1,len(calls))
            record=c.read_records(Path(tmp))[0]
            self.assertEqual('error',record['status'])
            self.assertEqual('teste',record['attempts'][-1]['collection_batch'])

    def test_cli_suspende_provedor_apos_cota_diaria(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(c,'simulated_post',return_value=(429,{},self.body(True))) as post:
                result=c.main(['--simular','--modelo','gemini','--cenario','C05','C06','--saida',tmp])
            self.assertEqual(1,result)
            self.assertEqual(1,post.call_count)
