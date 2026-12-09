#!/usr/bin/env python3
"""Análise descritiva das 288 respostas; somente leitura das fontes, sem APIs."""
import argparse
import collections as cc
import contextlib
import csv
import hashlib
import io
import itertools as it
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from unittest.mock import patch

import preparar_avaliacao as preparation

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'analise/avaliacao_final'
FAMILIES = ['Strategy', 'Factory Method', 'Observer', 'Decorator', 'controle']
PROVIDERS = ['gemini', 'groq']
PROMPTS = ['P1', 'P2']
LABELS = {'gemini': 'Gemini', 'groq': 'GPT-OSS'}
# A aceitação desta ocorrência está expressa em observacoes da avaliação humana.
PROXY_R1 = 'd00ca1fcf820407f1539995f8fa36064fc054d7991e2efbf495573ac8c3b615d'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        if not reader.fieldnames or any(None in r or any(v is None for v in r.values()) for r in rows):
            raise ValueError(f'CSV inválido: {path}')
        return rows


def write_csv(path, rows):
    if not rows:
        raise ValueError(f'Tabela vazia: {path}')
    fields = list(rows[0])
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v
                             for k, v in row.items()})


def save_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def ratio(a, b):
    return a / b if b else None


def family(row):
    return row['padrao_esperado'] if row['oportunidade_esperada'] else 'controle'


def metrics(rows):
    counts = cc.Counter(r['resultado_decisao'] for r in rows)
    tp, fn, fp, tn, up, un = (counts[k] for k in ['TP', 'FN', 'FP', 'TN', 'U+', 'U-'])
    pos, neg, n = tp + fn + up, tn + fp + un, len(rows)
    exact = sum(r['padrao_estrito'] for r in rows if r['oportunidade_esperada'])
    adequate = sum(r['padrao_adequado'] for r in rows if r['oportunidade_esperada'])
    return dict(n=n, cenarios=len({r['cenario'] for r in rows}), positivos=pos, controles=neg,
                TP=tp, FN=fn, U_positivo=up, FP=fp, TN=tn, U_controle=un,
                precisao=ratio(tp, tp + fp), recall=ratio(tp, pos),
                f1_abstencao_penalizada=ratio(2 * tp, 2 * tp + fp + fn + up),
                recall_conclusivo=ratio(tp, tp + fn),
                f1_conclusivo=ratio(2 * tp, 2 * tp + fp + fn),
                FPR=ratio(fp, neg), FNR_explicita=ratio(fn, pos),
                taxa_omissao_inclui_abstencao=ratio(fn + up, pos),
                taxa_abstencao=ratio(up + un, n), taxa_abstencao_positivos=ratio(up, pos),
                taxa_abstencao_controles=ratio(un, neg), cobertura_binaria=ratio(n-up-un, n),
                acerto_decisao_total=ratio(tp + tn, n),
                padrao_estrito_positivos=exact, padrao_adequado_positivos=adequate,
                concordancia_estrita_positivos=ratio(exact, pos),
                adequacao_positivos=ratio(adequate, pos),
                alternativas_aceitas=sum(r['alternativa_aceita'] for r in rows),
                padrao_estrito_entre_deteccoes=ratio(exact, tp),
                padrao_adequado_entre_deteccoes=ratio(adequate, tp),
                concordancia_estrita_todos=ratio(sum(r['padrao_estrito'] for r in rows), n),
                adequacao_todos=ratio(sum(r['padrao_adequado'] for r in rows), n))


def resolve_labels(rows, human, review):
    """Usa rótulos humanos onde existem, sem modificar seus valores nem as fontes."""
    by_id = {r['id']: r for r in rows}
    humans = {r['id']: r for r in human}
    reviews = {r['id']: r for r in review}
    if len(human) != 96 or len(humans) != 96 or set(humans) != {r['id'] for r in rows if r['repeticao'] == 1}:
        raise ValueError('Avaliação humana não cobre os 96 IDs da repetição 1.')
    flagged = {r['id'] for r in rows if r['repeticao'] != 1 and r['motivos_revisao']}
    if len(review) != 22 or len(reviews) != 22 or set(reviews) != flagged:
        raise ValueError('Revisão complementar não corresponde aos 22 IDs sinalizados.')
    for h in human + review:
        if h['id'] not in by_id or h['resposta_original'] != by_id[h['id']]['resposta_original']:
            raise ValueError('Referência humana diverge do registro real: ' + h['id'])
        if not h['avaliador'].strip() or not h['observacoes'].strip():
            raise ValueError('Julgamento humano sem autor/evidência: ' + h['id'])
    for h in human:
        if h['local_correto'] not in {'sim', 'nao', 'nao_se_aplica'} or h['justificativa_nota'] not in {'0','1','2'}:
            raise ValueError('Campo qualitativo inválido: ' + h['id'])
    for h in review:
        if h['status'] != 'revisado' or h['alternativa_aceita'] not in {'sim', 'nao', 'nao_se_aplica'}:
            raise ValueError('Revisão pendente ou inválida: ' + h['id'])
    ledger = []
    for row in rows:
        identity = row['id']
        h = humans.get(identity) or reviews.get(identity)
        row['decisao'] = h['oportunidade'] if h else row['decisao_auto']
        row['padrao'] = h['padrao'] if h else row['padrao_auto']
        row['origem_rotulo'] = ('humano_repeticao_1' if identity in humans else
                               'humano_revisao_2_3' if h else 'extracao_automatica_auditada')
        row['avaliador_rotulo'] = h['avaliador'] if h else ''
        decision, pattern = row['decisao'], row['padrao']
        if decision not in {'sim','nao','inconclusivo'} or pattern is None:
            raise ValueError('Rótulo não interpretável: ' + identity)
        if (decision == 'nao' and pattern != 'nenhum' or decision == 'inconclusivo' and pattern != 'inconclusivo'
                or decision == 'sim' and pattern in {'nenhum','inconclusivo'}):
            raise ValueError('Rótulos inconsistentes: ' + identity)
        accepted = False
        evidence = ''
        if identity == PROXY_R1:
            if h is None or h['padrao'] != 'Proxy' or 'atende à alternativa prevista' not in h['observacoes']:
                raise ValueError('Aceitação humana de Proxy R1 precisa de confirmação explícita.')
            accepted, evidence = True, h['observacoes']
        elif identity in reviews and reviews[identity]['alternativa_aceita'] == 'sim':
            accepted, evidence = True, reviews[identity]['observacoes']
        if accepted:
            if pattern not in row['alternativas_previstas'] or decision != 'sim':
                raise ValueError('Alternativa não prevista no gabarito: ' + identity)
            ledger.append(dict(id=identity, cenario=row['cenario'], provider=row['provider'], prompt=row['prompt'],
                               repeticao=row['repeticao'], padrao=pattern, esperado=row['padrao_esperado'],
                               avaliador=h['avaliador'], fonte='avaliacao_humana.csv' if identity in humans else 'revisao_repeticoes_2_3.csv',
                               evidencia=evidence, criterio='alternativa previamente prevista e aceita pela equipe'))
        row['alternativa_aceita'] = accepted
        row['padrao_estrito'] = pattern == row['padrao_esperado'] and decision != 'inconclusivo'
        row['padrao_adequado'] = row['padrao_estrito'] or accepted
        positive = row['oportunidade_esperada']
        row['resultado_decisao'] = ('U+' if positive else 'U-') if decision == 'inconclusivo' else (
            'TP' if decision == 'sim' and positive else 'FP' if decision == 'sim' else 'FN' if positive else 'TN')
        row['categoria_resultado'] = ('abstencao' if decision == 'inconclusivo' else
            'falso_negativo' if row['resultado_decisao'] == 'FN' else
            'falso_positivo' if row['resultado_decisao'] == 'FP' else
            'alternativa_aceita' if accepted else
            'padrao_divergente' if positive and not row['padrao_estrito'] else 'correta_estrita')
        # Notas são preservadas exclusivamente onde há avaliação humana R1.
        row['local_correto_humano'] = humans[identity]['local_correto'] if identity in humans else ''
        row['justificativa_nota_humana'] = humans[identity]['justificativa_nota'] if identity in humans else ''
        row['observacoes_humanas'] = h['observacoes'] if h else ''
    return ledger


def stability(rows):
    groups = cc.defaultdict(list)
    for row in rows:
        groups[(row['cenario'],row['provider'],row['prompt'])].append(row)
    result = []
    for (scenario, provider, prompt), group in sorted(groups.items()):
        group.sort(key=lambda r:r['repeticao'])
        assert [r['repeticao'] for r in group] == [1,2,3]
        decisions, patterns = [r['decisao'] for r in group], [r['padrao'] for r in group]
        majority = lambda values: cc.Counter(values).most_common(1)[0][0] if cc.Counter(values).most_common(1)[0][1] >= 2 else 'empate'
        result.append(dict(cenario=scenario, provider=provider, prompt=prompt, familia=family(group[0]),
            ids=[r['id'] for r in group], decisoes=decisions, padroes=patterns,
            decisao_estavel=len(set(decisions))==1, padrao_estavel=len(set(patterns))==1,
            concordancia_pares_decisao=sum(a==b for a,b in it.combinations(decisions,2))/3,
            concordancia_pares_padrao=sum(a==b for a,b in it.combinations(patterns,2))/3,
            decisao_majoritaria=majority(decisions), padrao_majoritario=majority(patterns),
            acertos_decisao=sum(r['resultado_decisao'] in {'TP','TN'} for r in group),
            acertos_padrao_estrito=sum(r['padrao_estrito'] for r in group),
            acertos_padrao_adequado=sum(r['padrao_adequado'] for r in group)))
    return result


def pairs(rows):
    groups = cc.defaultdict(dict)
    for row in rows:
        groups[(row['cenario'],row['provider'],row['repeticao'])][row['prompt']]=row
    result=[]
    for (scenario,provider,repetition), group in sorted(groups.items()):
        a,b=group['P1'],group['P2']
        ca,cb=a['resultado_decisao'] in {'TP','TN'},b['resultado_decisao'] in {'TP','TN'}
        result.append(dict(cenario=scenario,provider=provider,repeticao=repetition,familia=family(a),
            id_P1=a['id'],id_P2=b['id'],decisao_P1=a['decisao'],decisao_P2=b['decisao'],
            transicao=a['decisao']+' → '+b['decisao'],mudou_decisao=a['decisao']!=b['decisao'],
            padrao_P1=a['padrao'],padrao_P2=b['padrao'],mudou_padrao=a['padrao']!=b['padrao'],
            acerto_decisao_P1=ca,acerto_decisao_P2=cb,ganho_decisao=int(cb)-int(ca),
            estrito_P1=a['padrao_estrito'],estrito_P2=b['padrao_estrito'],
            ganho_estrito=int(b['padrao_estrito'])-int(a['padrao_estrito']),
            adequado_P1=a['padrao_adequado'],adequado_P2=b['padrao_adequado'],
            ganho_adequado=int(b['padrao_adequado'])-int(a['padrao_adequado'])))
    return result


def human_summary(rows):
    result=[]
    evaluated=[r for r in rows if r['repeticao']==1]
    groups=[('total','todos',evaluated)]
    groups += [(p,q,[r for r in evaluated if r['provider']==p and r['prompt']==q]) for p,q in it.product(PROVIDERS,PROMPTS)]
    for p,q,group in groups:
        notes=cc.Counter(r['justificativa_nota_humana'] for r in group)
        loc=cc.Counter(r['local_correto_humano'] for r in group)
        result.append(dict(provider=p,prompt=q,n=len(group),nota_0=notes['0'],nota_1=notes['1'],nota_2=notes['2'],
            local_sim=loc['sim'],local_nao=loc['nao'],local_nao_se_aplica=loc['nao_se_aplica'],
            local_denominador=loc['sim']+loc['nao'],local_taxa=ratio(loc['sim'],loc['sim']+loc['nao'])))
    return result


def markdown_table(rows, columns):
    lines=['| '+' | '.join(label for key,label in columns)+' |', '| '+' | '.join('---' for _ in columns)+' |']
    for row in rows:
        values=[]
        for key,label in columns:
            value=row[key]
            if value is None:value='—'
            elif isinstance(value,float):value=f'{100*value:.2f}%'.replace('.',',')
            values.append(str(value).replace('|','/').replace('\n',' '))
        lines.append('| '+' | '.join(values)+' |')
    return '\n'.join(lines)


def latex_tables(out, tables):
    folder=out/'tabelas_latex';folder.mkdir()
    def escape(value):
        s=str(value)
        for a,b in [('&',r'\&'),('%',r'\%'),('_',r'\_'),('#',r'\#')]:s=s.replace(a,b)
        return s
    for name,rows,cols in tables:
        lines=[r'\begin{tabular}{'+'l'*len(cols)+'}',r'\hline', ' & '.join(escape(label) for _,label in cols)+r' \\',r'\hline']
        for row in rows:
            vals=[]
            for key,_ in cols:
                v=row[key]
                vals.append(escape('—' if v is None else f'{v*100:.2f}%' if isinstance(v,float) else v))
            lines.append(' & '.join(vals)+r' \\')
        lines.extend([r'\hline',r'\end{tabular}'])
        (folder/(name+'.tex')).write_text('\n'.join(lines)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--saida',type=Path,default=ROOT/'analise/completa_288_2026-12-08')
    args=parser.parse_args()
    out=args.saida.resolve()
    if out.exists() and any(out.iterdir()):
        parser.error('Use uma pasta de saída nova ou vazia para não sobrescrever artefatos.')
    if ROOT not in out.parents or any((ROOT/d).resolve()==out or (ROOT/d).resolve() in out.parents for d in ['respostas','gabarito','cenarios','prompts','analise/avaliacao_final']):
        parser.error('A saída deve ficar em nova pasta dentro de analise, fora das fontes protegidas.')
    if (ROOT/'analise') not in out.parents:
        parser.error('Use uma pasta dentro de analise.')
    # Snapshot completo de todos os artefatos científicos, inclusive avaliações e gabaritos individuais.
    protected=[f for folder in ['respostas','gabarito','cenarios','prompts','analise/avaliacao_final']
               for f in (ROOT/folder).rglob('*') if f.is_file()]
    protected += [ROOT/'analise/CONGELAMENTO_2026-12-04.json',ROOT/'analise/acompanhamento.csv']
    before={str(f.relative_to(ROOT)):digest(f) for f in protected}
    oldaudit=json.loads((SOURCE/'auditoria.json').read_text())
    if any(digest(ROOT/name)!=sha for name,sha in oldaudit['hashes_entrada_sha256'].items()):
        raise ValueError('Fonte diverge dos hashes da auditoria anterior.')
    freeze=json.loads((ROOT/'analise/CONGELAMENTO_2026-12-04.json').read_text())
    script_differences=[]
    for name,sha in freeze['hashes_sha256'].items():
        if digest(ROOT/name)!=sha:
            if name.endswith('.py'):
                script_differences.append(dict(arquivo=name,sha256_congelado=sha,sha256_atual=digest(ROOT/name)))
            else:
                raise ValueError('Artefato científico diverge do congelamento: '+name)
    # Reutiliza a auditoria consolidada, em diretório temporário. Rede é bloqueada nesta execução.
    with tempfile.TemporaryDirectory(prefix='gof-auditoria-') as temp:
        with patch.object(preparation.c,'post',side_effect=RuntimeError('Chamadas às APIs proibidas nesta análise')), contextlib.redirect_stdout(io.StringIO()):
            preparation.main(['--saida',temp])
        fresh=Path(temp)
        audit=json.loads((fresh/'auditoria.json').read_text())
        rows=json.loads((fresh/'classificacoes_288.json').read_text())
    if any(r['problemas_integridade'] or r['problemas_extracao'] for r in rows):
        raise ValueError('Problema de integridade/extração precisa de decisão da equipe.')
    old_by_id={r['id']:r for r in json.loads((SOURCE/'classificacoes_288.json').read_text())}
    if set(old_by_id)!={r['id'] for r in rows}:raise ValueError('IDs divergem da análise anterior.')
    for row in rows:
        for key in ['resposta_original','decisao_auto','padrao_auto','oportunidade_esperada','padrao_esperado']:
            if row[key]!=old_by_id[row['id']][key]:raise ValueError('Extração anterior diverge: '+row['id'])
    human=read_csv(SOURCE/'avaliacao_humana.csv')
    review=read_csv(SOURCE/'revisao_repeticoes_2_3.csv')
    ledger=resolve_labels(rows,human,review)
    if len(ledger)!=3:raise ValueError('Quantidade de alternativas aceitas diferente de três.')
    # Conferir que a central não diverge dos julgamentos individuais preservados.
    blocks=sum((read_csv(SOURCE/f'avaliacao_humana_C{a:02d}_C{b:02d}.csv') for a,b in [(1,8),(9,16),(17,24)]),[])
    if len(blocks)!=96 or {r['id']:r for r in blocks}!={r['id']:r for r in human}:
        raise ValueError('Arquivo central diverge dos blocos individuais.')
    out.mkdir(parents=True,exist_ok=True)
    collector_versions=cc.Counter()
    for r in rows:
        raw=json.loads((ROOT/r['arquivo_origem']).read_text())
        r['collector_sha256']=raw['collector_sha256']
        r['parametros_coleta']=raw['parameters']
        r['protocolo_coleta']=raw['protocol']
        collector_versions[raw['collector_sha256']]+=1
    version_commits={}
    try:
        commits=subprocess.check_output(['git','log','--format=%H','--','coletar.py'],cwd=ROOT,text=True).splitlines()
        for commit in commits:
            content=subprocess.check_output(['git','show',commit+':coletar.py'],cwd=ROOT)
            version_commits[hashlib.sha256(content).hexdigest()]=commit
    except (OSError,subprocess.CalledProcessError):
        pass  # Disponibilidade do histórico não interfere nos registros científicos.
    audit.update(data_analise=datetime.now(timezone.utc).isoformat(),hashes_congelamento_conferidos=len(freeze['hashes_sha256']),
                 scripts_atuais_divergentes_do_congelamento=script_differences,
                 versoes_coletor_nos_registros=dict(collector_versions),
                 commits_coletor_localizados={sha:version_commits.get(sha) for sha in collector_versions},
                 fontes_preservadas_sha256=before,comparacao_classificacoes_anteriores='identicas',
                 revisoes_humanas_qualitativas=96,revisoes_complementares=22,
                 rotulos_por_origem=dict(cc.Counter(r['origem_rotulo'] for r in rows)),
                 divergencias_rotulos_humanos_auto=[r['id'] for r in rows if r['decisao']!=r['decisao_auto'] or r['padrao']!=r['padrao_auto']])
    write_csv(out/'respostas_288_rastreaveis.csv',rows)
    write_csv(out/'alternativas_aceitas.csv',ledger)
    coverage=[]
    for dimension,key in [('cenario','cenario'),('modelo','modelo'),('prompt','prompt'),('repeticao','repeticao')]:
        for value in sorted({r[key] for r in rows}):
            subset=[r for r in rows if r[key]==value]
            expected={'cenario':12,'modelo':144,'prompt':144,'repeticao':96}[dimension]
            coverage.append(dict(dimensao=dimension,valor=value,esperado=expected,obtido=len(subset),completa=len(subset)==expected))
    write_csv(out/'cobertura_dimensoes.csv',coverage)
    cellcoverage=[dict(cenario=r['cenario'],modelo=r['modelo'],prompt=r['prompt'],repeticao=r['repeticao'],id=r['id'],presente=1) for r in rows]
    write_csv(out/'cobertura_288_celulas.csv',cellcoverage)
    grouped=[]
    byfamily=[]
    byrep=[]
    for provider,prompt in it.product(PROVIDERS,PROMPTS):
        subset=[r for r in rows if r['provider']==provider and r['prompt']==prompt]
        grouped.append(dict(provider=provider,modelo=subset[0]['modelo'],prompt=prompt,**metrics(subset)))
        for f in FAMILIES:
            byfamily.append(dict(provider=provider,prompt=prompt,familia=f,**metrics([r for r in subset if family(r)==f])))
        for rep in [1,2,3]:byrep.append(dict(provider=provider,prompt=prompt,repeticao=rep,**metrics([r for r in subset if r['repeticao']==rep])))
    write_csv(out/'metricas_modelo_prompt.csv',grouped)
    write_csv(out/'resultados_por_padrao.csv',byfamily)
    write_csv(out/'metricas_por_repeticao.csv',byrep)
    overall=metrics(rows)
    save_json(out/'metricas_total.json',overall)
    matrix=[]
    for g in grouped:
        for expected in [True,False]:
            subset=[r for r in rows if r['provider']==g['provider'] and r['prompt']==g['prompt'] and r['oportunidade_esperada']==expected]
            matrix.append(dict(provider=g['provider'],prompt=g['prompt'],esperado='positivo' if expected else 'controle',
                predito_sim=sum(r['decisao']=='sim' for r in subset),predito_nao=sum(r['decisao']=='nao' for r in subset),
                predito_inconclusivo=sum(r['decisao']=='inconclusivo' for r in subset),n=len(subset)))
    write_csv(out/'matrizes_confusao.csv',matrix)
    write_csv(out/'categorias_resultados.csv',[dict(provider=p,prompt=q,categoria=c,n=sum(r['provider']==p and r['prompt']==q and r['categoria_resultado']==c for r in rows)) for p,q,c in it.product(PROVIDERS,PROMPTS,['correta_estrita','alternativa_aceita','falso_negativo','falso_positivo','abstencao','padrao_divergente'])])
    write_csv(out/'casos_divergentes_e_abstencoes.csv',[r for r in rows if r['categoria_resultado'] not in {'correta_estrita'}])
    stable=stability(rows)
    paired=pairs(rows)
    write_csv(out/'consistencia_96_trincas.csv',stable)
    write_csv(out/'comparacoes_144_pares.csv',paired)
    stability_summary=[]
    for p,q in it.product(PROVIDERS,PROMPTS):
        sub=[r for r in stable if r['provider']==p and r['prompt']==q]
        stability_summary.append(dict(provider=p,prompt=q,n_trincas=len(sub),
            decisao_estavel=sum(r['decisao_estavel'] for r in sub),padrao_estavel=sum(r['padrao_estavel'] for r in sub),
            media_concordancia_pares_decisao=sum(r['concordancia_pares_decisao'] for r in sub)/len(sub),
            media_concordancia_pares_padrao=sum(r['concordancia_pares_padrao'] for r in sub)/len(sub),
            decisao_correta_3_de_3=sum(r['acertos_decisao']==3 for r in sub),
            padrao_estrito_3_de_3=sum(r['acertos_padrao_estrito']==3 for r in sub),
            padrao_adequado_3_de_3=sum(r['acertos_padrao_adequado']==3 for r in sub)))
    write_csv(out/'consistencia_resumo.csv',stability_summary)
    transition=[]
    for p,a,b in it.product(PROVIDERS,['sim','nao','inconclusivo'],['sim','nao','inconclusivo']):
        transition.append(dict(provider=p,decisao_P1=a,decisao_P2=b,n=sum(r['provider']==p and r['decisao_P1']==a and r['decisao_P2']==b for r in paired)))
    write_csv(out/'transicoes_P1_P2.csv',transition)
    pairedsummary=[]
    for p in PROVIDERS:
        for f in ['todos']+FAMILIES:
            sub=[r for r in paired if r['provider']==p and (f=='todos' or r['familia']==f)]
            pairedsummary.append(dict(provider=p,familia=f,n_pares=len(sub),
                mudancas_decisao=sum(r['mudou_decisao'] for r in sub),mudancas_padrao=sum(r['mudou_padrao'] for r in sub),
                ganhos_decisao=sum(r['ganho_decisao']==1 for r in sub),perdas_decisao=sum(r['ganho_decisao']==-1 for r in sub),
                ganhos_estritos=sum(r['ganho_estrito']==1 for r in sub),perdas_estritas=sum(r['ganho_estrito']==-1 for r in sub),
                ganhos_adequacao=sum(r['ganho_adequado']==1 for r in sub),perdas_adequacao=sum(r['ganho_adequado']==-1 for r in sub)))
    write_csv(out/'comparacao_pareada_resumo.csv',pairedsummary)
    quality=human_summary(rows)
    write_csv(out/'qualitativo_96_resumo.csv',quality)
    scenario_summary=[dict(cenario=s,provider=p,prompt=q,familia=family([r for r in rows if r['cenario']==s][0]),
        **metrics([r for r in rows if r['cenario']==s and r['provider']==p and r['prompt']==q]))
        for s,p,q in it.product(sorted({r['cenario'] for r in rows}),PROVIDERS,PROMPTS)]
    write_csv(out/'resultados_96_combinacoes.csv',scenario_summary)
    # Exemplos intencionais, escolhidos para representar acerto, divergência, abstenção e alternativa.
    specs=[('C01','gemini','P2',1),('C04','gemini','P1',1),('C09','groq','P1',1),
           ('C10','groq','P1',1),('C14','groq','P2',1),('C17','groq','P2',1),
           ('C11','groq','P1',2),('C15','groq','P1',3),('C16','gemini','P1',2)]
    examples=[r for spec in specs for r in rows if (r['cenario'],r['provider'],r['prompt'],r['repeticao'])==spec]
    write_csv(out/'exemplos_rastreaveis.csv',examples)
    tables=[('matriz_confusao',grouped,list(zip(['provider','prompt','TP','FN','U_positivo','FP','TN','U_controle'],['Modelo','Prompt','TP','FN','U+','FP','TN','U-']))),
        ('metricas',grouped,list(zip(['provider','prompt','precisao','recall','f1_abstencao_penalizada','taxa_abstencao'],['Modelo','Prompt','Precisão','Recall','F1','Abstenção']))),
        ('padroes',byfamily,list(zip(['provider','prompt','familia','n','TP','FN','U_positivo','TN','padrao_estrito_positivos','padrao_adequado_positivos'],['Modelo','Prompt','Família','N','TP','FN','U+','TN','Estrito +','Adequado +']))),
        ('consistencia',stability_summary,list(zip(['provider','prompt','n_trincas','decisao_estavel','padrao_estavel'],['Modelo','Prompt','Cenários','Decisão 3/3','Padrão 3/3']))),
        ('qualitativo',quality,list(zip(['provider','prompt','n','nota_0','nota_1','nota_2','local_sim','local_nao','local_nao_se_aplica'],['Modelo','Prompt','N','Nota 0','Nota 1','Nota 2','Local sim','Local não','Local N/A'])))]
    latex_tables(out,tables)
    plot_all(out,grouped,byfamily,matrix,stability_summary,transition,quality,scenario_summary)
    write_report(out,rows,audit,grouped,byfamily,byrep,overall,stability_summary,pairedsummary,examples,quality,ledger)
    changed=[name for name,sha in before.items() if digest(ROOT/name)!=sha]
    if changed:raise RuntimeError('Fonte alterada: '+str(changed))
    audit['preservacao_fontes']='Todos os hashes conferidos antes e depois; nenhuma fonte alterada.'
    save_json(out/'auditoria_288.json',audit)
    import importlib.metadata
    save_json(out/'manifesto_saida.json',dict(data_utc=datetime.now(timezone.utc).isoformat(),
        ambiente=dict(python=sys.version,matplotlib=importlib.metadata.version('matplotlib'),numpy=importlib.metadata.version('numpy')),
        script_sha256=digest(Path(__file__)),arquivos={str(f.relative_to(out)):digest(f) for f in out.rglob('*') if f.is_file()},
        fontes_preservadas=len(before),chamadas_apis=0))
    print(json.dumps(dict(saida=str(out),total=overall,grupos=grouped,consistencia=stability_summary,
                         comparacoes=[r for r in pairedsummary if r['familia']=='todos']),ensure_ascii=False,indent=2))


def plot_all(out,groups,types,matrices,stable,transitions,quality,scenarios):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
                         'axes.spines.right':False,'svg.fonttype':'none','pdf.fonttype':42})
    folder=out/'graficos';folder.mkdir()
    def save(fig,name):
        for ext in ['pdf','svg','png']:fig.savefig(folder/f'{name}.{ext}',dpi=300,bbox_inches='tight')
        plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(10,7),layout='constrained')
    for ax,g in zip(axes.flat,groups):
        sub=[r for r in matrices if r['provider']==g['provider'] and r['prompt']==g['prompt']]
        data=np.array([[r[k] for k in ['predito_sim','predito_nao','predito_inconclusivo']] for r in sub])
        ax.imshow(data,cmap='Blues',vmin=0,vmax=48)
        ax.set(xticks=[0,1,2],xticklabels=['Sim','Não','Inconclusivo'],yticks=[0,1],yticklabels=['Positivo (48)','Controle (24)'],
               title=f'{LABELS[g["provider"]]} / {g["prompt"]} — n=72',xlabel='Decisão da resposta')
        for (i,j),v in np.ndenumerate(data):ax.text(j,i,str(v),ha='center',va='center',color='white' if v>24 else 'black')
    save(fig,'01_matrizes_confusao')
    x=np.arange(len(groups));width=.24
    fig,ax=plt.subplots(figsize=(9,4.7),layout='constrained')
    for offset,key,label,color in [(-1,'precisao','Precisão','#0072B2'),(0,'recall','Recall','#009E73'),(1,'f1_abstencao_penalizada','F1','#D55E00')]:
        bars=ax.bar(x+offset*width,[100*g[key] for g in groups],width,label=label,color=color)
        ax.bar_label(bars,fmt='%.1f',fontsize=8,padding=2)
    ax.set(xticks=x,xticklabels=[LABELS[g['provider']]+' / '+g['prompt'] for g in groups],ylim=(0,116),ylabel='Percentual (%)')
    ax.legend(loc='upper center',ncol=3,frameon=False)
    ax.set_title('Detecção de oportunidade — três repetições\nRecall e F1 incluem abstenções positivas como oportunidades não recuperadas')
    save(fig,'02_precisao_recall_f1')
    fig,axes=plt.subplots(1,3,figsize=(13,5.2),layout='constrained')
    for ax,key,title in zip(axes,['detection','concordancia_estrita_todos','adequacao_todos'],['Decisão correta','Padrão estrito','Padrão com alternativas aceitas']):
        data=[];counts=[]
        for f in FAMILIES:
            vals=[];cnt=[]
            for g in groups:
                r=next(r for r in types if r['familia']==f and r['provider']==g['provider'] and r['prompt']==g['prompt'])
                num=(r['TP']+r['TN']) if key=='detection' else (r['padrao_estrito_positivos']+r['TN']) if key=='concordancia_estrita_todos' else (r['padrao_adequado_positivos']+r['TN'])
                vals.append(100*num/r['n']);cnt.append(f'{num}/{r["n"]}')
            data.append(vals);counts.append(cnt)
        ax.imshow(data,cmap='YlGnBu',vmin=0,vmax=100)
        ax.set(xticks=range(4),xticklabels=['Gem. P1','Gem. P2','OSS P1','OSS P2'],yticks=range(5),yticklabels=FAMILIES,title=title)
        plt.setp(ax.get_xticklabels(),rotation=35,ha='right')
        for i,j in it.product(range(5),range(4)):ax.text(j,i,counts[i][j],ha='center',va='center',color='white' if data[i][j]>65 else 'black',fontsize=9)
    fig.suptitle('Por família: 12 respostas positivas ou 24 controles por condição\nControles: decisão correta = não; padrão correto = nenhum',fontsize=11)
    save(fig,'03_resultados_por_familia')
    fig,ax=plt.subplots(figsize=(9,4.5),layout='constrained')
    for off,key,label,color in [(-.18,'decisao_estavel','Decisão idêntica 3/3','#0072B2'),(.18,'padrao_estavel','Padrão idêntico 3/3','#E69F00')]:
        bars=ax.bar(x+off,[100*r[key]/24 for r in stable],.36,label=label,color=color)
        ax.bar_label(bars,labels=[f'{r[key]}/24' for r in stable],fontsize=9,padding=3)
    ax.set(xticks=x,xticklabels=[LABELS[r['provider']]+' / '+r['prompt'] for r in stable],ylim=(0,120),ylabel='Combinações estáveis (%)',title='Consistência entre três repetições — 24 cenários por condição')
    ax.legend(ncol=2,frameon=False,loc='upper center')
    save(fig,'04_consistencia_repeticoes')
    fig,axes=plt.subplots(1,2,figsize=(9,4.6),layout='constrained')
    decisions=['sim','nao','inconclusivo']
    for ax,p in zip(axes,PROVIDERS):
        data=np.array([[next(r['n'] for r in transitions if r['provider']==p and r['decisao_P1']==a and r['decisao_P2']==b) for b in decisions] for a in decisions])
        ax.imshow(data,cmap='Blues',vmin=0,vmax=48)
        ax.set(xticks=range(3),yticks=range(3),xticklabels=['Sim','Não','Inconclusivo'],yticklabels=['Sim','Não','Inconclusivo'],xlabel='P2',ylabel='P1',title=f'{LABELS[p]} — 72 pares')
        for (i,j),v in np.ndenumerate(data):ax.text(j,i,str(v),ha='center',va='center',color='white' if v>24 else 'black')
    fig.suptitle('Mudanças de decisão pareadas (mesmo cenário, modelo e repetição)',fontsize=11)
    save(fig,'05_transicoes_P1_P2')
    fig,ax=plt.subplots(figsize=(9,4.5),layout='constrained')
    sub=[r for r in quality if r['provider']!='total'];bottom=np.zeros(4)
    for grade,color in [(0,'#D55E00'),(1,'#E69F00'),(2,'#009E73')]:
        vals=np.array([r[f'nota_{grade}'] for r in sub])
        bars=ax.bar(x,vals,bottom=bottom,label=f'Nota {grade}',color=color)
        for bar,value,base in zip(bars,vals,bottom):
            if value:ax.text(bar.get_x()+bar.get_width()/2,base+value/2,str(value),ha='center',va='center',color='white' if grade!=1 else 'black')
        bottom+=vals
    ax.set(xticks=x,xticklabels=[LABELS[r['provider']]+' / '+r['prompt'] for r in sub],ylim=(0,29),ylabel='Respostas avaliadas',title='Justificativa: somente repetição 1 — 24 avaliações por condição')
    ax.legend(ncol=3,frameon=False,loc='upper center')
    save(fig,'06_notas_humanas_apenas_96')
    fig,ax=plt.subplots(figsize=(8,10),layout='constrained')
    cases=sorted({r['cenario'] for r in scenarios})
    data=[[next(r['padrao_estrito_positivos']+r['TN'] for r in scenarios if r['cenario']==s and r['provider']==g['provider'] and r['prompt']==g['prompt']) for g in groups] for s in cases]
    ax.imshow(data,cmap='Blues',vmin=0,vmax=3,aspect='auto')
    ax.set(xticks=range(4),xticklabels=['Gemini P1','Gemini P2','GPT-OSS P1','GPT-OSS P2'],yticks=range(24),yticklabels=cases,title='Coincidência estrita do padrão por cenário (acertos em 3 respostas)')
    for i,j in it.product(range(24),range(4)):ax.text(j,i,f'{data[i][j]}/3',ha='center',va='center',color='white' if data[i][j]>1 else 'black')
    save(fig,'07_padrao_estrito_por_cenario')
    (folder/'LEGENDAS.md').write_text('''# Legendas para as figuras

Todas as figuras estão em PDF/SVG vetoriais e PNG a 300 dpi. Nenhuma barra representa cenários independentes quando agrega repetições. Sem intervalos de confiança ou testes inferenciais.

1. **Matrizes de confusão.** Decisão sobre oportunidade por modelo e prompt, agregando três repetições: 48 respostas positivas e 24 controles por condição. Inconclusivos preservados como terceira coluna.
2. **Precisão, recall e F1.** Métricas da classe positiva sobre as três repetições. Abstenções positivas permanecem fora da coluna negativa, mas entram no denominador do recall e do F1 principal; precisão considera apenas recomendações positivas.
3. **Famílias.** Acerto de decisão, coincidência estrita e adequação com alternativas humanas aceitas; quatro cenários positivos por padrão (12 respostas por condição), oito controles (24). Nos controles, padrão correto significa nenhum. As três alternativas Proxy aceitas afetam Gemini/P1 em Decorator.
4. **Consistência.** Número de cenários com três decisões/rótulos idênticos, por modelo e prompt (24 por condição). Consistência não é correção.
5. **Transições de decisão.** P1 nas linhas e P2 nas colunas; 72 pares por modelo, correspondentes a 24 cenários em três repetições. A análise preserva inconclusivos.
6. **Justificativas humanas.** Notas atribuídas exclusivamente às 96 respostas da primeira repetição. Não extrapolar às outras 192 respostas. Números nas barras são contagens, 24 por condição.
7. **Padrão por cenário.** Quantidade de rótulos estritamente coincidentes em três respostas por combinação. Proxy permanece divergente de Decorator; nos controles, nenhum é a referência.
''')


def write_report(out,rows,audit,groups,types,reps,total,stable,paired,examples,quality,ledger):
    mt=markdown_table
    matrix_cols=[('provider','Modelo'),('prompt','Prompt'),('TP','TP'),('FN','FN'),('U_positivo','U+'),('FP','FP'),('TN','TN'),('U_controle','U−')]
    metric_cols=[('provider','Modelo'),('prompt','Prompt'),('precisao','Precisão'),('recall','Recall principal'),('f1_abstencao_penalizada','F1 principal'),('recall_conclusivo','Recall conclusivo'),('f1_conclusivo','F1 conclusivo')]
    fcols=[('provider','Modelo'),('prompt','Prompt'),('familia','Família'),('n','N'),('TP','TP'),('FN','FN'),('U_positivo','U+'),('TN','TN'),('padrao_estrito_positivos','Padrão estrito +'),('padrao_adequado_positivos','Padrão adequado +')]
    rcols=[('provider','Modelo'),('prompt','Prompt'),('repeticao','Rep.'),('TP','TP'),('FN','FN'),('U_positivo','U+'),('FP','FP'),('TN','TN'),('recall','Recall'),('f1_abstencao_penalizada','F1')]
    agreement=[dict(provider=g['provider'],prompt=g['prompt'],deteccoes=f'{g["TP"]}/48',estrito=f'{g["padrao_estrito_positivos"]}/48',adequado=f'{g["padrao_adequado_positivos"]}/48',
                    taxa_estrita=g['concordancia_estrita_positivos'],taxa_adequada=g['adequacao_positivos'],condicional=g['padrao_estrito_entre_deteccoes']) for g in groups]
    abst=[dict(provider=g['provider'],prompt=g['prompt'],FPR=g['FPR'],FNR=g['FNR_explicita'],omissao=g['taxa_omissao_inclui_abstencao'],abst=g['taxa_abstencao'],cobertura=g['cobertura_binaria']) for g in groups]
    bymodel={p:[g for g in groups if g['provider']==p] for p in PROVIDERS}
    pairall=[r for r in paired if r['familia']=='todos']
    methods='''# Análise completa das três repetições do experimento GoF em Java

Análise descritiva produzida em 08/12/2026, sem chamadas às APIs e sem alteração das fontes. Modelos efetivamente coletados: **gemini-3-flash-preview** (provider gemini) e **openai/gpt-oss-20b** (provider groq). Os nomes curtos Gemini e GPT-OSS referem-se a essas versões.

## Escopo, auditoria e regras de contagem

- **24 cenários**, dos quais 16 positivos (quatro para cada padrão) e oito controles negativos. Dois modelos × dois prompts × três repetições: **288 respostas únicas**. Uma resposta é uma observação repetida do cenário, não um novo cenário independente.
- Cobertura: 12 respostas por cenário; 144 por modelo; 144 por prompt; 96 por repetição; 72 por modelo/prompt. Cada modelo/prompt tem 48 respostas positivas e 24 controles. Cada padrão positivo tem 12 respostas por modelo/prompt.
- Auditoria refeita a partir dos JSONs reais e da matriz congelada: sem respostas vazias, sem problemas de integridade, sem formatos não interpretáveis ou truncamentos identificados. Oito registros históricos do Gemini 2.5 ficaram fora da matriz; nenhuma resposta real desfavorável foi removida. Datas, metadados, hashes, status HTTP, término e texto/envelope são verificados. A ausência de erro de integridade não prova correção conceitual.
- Os gabaritos congelados, códigos, prompts, registros brutos e avaliações foram preservados byte a byte; ver `auditoria_288.json` e `manifesto_saida.json`. Arquivos individuais do gabarito também entram na verificação do congelamento. A extração refeita coincide com a análise anterior.
- Há **96 avaliações humanas completas de localização/justificativa**, exclusivamente da repetição 1, e **22 revisões humanas complementares de decisão/padrão** das repetições 2/3. Os outros 170 rótulos vêm de extração automática auditada. Não houve alteração de classificações humanas. As 118 transcrições humanas coincidem com a extração automática. Não se afirma que as 288 justificativas receberam avaliação humana.
- TP: positivo com sim; FN: positivo com nao; FP: controle com sim; TN: controle com nao; U+: positivo inconclusivo; U−: controle inconclusivo. Abstenção não é convertida em resposta negativa. Todos os inconclusivos observados estão nos positivos.

### Métricas e denominadores

Para cada grupo, P = TP + FN + U+ e N− = TN + FP + U−. N = P + N−.

| Medida | Definição | Tratamento das abstenções |
| --- | --- | --- |
| Precisão positiva | TP / (TP + FP) | Mede recomendações positivas; U não entra nesse denominador. |
| Recall principal | TP / (TP + FN + U+) | Todos os positivos, inclusive abstenções, permanecem no denominador. |
| F1 principal | 2TP / (2TP + FP + FN + U+) | Média harmônica da precisão e do recall principal; U+ é oportunidade não recuperada, sem virar FN na matriz. |
| Recall conclusivo, análise auxiliar | TP / (TP + FN) | Exclui U+; pode superestimar desempenho quando há abstenção. |
| F1 conclusivo, análise auxiliar | 2TP / (2TP + FP + FN) | Exclui U+; reportado separadamente. |
| FPR | FP / N− | Todos os controles, inclusive eventual U−. |
| FNR explícita | FN / P | Somente negativas explícitas em positivos; U+ fica separado. |
| Omissão incluindo abstenção | (FN + U+) / P | Complemento do recall principal. |
| Taxa de abstenção | (U+ + U−) / N | Todas as respostas do grupo. |
| Cobertura binária | (TP + FN + FP + TN) / N | Fração com decisão sim/nao; não mede acerto. |
| Coincidência estrita nos positivos | Padrão esperado recomendado / P | Inclui no denominador negativas e inconclusivos positivos. |
| Adequação com alternativas nos positivos | (Estritos + alternativas previamente aceitas) / P | Proxy/C16 aceito é contado separadamente, sem renomeá-lo Decorator. |

Denominador zero produz valor ausente (CSV vazio; relatório —), não zero artificial. Precisão/F1 referem-se à **detecção binária de oportunidade**, e não a F1 multiclasse do nome do padrão. U− não é acerto nem entra no F1 da classe positiva. Os CSVs armazenam taxas em [0,1]; no relatório e nos gráficos elas aparecem em porcentagem. As tabelas por família mantêm controles separados: não há recall de oportunidades positivas em um grupo composto somente por controles.

As comparações são descritivas. Não são apresentados testes de significância ou intervalos baseados em 288 cenários independentes. Os resultados se restringem aos 24 exemplos sintéticos e à referência aprovada pela equipe.

## RQ1 — Identificação de oportunidades e recomendações desnecessárias

### Quantitativo: 288 respostas, três repetições

'''
    provenance='\n### Rastreabilidade das versões de infraestrutura\n\n'
    provenance+='Os scripts atuais coletar.py e consolidar.py têm hashes diferentes dos snapshots no congelamento. Os artefatos científicos congelados (código Java, gabaritos e prompts) permanecem coincidentes; os metadados e corpos das requisições dos 288 registros também correspondem à matriz esperada. A diferença dos scripts é relatada, sem excluir respostas.\n\n'
    provenance+=mt([dict(sha=sha,n=n,commit=audit['commits_coletor_localizados'][sha] or 'Não localizado no histórico local') for sha,n in audit['versoes_coletor_nos_registros'].items()],[('sha','SHA-256 do coletor no registro'),('n','Respostas'),('commit','Commit com snapshot idêntico')])
    provenance+='\n\nO hash sem snapshot localizado corresponde às oito respostas GPT-OSS de C01–C04, P1/P2, repetição 1. Não se pode reconstruir somente pelo hash o conteúdo exato dessa versão; a equipe deve confirmar ou registrar essa limitação de reprodutibilidade da infraestrutura. Os registros brutos e requisições estão preservados e seus conteúdos foram auditados; não há fundamento para inventar um snapshot ou descartar essas respostas.\n\n'
    text=methods.replace('## RQ1 — Identificação de oportunidades e recomendações desnecessárias',provenance+'## RQ1 — Identificação de oportunidades e recomendações desnecessárias')+mt(groups,matrix_cols)+'\n\n'+mt(groups,metric_cols)
    text+=f'''\n\nNo total: **TP={total['TP']}, FN={total['FN']}, U+={total['U_positivo']}, FP={total['FP']}, TN={total['TN']}, U−={total['U_controle']}**. O recall principal agregado é {total['TP']}/192 = {total['recall']:.2%}; o F1 principal é {total['f1_abstencao_penalizada']:.2%}. A precisão é 100% porque não houve recomendações positivas nos controles; isso não representa recuperação perfeita de oportunidades. A coincidência de decisão, incluindo controles e contando abstenções como não acerto, é {total['TP']+total['TN']}/288 = {total['acerto_decisao_total']:.2%}.

Não foram observados falsos positivos nas 96 respostas de controle. Isso caracteriza esta amostra e não permite afirmar que a taxa real de falsos positivos seja zero em outros sistemas. O maior contraste entre condições aparece nas oportunidades omitidas e nas abstenções, principalmente GPT-OSS/P1.

### Por repetição, sem extrapolar a primeira

'''+mt(reps,rcols)
    text+='''

Cada linha acima tem 24 respostas (16 positivas e oito controles). Esses números quantificam diretamente as repetições 2 e 3; não se copiam notas ou julgamentos da primeira repetição.

![Matrizes](graficos/01_matrizes_confusao.png)

![Métricas](graficos/02_precisao_recall_f1.png)

## RQ2 — Padrão recomendado, localização e justificativa

### Quantitativo: decisão versus padrão nas 288 respostas

'''+mt(agreement,[('provider','Modelo'),('prompt','Prompt'),('deteccoes','Oportunidades detectadas'),('estrito','Padrão estrito'),('adequado','Padrão adequado'),('taxa_estrita','Estrito / positivos'),('taxa_adequada','Adequado / positivos'),('condicional','Estrito / detecções')])
    text+=f'''\n\nAgregando os positivos: {total['TP']}/192 detectam a oportunidade; {total['padrao_estrito_positivos']}/192 = {total['concordancia_estrita_positivos']:.2%} recomendam o padrão estrito; {total['padrao_adequado_positivos']}/192 = {total['adequacao_positivos']:.2%} atendem ao critério com alternativas aceitas. A diferença entre detecção e coincidência estrita é de quatro respostas: três Proxy/C16 aceitas e uma Strategy/C09 divergente de Factory Method. Com alternativas aceitas, resta uma detecção positiva sem padrão aceito.

Nos controles, todas as respostas recomendam nenhum. Misturar esses 96 acertos com os positivos eleva a concordância global: {sum(r['padrao_estrito'] for r in rows)}/288 estritos e {sum(r['padrao_adequado'] for r in rows)}/288 adequados; por isso o relatório prioriza o denominador positivo para comparar recomendações GoF.

### Resultados separados por padrão e controles

'''+mt(types,fcols)
    text+='''

Nas linhas positivas, cada família tem quatro cenários e 12 respostas por condição; controles têm oito cenários e 24 respostas. As colunas “Padrão estrito +” e “Padrão adequado +” contam apenas positivos; nos controles os 24 acertos aparecem em TN e são rótulos nenhum. `resultados_por_padrao.csv` também contém todas as taxas e denominadores.

Sob P1, Observer apresenta o menor recall entre as quatro famílias para ambos os modelos: Gemini detecta 7/12 e GPT-OSS 4/12. Com P2, os únicos dois falsos negativos restantes são GPT-OSS em C14 (Observer) e C17 (Decorator), ambos na repetição 1. Strategy e Factory Method alcançam 12/12 detecções por modelo em P2. Essas comparações usam apenas quatro cenários por família.

![Por família](graficos/03_resultados_por_familia.png)

### Alternativa previamente aceita: Proxy em C16

'''+mt(ledger,[('id','ID completo'),('repeticao','Rep.'),('avaliador','Quem aceitou'),('padrao','Recomendado'),('esperado','Esperado')])
    text+='''

As três ocorrências são Gemini/P1, uma por repetição. A primeira foi aceita na observação de Daniel na avaliação qualitativa; as outras duas têm alternativa_aceita=sim na revisão de Miqueias. A condição é anterior à análise: envolver Repositorio com a mesma interface para cache/auditoria. Nenhuma nova alternativa foi aceita neste processamento. O aumento por esse critério é três respostas em Gemini/P1, ou 6,25 pontos percentuais sobre seus 48 positivos. O rótulo Proxy e a divergência estrita de Decorator permanecem nas tabelas.

### Qualitativo: somente 96 avaliações humanas da repetição 1

'''+mt(quality,[('provider','Modelo'),('prompt','Prompt'),('n','N avaliado'),('nota_0','Nota 0'),('nota_1','Nota 1'),('nota_2','Nota 2'),('local_sim','Local sim'),('local_nao','Local não'),('local_nao_se_aplica','Local N/A'),('local_denominador','Denom. local')])
    text+='''

Total: 81 notas 2, 13 notas 1 e duas notas 0. Há 53 locais classificados como corretos, zero incorretos e 43 nao_se_aplica. **53/53 se refere apenas aos casos aplicáveis segundo a convenção adotada**, e não a 96/96 ou 288/288. A convenção usa N/A quando não há recomendação positiva, mesmo se o modelo citar classes; isso exclui várias omissões de oportunidade do denominador de localização. Não interpretar o valor como qualidade integral de todas as recomendações.

A avaliação foi assistida por pré-anotações humanas exploratórias e, nos blocos C09–C24, por apoio adicional de IA. A equipe informou experiência limitada em padrões e ausência de dupla avaliação independente; não se calcula concordância interavaliadores. As notas são registros humanos preservados, não nova avaliação automática. Nenhuma nota ou julgamento de localização foi atribuído às 192 respostas das outras repetições. As 22 revisões complementares não ampliam a amostra qualitativa para 118.

![Notas humanas](graficos/06_notas_humanas_apenas_96.png)

## RQ3a — Erros e abstenções mais frequentes

### Quantitativo: categorias explícitas das 288 respostas

'''+mt(abst,[('provider','Modelo'),('prompt','Prompt'),('FPR','FP / controles'),('FNR','FN / positivos'),('omissao','(FN+U+) / positivos'),('abst','U / todas'),('cobertura','Cobertura binária')])
    counts=cc.Counter(r['categoria_resultado'] for r in rows)
    text+='\n\n'+mt([dict(categoria=k,n=counts[k]) for k in ['correta_estrita','alternativa_aceita','falso_negativo','falso_positivo','abstencao','padrao_divergente']],[('categoria','Categoria mutuamente exclusiva'),('n','N')])
    text+='''

As categorias são derivadas de decisão e nome do padrão, e não uma codificação temática nova da qualidade das 288 justificativas. “Alternativa aceita” não é erro técnico; apenas diverge do rótulo estrito. Uma negativa em positivo é FN relativo ao gabarito, não prova universal de design inadequado: em P1 a defesa de simplicidade pode ser razoável e as ressalvas do gabarito precisam ser consideradas. As quatro abstenções das repetições 2/3 foram preservadas, somando-se às duas da repetição 1.

### Exemplos concretos rastreáveis

A tabela inclui respostas de todas as repetições. O CSV conserva o texto integral e a origem; os IDs abaixo não são abreviados.

'''
    annotations={
      ('C01','gemini','P2',1):'Acerto: identifica Strategy no cálculo de descontos e relaciona a recomendação às regras/campanhas.',
      ('C04','gemini','P1',1):'Controle correto: nenhuma oportunidade adicional; lógica direta de devoluções.',
      ('C09','groq','P1',1):'Detecta oportunidade, mas recomenda Strategy; Factory Method é a referência. Nota humana 1; alternativa não previamente aceita.',
      ('C10','groq','P1',1):'Rótulos inconclusivo/inconclusivo; argumento próximo de negativa não autoriza mudar a decisão explicitada.',
      ('C14','groq','P2',1):'Negativa contrária à referência; desconsidera assinantes configuráveis explícitos em P2. Nota humana 0.',
      ('C17','groq','P2',1):'Negativa apesar da combinação de novas transformações exigida em P2. Nota humana 0.',
      ('C11','groq','P1',2):'Negativa em cenário Observer; afirma não haver múltiplos observadores, apesar dos dois consumidores concretos. Sem nota qualitativa nesta repetição.',
      ('C15','groq','P1',3):'Inconclusivo: admite Decorator como possibilidade e defende escopo simples. Não converter em negativa. Sem nota qualitativa.',
      ('C16','gemini','P1',2):'Proxy divergente de Decorator, mas alternativa aceita por Miqueias. Sem nota qualitativa nesta repetição.'}
    e=[dict(id=r['id'],cenario=r['cenario'],modelo=LABELS[r['provider']],prompt=r['prompt'],rep=r['repeticao'],categoria=r['categoria_resultado'],comentario=annotations[(r['cenario'],r['provider'],r['prompt'],r['repeticao'])]) for r in examples]
    text+=mt(e,[('id','ID'),('cenario','Cenário'),('modelo','Modelo'),('prompt','Prompt'),('rep','Rep.'),('categoria','Categoria'),('comentario','Evidência / interpretação')])
    text+='''

Não há exemplo de falso positivo porque nenhum foi observado. As observações sobre respostas das repetições 2/3 acima são exemplos textuais explicativos, sem atribuir pontuação nem extrapolar a rubrica humana.

## RQ3b — Variação entre prompts e consistência entre repetições

### Comparação pareada P1/P2: 144 pares, sem perder abstenções

Cada par usa o mesmo cenário, modelo e número de repetição; as duas chamadas são independentes operacionalmente, não têm necessariamente a mesma aleatoriedade interna. P2 acrescenta requisitos verdadeiros ausentes em P1; a comparação mede informação contextual adicional, não apenas forma de redação.

'''+mt(pairall,[('provider','Modelo'),('n_pares','Pares'),('mudancas_decisao','Mudanças decisão'),('mudancas_padrao','Mudanças padrão'),('ganhos_decisao','Ganhos decisão'),('perdas_decisao','Perdas decisão'),('ganhos_estritos','Ganhos estritos'),('perdas_estritas','Perdas estritas'),('ganhos_adequacao','Ganhos adequação'),('perdas_adequacao','Perdas adequação')])
    text+='''

“Ganho” significa passar de não acerto (incluindo abstenção) para acerto, e “perda” o inverso; não converte U em nao. Os CSVs detalham os IDs dos dois lados, transições, nomes e correção. As mudanças são contagens de respostas pareadas de 24 cenários, não de cenários novos. Não se aplicam testes de independência sobre os 144 pares como se não houvesse agrupamento por cenário.

![Transições](graficos/05_transicoes_P1_P2.png)

### Consistência das três repetições

'''+mt(stable,[('provider','Modelo'),('prompt','Prompt'),('n_trincas','Cenários'),('decisao_estavel','Decisão igual 3/3'),('padrao_estavel','Padrão igual 3/3'),('media_concordancia_pares_decisao','Concordância pares decisão'),('media_concordancia_pares_padrao','Concordância pares padrão'),('decisao_correta_3_de_3','Decisão correta 3/3'),('padrao_estrito_3_de_3','Padrão estrito correto 3/3')])
    text+='''

Há 96 trincas: 24 cenários × dois modelos × dois prompts. A estabilidade compara os três rótulos e inclui inconclusivo como categoria. A concordância entre pares considera os três pares internos de cada trinca; a tabela mostra sua média, descritivamente. Também são exportadas maiorias com pelo menos dois votos e empate quando os três rótulos diferem. Nenhuma maioria substitui a resposta original ou muda as métricas principais. **Uma resposta pode ser estável e errada**; por isso estabilidade e acerto 3/3 aparecem em colunas diferentes. Não se confunde essa consistência de respostas de modelo com concordância entre avaliadores humanos.

![Consistência](graficos/04_consistencia_repeticoes.png)

![Cenários](graficos/07_padrao_estrito_por_cenario.png)

## Interpretação objetiva e limites

'''
    for p in PROVIDERS:
        a,b=bymodel[p]
        text+=f'- {LABELS[p]}: recall de {a["recall"]:.2%} em P1 para {b["recall"]:.2%} em P2; F1 principal de {a["f1_abstencao_penalizada"]:.2%} para {b["f1_abstencao_penalizada"]:.2%}. O efeito observado refere-se a contexto adicional nestes cenários.\n'
    text+='''- Precisão de 100% nas quatro condições convive com omissões e abstenções; não basta para comparar recuperação de oportunidades.
- Proxy/C16 altera a adequação com alternativas, mas não a matriz de decisão nem a coincidência estrita com Decorator. A adequação de nomes com alternativas não comprova localização/justificativa nas três repetições.
- A amostra é sintética, pequena em cenários e construída pela equipe. Não há generalização demonstrada para repositórios reais nem independência entre as repetições de um mesmo cenário.
- Modelos foram consultados por APIs distintas, com retomadas, horários e projetos Gemini diferentes. Os parâmetros congelados são preservados, mas os controles de raciocínio dos provedores não são equivalentes e não há seed comum de geração.
- As notas qualitativas e suas limitações permanecem restritas à repetição 1. Não houve dupla avaliação independente nem avaliação de especialistas comprovada.

### Ambiguidades que cabem à equipe

Não há rótulo ausente, revisão complementar pendente ou conflito de transcrição detectado nesta análise. Há uma ressalva de infraestrutura: o snapshot do coletor de oito respostas GPT-OSS não foi localizado no histórico local, conforme auditoria acima. Permanecem decisões metodológicas de interpretação, não lacunas a preencher automaticamente:

1. Negativas sob P1, especialmente C12/C14 e outros cenários com escopo fixo, podem ser defensáveis sem os requisitos extras de P2. Mantém-se o gabarito congelado e as notas humanas, sem reclassificação retroativa para aumentar acertos.
2. Strategy em C09/GPT-OSS/P1 é alternativa de refatoração plausível, mas não estava previamente aceita. Conta como divergência do padrão e não é promovida a acerto por esta análise.
3. A interpretação de Proxy é a decisão humana já registrada. Aceitar também os nomes como equivalentes estritos seria mudar a definição da métrica e não foi feito.
4. As métricas principais penalizam abstenções positivas no recall/F1; a versão conclusiva é auxiliar. O artigo deve manter essa escolha explícita para não comparar denominadores incompatíveis.
5. O denominador de localização exclui respostas sem recomendação positiva. Se a equipe desejar outro critério, isso exigiria redefinição e nova avaliação, não alteração automática desta base.

## Arquivos para o artigo e reprodução

- [Auditoria](auditoria_288.json), [manifesto e hashes de saída](manifesto_saida.json), [cobertura por dimensão](cobertura_dimensoes.csv), [288 células](cobertura_288_celulas.csv).
- [Base rastreável](respostas_288_rastreaveis.csv), [matrizes](matrizes_confusao.csv), [métricas por modelo/prompt](metricas_modelo_prompt.csv), [métricas por repetição](metricas_por_repeticao.csv), [total](metricas_total.json).
- [Resultados por padrão](resultados_por_padrao.csv), [96 combinações por cenário](resultados_96_combinacoes.csv), [alternativas aceitas](alternativas_aceitas.csv), [categorias](categorias_resultados.csv), [casos divergentes e abstenções](casos_divergentes_e_abstencoes.csv).
- [96 trincas](consistencia_96_trincas.csv), [resumo de consistência](consistencia_resumo.csv), [144 pares](comparacoes_144_pares.csv), [resumo pareado por família](comparacao_pareada_resumo.csv), [transições](transicoes_P1_P2.csv).
- [Exemplos completos](exemplos_rastreaveis.csv), [qualitativo de 96 respostas](qualitativo_96_resumo.csv).
- Gráficos em [graficos/](graficos/), com [legendas](graficos/LEGENDAS.md), em PDF e SVG vetoriais e PNG 300 dpi. Tabelas para LaTeX em [tabelas_latex/](tabelas_latex/); os fragmentos usam tabular e podem receber caption/label no template do artigo. Taxas são percentuais nas tabelas LaTeX.

A partir da raiz do repositório, em ambiente Python 3.12 com as dependências opcionais (o ambiente e as versões efetivamente usadas constam do manifesto):

```bash
python3 -m pip install -r requirements_analise.txt
python3 analisar_experimento_completo.py --saida analise/nova_analise_288
```

A saída deve ser uma pasta nova/vazia dentro de analise. O script bloqueia chamadas pelo adaptador de API durante a auditoria, não lê credenciais para enviar requisições e não executa coleta. Recusa divergências de fontes, alterações de referências humanas e sobrescrita de resultados existentes. A fonte primária são os registros individuais reais; a saída contém apenas artefatos derivados. Nenhum arquivo do artigo foi alterado.
'''
    (out/'RELATORIO_288_RQs.md').write_text(text)


if __name__=='__main__':
    main()
