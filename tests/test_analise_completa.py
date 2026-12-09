"""Verifica abstenções, alternativas e medidas repetidas com casos sintéticos."""
import unittest
import analisar_experimento_completo as a


def row(positive, decision, pattern='Strategy', expected='Strategy', rep=1, prompt='P1'):
    category=('U+' if positive else 'U-') if decision=='inconclusivo' else (
        'TP' if decision=='sim' and positive else 'FP' if decision=='sim' else 'FN' if positive else 'TN')
    return dict(id=f'{prompt}-{rep}',cenario='FICTICIO',provider='groq',prompt=prompt,repeticao=rep,
                oportunidade_esperada=positive,padrao_esperado=expected,decisao=decision,padrao=pattern,
                resultado_decisao=category,padrao_estrito=decision!='inconclusivo' and pattern==expected,
                padrao_adequado=decision!='inconclusivo' and pattern==expected,alternativa_aceita=False)


class AnaliseCompletaTests(unittest.TestCase):
    def test_denominadores_com_abstencoes_positivas_e_negativas(self):
        rows=[row(True,'sim'),row(True,'nao','nenhum'),row(True,'inconclusivo','inconclusivo'),
              row(False,'sim'),row(False,'nao','nenhum',expected='nenhum'),
              row(False,'inconclusivo','inconclusivo',expected='nenhum')]
        m=a.metrics(rows)
        for key in ['TP','FN','FP','TN','U_positivo','U_controle']:self.assertEqual(1,m[key])
        self.assertEqual(1/2,m['precisao'])
        self.assertEqual(1/3,m['recall'])
        self.assertEqual(2/5,m['f1_abstencao_penalizada'])
        self.assertEqual(1/2,m['f1_conclusivo'])
        self.assertEqual(1/3,m['FNR_explicita'])
        self.assertEqual(2/3,m['taxa_omissao_inclui_abstencao'])
        self.assertEqual(1/3,m['taxa_abstencao'])

    def test_denominador_zero_e_alternativa_condicional(self):
        m=a.metrics([row(False,'nao','nenhum',expected='nenhum')])
        for key in ['recall','precisao','f1_abstencao_penalizada']:self.assertIsNone(m[key])
        r=row(True,'sim','Proxy','Decorator');r.update(padrao_adequado=True,alternativa_aceita=True)
        m=a.metrics([r]);self.assertEqual(1,m['TP']);self.assertEqual(0,m['padrao_estrito_positivos'])
        self.assertEqual(1,m['padrao_adequado_positivos']);self.assertEqual('Proxy',r['padrao'])

    def test_trincas_nao_sao_cenarios_novos_e_estabilidade_nao_e_acerto(self):
        data=[row(True,'nao','nenhum',rep=k) for k in [1,2,3]]
        result=a.stability(data);self.assertEqual(1,len(result))
        self.assertTrue(result[0]['decisao_estavel']);self.assertEqual(0,result[0]['acertos_decisao'])
        data=[row(True,d,p,rep=k) for k,d,p in [(1,'sim','Strategy'),(2,'nao','nenhum'),(3,'inconclusivo','inconclusivo')]]
        result=a.stability(data)[0];self.assertEqual('empate',result['decisao_majoritaria'])
        self.assertEqual(0,result['concordancia_pares_decisao'])

    def test_pares_preservam_inconclusivo_e_alternativa(self):
        result=a.pairs([row(True,'inconclusivo','inconclusivo',prompt='P1'),row(True,'sim',prompt='P2')])[0]
        self.assertEqual('inconclusivo → sim',result['transicao']);self.assertEqual(1,result['ganho_decisao'])
        data=[row(True,'sim','Proxy','Decorator',prompt='P1'),row(True,'sim','Decorator','Decorator',prompt='P2')]
        data[0].update(padrao_adequado=True,alternativa_aceita=True)
        result=a.pairs(data)[0];self.assertFalse(result['mudou_decisao']);self.assertTrue(result['mudou_padrao'])
        self.assertEqual(1,result['ganho_estrito']);self.assertEqual(0,result['ganho_adequado'])
