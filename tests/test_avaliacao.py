"""Testa preparação de análise sem rede e sem criar avaliações humanas."""
import contextlib
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import preparar_avaliacao as a


def row(expected, decision, pattern='Strategy', alternatives=()):
    return {'oportunidade_esperada':expected,'decisao_auto':decision,'padrao_auto':pattern,
            'padrao_esperado':'Strategy' if expected else 'nenhum','alternativas_previstas':alternatives,
            'problemas_extracao':[],'problemas_integridade':[]}


class AvaliacaoTests(unittest.TestCase):
    def test_intervalos_preservam_texto_e_justificativa_multilinha(self):
        raw='- **Oportunidade:** sim  \n- **Padrão recomendado:** *Factory Method*\n- **Local:** `Pagina.montar`\n- **Justificativa:**\n  Evidência: tipos concretos.\n\n  Segunda linha.\n'
        fields,spans,decision,pattern,issues=a.extract_fields(raw)
        self.assertFalse(issues)
        self.assertEqual('sim',decision)
        self.assertEqual('Factory Method',pattern)
        for name,span in spans.items():self.assertEqual(raw[span['inicio']:span['fim']],fields[name])
        self.assertIn('  Segunda linha.',fields['justificativa'])

    def test_inconclusivo_nao_e_negativo_e_mencao_na_justificativa_nao_muda_padrao(self):
        raw='Oportunidade: inconclusivo\nPadrão recomendado: inconclusivo\nLocal: indefinido\nJustificativa: Talvez Strategy ou Observer.'
        _,_,decision,pattern,issues=a.extract_fields(raw)
        self.assertFalse(issues)
        self.assertEqual('inconclusivo',decision)
        self.assertEqual('inconclusivo',pattern)
        self.assertIsNone(a.boolean_decision(row(True,decision,pattern)))

    def test_rotulos_duplicados_e_contraditorios_exigem_revisao(self):
        raw='Oportunidade: não\nOportunidade: sim\nPadrão recomendado: Strategy\nLocal: X\nJustificativa: X'
        *_,issues=a.extract_fields(raw)
        self.assertIn('rotulo_repetido:oportunidade',issues)
        self.assertIn('contradicao_entre_campos',issues)
        *_,issues=a.extract_fields('Texto livre sem rótulos')
        self.assertIn('decisao_nao_interpretavel',issues)

    def test_denominadores_incluem_inconclusivos_e_controles(self):
        data=[row(True,'sim'),row(True,'nao','nenhum'),row(True,'inconclusivo','inconclusivo'),
              row(False,'sim'),row(False,'nao','nenhum'),row(False,'inconclusivo','inconclusivo')]
        result=a.metrics(data)
        for key in ['TP','FN','FP','TN','U_positivo','U_controle']:self.assertEqual(1,result[key])
        self.assertEqual(1/3,result['recall'])
        self.assertEqual(1/3,result['taxa_falsos_positivos'])
        self.assertEqual(1/2,result['recall_decisoes_conclusivas'])
        self.assertIsNone(a.ratio(0,0))

    def test_alternativa_condicional_nao_e_acerto_estrito(self):
        r=row(True,'sim','Proxy',['Proxy']);r['padrao_esperado']='Decorator'
        self.assertEqual('alternativa_condicional_revisar',a.pattern_result(r))
        result=a.metrics([r])
        self.assertEqual(0,result['padrao_exato_positivos'])
        self.assertEqual(1,result['alternativas_condicionais'])
        self.assertIsNone(a.majority(['sim','nao','inconclusivo']))

    def test_fluxo_completo_formularios_e_protecao_do_trabalho_humano(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            with patch.object(a.c,'post',side_effect=AssertionError('Não usar rede')), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(0,a.main(['--saida',str(out)]))
            audit=json.loads((out/'auditoria.json').read_text())
            self.assertEqual(288,audit['combinacoes_unicas'])
            self.assertEqual(0,audit['problemas_integridade'])
            self.assertEqual(8,len(audit['excluidos']))
            all_rows=json.loads((out/'classificacoes_288.json').read_text())
            by_id={r['id']:r for r in all_rows}
            for filename,count in [('avaliacao_humana.csv',96),('avaliacao_humana_C01_C08.csv',32),('avaliacao_humana_C09_C16.csv',32),('avaliacao_humana_C17_C24.csv',32)]:
                with (out/filename).open(newline='') as f:forms=list(csv.DictReader(f))
                self.assertEqual(count,len(forms))
                for form in forms:
                    self.assertEqual(1,int(form['repeticao']))
                    self.assertEqual(by_id[form['id']]['resposta_original'],form['resposta_original'])
                    self.assertTrue(all(form[k]=='' for k in a.HUMAN))
            for row_ in all_rows:
                raw=json.loads((a.c.ROOT/row_['arquivo_origem']).read_text())['raw_response']
                self.assertEqual(raw,row_['resposta_original'])
            form=out/'avaliacao_humana.csv'
            with form.open(newline='') as f:
                reader=csv.DictReader(f);fields=reader.fieldnames;forms=list(reader)
            forms[0]['avaliador']='TESTE FICTÍCIO TEMPORÁRIO'
            a.c.write_csv(form,forms,fields)
            before=form.read_bytes()
            with contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):a.main(['--saida',str(out)])
            self.assertEqual(before,form.read_bytes())
