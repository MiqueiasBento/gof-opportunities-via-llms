"""Orquestração com credenciais fictícias; nenhuma chamada real."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import retomar_projetos as r

class ProjetosTests(unittest.TestCase):
    def test_projetos_recebem_credenciais_distintas_sem_registro_dos_valores(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(r.c,'ROOT',Path(tmp)), patch.object(r,'matrix',return_value={'gemini':{'success':66}}), patch.dict(os.environ,{'CHAVE_A':'segredo-ficticio-A','CHAVE_B':'segredo-ficticio-B'}), patch('sys.argv',['retomar_projetos.py','--lote','teste','--chaves-env','CHAVE_A','CHAVE_B']), patch.object(r.subprocess,'run',return_value=SimpleNamespace(returncode=1)) as run:
                self.assertEqual(1,r.main())
                self.assertEqual(2,run.call_count)
                for index, call in enumerate(run.call_args_list):
                    self.assertEqual(['segredo-ficticio-A','segredo-ficticio-B'][index],call.kwargs['env']['GEMINI_API_KEY'])
                    self.assertNotIn('CHAVE_A',call.kwargs['env'])
                    self.assertNotIn('CHAVE_B',call.kwargs['env'])
                    self.assertNotIn('segredo-ficticio',str(call.args))
                text=(Path(tmp)/'analise/PROJETOS_teste.json').read_text()
                self.assertNotIn('segredo-ficticio',text)
                self.assertEqual('encerrada_com_pendencias',json.loads(text)['status'])
