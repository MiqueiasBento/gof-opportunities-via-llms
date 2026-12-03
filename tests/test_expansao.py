import hashlib
import json
from pathlib import Path
import unittest
import coletar
import extrair

class ExpansaoTests(unittest.TestCase):
    def test_catalogo_e_hashes(self):
        original=json.loads((coletar.ROOT/'gabarito/preliminar.json').read_text())['cenarios']
        extra=json.loads((coletar.ROOT/'gabarito/extensao_preliminar.json').read_text())['cenarios']
        self.assertEqual(4,len(original))
        self.assertEqual(20,len(extra))
        self.assertFalse(set(original)&set(extra))
        counts={}
        for name, entry in {**original,**extra}.items():
            code=(coletar.ROOT/f'cenarios/{name}.java').read_bytes()
            self.assertEqual(entry['code_sha256'],hashlib.sha256(code).hexdigest())
            self.assertTrue(50<=len(code.splitlines())<=100)
            counts[entry['padrao_esperado']]=counts.get(entry['padrao_esperado'],0)+1
        self.assertEqual({'Strategy':4,'Factory Method':4,'Observer':4,'Decorator':4,'nenhum':8},counts)

    def test_prompt_sem_gabarito_e_matriz_completa(self):
        for n in range(1,25):
            name=f'C{n:02d}'
            for prompt in ['P1','P2']:
                spec=coletar.make_spec(name,'gemini',prompt,1)
                self.assertNotIn('padrao_esperado',spec['prompt_text'])
                self.assertIn('nenhum padrão é necessário',spec['prompt_text'])
        self.assertEqual(288,24*2*2*3)

    def test_extracao_conservadora(self):
        text='- **Oportunidade:** sim\n- **Padrão recomendado:** Strategy\n- **Local:** Caixa.calcular\n- **Justificativa:** regras alternativas'
        record={'id':'teste','scenario':'C01','model':'simulado','prompt':'P1','repetition':1,'status':'success','raw_response':text}
        result=extrair.extract(record)
        self.assertEqual('campos_extraidos_revisar_humano',result['status_extracao'])
        self.assertEqual('Strategy',result['padrao_extraido'])
        self.assertEqual('Caixa.calcular',result['local_extraido'])
        record['raw_response']='texto livre'
        self.assertEqual('revisar_formato_ou_ambiguidade',extrair.extract(record)['status_extracao'])
