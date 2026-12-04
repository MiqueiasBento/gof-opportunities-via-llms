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
            # Controles curtos são exceções justificadas em REVISAO_CENARIOS.md.
            minimum = 40 if name in {"C19", "C20", "C21", "C22", "C23", "C24"} else 50
            self.assertTrue(minimum<=len(code.splitlines())<=100)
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

    def test_gabaritos_individuais_e_contextos(self):
        import re
        gold=json.loads((coletar.ROOT/'gabarito/extensao_preliminar.json').read_text())['cenarios']
        contexts=json.loads((coletar.ROOT/'prompts/contextos.json').read_text())
        for name, entry in gold.items():
            self.assertEqual(entry,json.loads((coletar.ROOT/f'gabarito/{name}.json').read_text()))
            self.assertEqual('APROVADO_VALIDACAO_HUMANA',entry['status'])
            self.assertEqual('2026-12-04',entry['aprovacao_humana']['data'])
            self.assertTrue(entry['local'])
            self.assertTrue(entry['justificativa_gof'])
            code=(coletar.ROOT/f'cenarios/{name}.java').read_text()
            self.assertFalse(re.search(r'Strategy|Factory|Observer|Decorator|controle|gabarito',code,re.I))
            self.assertFalse(re.search(r'Strategy|Factory Method|Observer|Decorator',contexts[name],re.I))
            if not entry['oportunidade']:
                self.assertTrue(entry['justificativa_ausencia_padrao'])

    def test_ausencia_de_clones_renomeados(self):
        import re
        from difflib import SequenceMatcher
        codes=[]
        for n in range(5,25):
            code=(coletar.ROOT/f'cenarios/C{n:02d}.java').read_text()
            code=re.sub(r'"(?:\\.|[^"\\])*"','"S"',code)
            # Ignora nomes e literais para detectar mera renomeação estrutural.
            code=re.sub(r'\b[A-Za-z_$][\w$]*\b','ID',code)
            code=re.sub(r'\b\d+\b','N',code)
            codes.append(re.sub(r'\s+','',code))
        for i,code in enumerate(codes):
            for other in codes[i+1:]:
                self.assertLess(SequenceMatcher(None,code,other,autojunk=False).ratio(),0.9)
