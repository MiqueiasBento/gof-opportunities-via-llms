#!/usr/bin/env python3
"""Auditoria e análise preliminar local: não consulta APIs nem atribui avaliações humanas."""
import argparse
import collections
import csv
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys
import unicodedata

import coletar as c

LABEL = re.compile(r'^\s*(?:[-*]\s+|\d+[.)]\s+)?(oportunidade|padr[aã]o recomendado|local|justificativa)\s*:', re.I)
KEYS = {'oportunidade':'oportunidade','padrao recomendado':'padrao','local':'local','justificativa':'justificativa'}
PATTERNS = ['Abstract Factory','Builder','Factory Method','Prototype','Singleton','Adapter','Bridge',
            'Composite','Decorator','Facade','Flyweight','Proxy','Chain of Responsibility','Command',
            'Interpreter','Iterator','Mediator','Memento','Observer','State','Strategy','Template Method','Visitor']
HUMAN = ['avaliador','oportunidade','padrao','local_correto','justificativa_nota','observacoes']


def norm(text):
    return ' '.join(''.join(ch for ch in unicodedata.normalize('NFKD',text)
                           if not unicodedata.combining(ch)).casefold().split())


def cleaned(text):
    return re.sub(r'[*_`]', '', text).strip().rstrip('.;').strip()


def canonical_pattern(text):
    value = cleaned(text)
    value = re.sub(r'\s*\(GoF\)\s*$', '', value, flags=re.I)
    names = {norm(p):p for p in PATTERNS + ['nenhum','inconclusivo']}
    return names.get(norm(value))


def extract_fields(raw):
    """Os intervalos apontam para substrings exatas da resposta original."""
    markers = []
    cursor = 0
    for line in raw.splitlines(keepends=True):
        match = LABEL.match(re.sub(r'\*\*|__','',line))
        if match:
            key = KEYS[norm(match.group(1))]
            markers.append((key,cursor,cursor+line.index(':')+1))
        cursor += len(line)
    fields, spans, issues = {}, {}, []
    for index,(key,line_start,start) in enumerate(markers):
        end = markers[index+1][1] if index+1<len(markers) else len(raw)
        if key in fields:
            issues.append('rotulo_repetido:'+key)
        else:
            fields[key] = raw[start:end]
            spans[key] = {'inicio':start,'fim':end}
    for key in KEYS.values():
        if not fields.get(key,'').strip(): issues.append('campo_ausente:'+key)
    decision = norm(cleaned(fields.get('oportunidade','')))
    if decision not in {'sim','nao','inconclusivo'}:
        decision = None
        issues.append('decisao_nao_interpretavel')
    pattern = canonical_pattern(fields.get('padrao',''))
    if pattern is None: issues.append('padrao_nao_interpretavel')
    if decision=='sim' and pattern in {'nenhum','inconclusivo'} or decision=='nao' and pattern!='nenhum' or decision=='inconclusivo' and pattern!='inconclusivo':
        issues.append('contradicao_entre_campos')
    if issues:
        # Campos repetidos ou contraditórios não geram uma decisão forçada.
        return fields, spans, decision, pattern, issues
    return fields, spans, decision, pattern, []


def boolean_decision(row):
    if row['problemas_extracao'] or row['problemas_integridade']:return None
    return {'sim':True,'nao':False}.get(row['decisao_auto'])


def pattern_result(row):
    if row['problemas_extracao'] or row['problemas_integridade']:
        return 'nao_interpretavel'
    if row['decisao_auto']=='inconclusivo':return 'inconclusivo'
    if row['padrao_auto']==row['padrao_esperado']:return 'coincide_rotulo'
    if row['padrao_auto'] in row['alternativas_previstas']:
        return 'alternativa_condicional_revisar'
    return 'diverge_rotulo'


def ratio(a,b):
    return a/b if b else None


def metrics(rows):
    result = {'n':len(rows),'positivos':sum(r['oportunidade_esperada'] for r in rows),
              'controles':sum(not r['oportunidade_esperada'] for r in rows)}
    for key in ['TP','FN','FP','TN','U_positivo','U_controle']:result[key]=0
    for row in rows:
        pred = boolean_decision(row)
        expected = row['oportunidade_esperada']
        key = ('U_positivo' if expected else 'U_controle') if pred is None else (
            'TP' if pred and expected else 'FP' if pred else 'FN' if expected else 'TN')
        result[key]+=1
    pos = [r for r in rows if r['oportunidade_esperada']]
    exact = sum(pattern_result(r)=='coincide_rotulo' for r in pos)
    alt = sum(pattern_result(r)=='alternativa_condicional_revisar' for r in pos)
    result.update(decisoes_interpretadas=result['n']-result['U_positivo']-result['U_controle'],
                  recall=ratio(result['TP'],result['positivos']),
                  recall_decisoes_conclusivas=ratio(result['TP'],result['TP']+result['FN']),
                  taxa_falsos_positivos=ratio(result['FP'],result['controles']),
                  cobertura_decisao=ratio(result['n']-result['U_positivo']-result['U_controle'],result['n']),
                  precisao=ratio(result['TP'],result['TP']+result['FP']),
                  padrao_exato_positivos=exact,padrao_denominador_positivos=len(pos),
                  concordancia_padrao_positivos=ratio(exact,len(pos)),
                  alternativas_condicionais=alt,
                  concordancia_rotulo_inclui_nenhum=ratio(sum(pattern_result(r)=='coincide_rotulo' for r in rows),len(rows)))
    return result


def majority(values):
    counts=collections.Counter(values)
    winner,count=counts.most_common(1)[0]
    return winner if count>=2 else None


def save_table(path, rows, fields=None):
    c.write_csv(path,rows,fields or list(rows[0]) if rows else fields or ['id'])


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--saida',type=Path,default=c.ROOT/'analise/avaliacao_final')
    args=parser.parse_args(argv)
    out=args.saida.resolve()
    protected_dirs=[c.ROOT/'respostas',c.ROOT/'cenarios',c.ROOT/'gabarito',c.ROOT/'prompts']
    if any(out==p.resolve() or p.resolve() in out.parents for p in protected_dirs):
        parser.error('A saída deve ficar fora dos artefatos científicos originais.')
    forms=[out/'avaliacao_humana.csv',*(out/f'avaliacao_humana_C{a:02d}_C{b:02d}.csv' for a,b in [(1,8),(9,16),(17,24)])]
    for form in forms:
        if form.exists():
            with form.open(encoding='utf-8',newline='') as f:
                if any(any(row.get(k,'').strip() for k in HUMAN) for row in csv.DictReader(f)):
                    parser.error('Formulário já contém trabalho humano: use outra --saida para preservar '+str(form))
    inputs={}
    paths=sorted((c.ROOT/'respostas/reais/registros').glob('*.json'))
    records=[]
    for path in paths:
        raw=path.read_bytes();inputs[str(path.relative_to(c.ROOT))]=hashlib.sha256(raw).hexdigest()
        records.append((path,json.loads(raw)))
    gold={}
    for name in ['preliminar.json','extensao_preliminar.json']:
        path=c.ROOT/'gabarito'/name
        inputs[str(path.relative_to(c.ROOT))]=hashlib.sha256(path.read_bytes()).hexdigest()
        data=json.loads(path.read_text())
        if set(gold)&set(data['cenarios']):raise ValueError('IDs duplicados no gabarito')
        gold.update(data['cenarios'])
    for path in sorted((c.ROOT/'cenarios').glob('*.java'))+sorted((c.ROOT/'prompts').glob('*'))+[c.ROOT/'analise/acompanhamento.csv',c.ROOT/'analise/CONGELAMENTO_2026-12-04.json']:
        inputs[str(path.relative_to(c.ROOT))]=hashlib.sha256(path.read_bytes()).hexdigest()
    with (c.ROOT/'analise/acompanhamento.csv').open(newline='') as f:
        approvals={r['cenario']:r for r in csv.DictReader(f)}
    if len(approvals)!=24 or any(r['status_validacao']!='APROVADO_VALIDACAO_HUMANA' for r in approvals.values()):
        raise ValueError('Aprovação humana dos cenários não confirmada no acompanhamento.')
    freeze=json.loads((c.ROOT/'analise/CONGELAMENTO_2026-12-04.json').read_text())
    for name,sha in freeze['hashes_sha256'].items():
        if name.startswith(('cenarios/','gabarito/','prompts/')) and hashlib.sha256((c.ROOT/name).read_bytes()).hexdigest()!=sha:
            raise ValueError('Artefato diverge do congelamento: '+name)
    by_id=collections.defaultdict(list)
    for path,r in records:by_id[r['id']].append((path,r))
    selected=[];used=set();fatal=[]
    expected_specs=[c.make_spec(f'C{n:02d}',p,q,k) for n in range(1,25)
                    for p in c.MODELS for q in ['P1','P2'] for k in [1,2,3]]
    for spec in expected_specs:
        candidates=by_id[spec['id']]
        if len(candidates)!=1:
            fatal.append({'id':spec['id'],'problema':'ausente_ou_id_duplicado','quantidade':len(candidates)})
            continue
        path,r=candidates[0];used.add(r['id']);issues=[]
        for key in ['scenario','provider','model','prompt','repetition','mode','code_sha256','prompt_sha256','parameters','request_body','prompt_text']:
            if r.get(key)!=spec[key]:issues.append('metadado_divergente:'+key)
        if path.stem!=r['id']:issues.append('nome_arquivo_divergente')
        if r['status']!='success':issues.append('status:'+r['status'])
        text=r.get('raw_response','')
        if not text.strip():issues.append('resposta_vazia')
        if r.get('response_issue'):issues.append('resposta:'+r['response_issue'])
        if r.get('finish_reason') not in {'STOP','stop'}:issues.append('termino_incompleto')
        if r.get('returned_model')!=spec['model']:issues.append('modelo_retornado_divergente')
        if not r.get('updated_at') or not r.get('created_at'):issues.append('data_ausente')
        if not r.get('attempts'):issues.append('tentativas_ausentes')
        else:
            a=r['attempts'][-1]
            if not 200<=a.get('http_status',0)<300:issues.append('ultima_tentativa_sem_sucesso')
            try:
                response,version,reason=c.parse_response(r['provider'],a.get('raw_http_body',''))
                if response!=text:issues.append('texto_diverge_envelope')
                if version!=r.get('returned_model') or reason!=r.get('finish_reason'):issues.append('envelope_metadados_divergentes')
            except (ValueError,TypeError,AttributeError,KeyError):issues.append('envelope_invalido')
        fields,spans,decision,pattern,parse_issues=extract_fields(text)
        e=gold[r['scenario']]
        if e['code_sha256']!=spec['code_sha256']:issues.append('hash_gabarito_divergente')
        alternatives=e.get('alternativas_aceitaveis',[])
        # Only literal names already listed before the analysis; conditions are not adjudicated.
        alt_names=[canonical_pattern(alt.split(':',1)[0]) for alt in alternatives]
        alt_names=[name for name in alt_names if name]
        row={'id':r['id'],'cenario':r['scenario'],'provider':r['provider'],'modelo':r['model'],
             'modelo_retornado':r.get('returned_model'),'prompt':r['prompt'],'repeticao':r['repetition'],
             'arquivo_origem':str(path.relative_to(c.ROOT)),'sha256_arquivo':inputs[str(path.relative_to(c.ROOT))],
             'sha256_resposta':c.digest(text),'data_resposta':r.get('updated_at'),
             'resposta_original':text,'campos_originais':fields,'intervalos_campos':spans,
             'decisao_auto':decision,'padrao_auto':pattern,'local_extraido':fields.get('local',''),
             'justificativa_extraida':fields.get('justificativa',''),
             'problemas_extracao':parse_issues,'problemas_integridade':issues,
             'oportunidade_esperada':e['oportunidade'],'padrao_esperado':e['padrao_esperado'],
             'local_esperado':e['local'],'justificativa_gabarito':e['justificativa_gof'],
             'alternativas_previstas':alt_names,'condicoes_alternativas':alternatives,
             'ressalva_gabarito':e['ressalva'],'aprovacao_cenario':approvals[r['scenario']]['status_validacao']}
        row['comparacao_padrao']=pattern_result(row)
        pred=boolean_decision(row)
        row['decisao_coincide']=None if pred is None else pred==e['oportunidade']
        flags=list(issues)+list(parse_issues)
        if decision=='inconclusivo':flags.append('decisao_inconclusiva')
        if row['decisao_coincide'] is False:flags.append('divergencia_decisao')
        if row['comparacao_padrao']=='alternativa_condicional_revisar':flags.append('alternativa_exige_julgamento')
        if row['comparacao_padrao']=='diverge_rotulo':flags.append('divergencia_padrao')
        row['motivos_revisao']=flags
        selected.append(row)
    if fatal:
        raise ValueError('Matriz incompleta ou duplicada: '+json.dumps(fatal))
    tuples=[(r['cenario'],r['modelo'],r['prompt'],r['repeticao']) for r in selected]
    if len(tuples)!=288 or len(set(tuples))!=288:raise ValueError('A matriz não tem 288 combinações únicas.')
    excluded=[{'id':r['id'],'arquivo':str(p.relative_to(c.ROOT)),'modelo':r['model'],'status':r['status'],
               'motivo':'historico_gemini_2.5' if r['model']=='gemini-2.5-flash' else 'fora_da_matriz_atual'}
              for p,r in records if r['id'] not in used]
    derived=[]
    selected_map={r['id']:r for r in selected}
    for provider in c.MODELS:
        path=c.ROOT/f'analise/reais/{provider}/consolidado.json'
        data=json.loads(path.read_text())
        found=set();mismatches=[]
        for row in data['registros']:
            if row['id'] in selected_map:
                found.add(row['id'])
                if row['raw_response']!=selected_map[row['id']]['resposta_original']:mismatches.append(row['id'])
        derived.append({'provider':provider,'arquivo':str(path.relative_to(c.ROOT)),
                        'linhas':len(data['registros']),'ids_atuais':len(found),'textos_divergentes':mismatches})
    identical=collections.defaultdict(list)
    for row in selected:identical[row['sha256_resposta']].append(row['id'])
    identical={sha:ids for sha,ids in identical.items() if len(ids)>1}
    audit={'natureza':'AUDITORIA_LOCAL_SEM_API','data_geracao_utc':c.now(),'n_atual':len(selected),
           'combinacoes_unicas':len(set(tuples)), 'problemas_integridade':sum(bool(r['problemas_integridade']) for r in selected),
           'vazias':sum(not r['resposta_original'].strip() for r in selected),
           'campos_nao_interpretaveis':sum(bool(r['problemas_extracao']) for r in selected),
           'decisoes_inconclusivas':sum(r['decisao_auto']=='inconclusivo' for r in selected),
           'respostas_textualmente_identicas':identical,'excluidos':excluded,'verificacao_consolidados':derived,
           'hashes_entrada_sha256':inputs,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    out.mkdir(parents=True,exist_ok=True)
    c.save_json(out/'auditoria.json',audit)
    c.save_json(out/'classificacoes_288.json',selected)
    save_table(out/'classificacoes_288.csv',selected)
    human=[]
    for row in selected:
        if row['repeticao']!=1:continue
        form={k:row[k] for k in ['id','cenario','provider','modelo','modelo_retornado','prompt','repeticao','arquivo_origem',
              'resposta_original','campos_originais','decisao_auto','padrao_auto','local_extraido','justificativa_extraida',
              'oportunidade_esperada','padrao_esperado','local_esperado','justificativa_gabarito','condicoes_alternativas',
              'ressalva_gabarito','motivos_revisao']}
        form.update({key:'' for key in HUMAN})
        human.append(form)
    if len(human)!=96:raise ValueError('Formulário deve conter 96 respostas.')
    save_table(forms[0],human)
    for form,(a,b) in zip(forms[1:],[(1,8),(9,16),(17,24)]):
        group=[r for r in human if a<=int(r['cenario'][1:])<=b]
        if len(group)!=32:raise ValueError('Bloco humano deve ter 32 respostas.')
        save_table(form,group)
    metric_rows=[]
    for provider,prompt in itertools.product(c.MODELS,['P1','P2']):
        subset=[r for r in selected if r['provider']==provider and r['prompt']==prompt]
        metric_rows.append({'provider':provider,'prompt':prompt,**metrics(subset)})
    save_table(out/'metricas_modelo_prompt.csv',metric_rows)
    overall=metrics(selected)
    c.save_json(out/'metricas_preliminares.json',{'natureza':'COMPARACAO_AUTOMATICA_PRELIMINAR_SEM_AVALIACAO_HUMANA',
                                                'total':overall,'modelo_prompt':metric_rows})
    paired=[]
    grouped=collections.defaultdict(dict)
    for row in selected:grouped[(row['cenario'],row['provider'],row['repeticao'])][row['prompt']]=row
    for (scenario,provider,rep),prompts in sorted(grouped.items()):
        a,b=prompts['P1'],prompts['P2']
        paired.append({'cenario':scenario,'provider':provider,'repeticao':rep,'id_P1':a['id'],'id_P2':b['id'],
                       'decisao_P1':a['decisao_auto'],'decisao_P2':b['decisao_auto'],
                       'padrao_P1':a['padrao_auto'],'padrao_P2':b['padrao_auto'],
                       'decisoes_iguais':a['decisao_auto']==b['decisao_auto'],
                       'padroes_iguais':a['padrao_auto']==b['padrao_auto'],
                       'decisao_coincide_P1':a['decisao_coincide'],'decisao_coincide_P2':b['decisao_coincide'],
                       'padrao_comparacao_P1':a['comparacao_padrao'],'padrao_comparacao_P2':b['comparacao_padrao'],
                       'transicao_decisao':str(a['decisao_auto'])+' → '+str(b['decisao_auto'])})
    save_table(out/'comparacao_pareada_P1_P2.csv',paired)
    stability=[]
    grouped=collections.defaultdict(list)
    for row in selected:grouped[(row['cenario'],row['provider'],row['prompt'])].append(row)
    for (scenario,provider,prompt),rows in sorted(grouped.items()):
        rows.sort(key=lambda r:r['repeticao'])
        decisions=[r['decisao_auto'] for r in rows];patterns=[r['padrao_auto'] for r in rows]
        valid=not any(r['problemas_integridade'] or r['problemas_extracao'] for r in rows)
        stability.append({'cenario':scenario,'provider':provider,'prompt':prompt,'ids':[r['id'] for r in rows],
                          'decisoes':decisions,'padroes':patterns,
                          'decisao_estavel':len(set(decisions))==1 if valid else None,
                          'padrao_estavel':len(set(patterns))==1 if valid else None,
                          'concordancia_pares_decisao':sum(a==b for a,b in itertools.combinations(decisions,2))/3 if valid else None,
                          'concordancia_pares_padrao':sum(a==b for a,b in itertools.combinations(patterns,2))/3 if valid else None,
                          'decisao_majoritaria':majority(decisions) if valid else None,
                          'padrao_majoritario':majority(patterns) if valid else None,
                          'n_decisoes_distintas':len(set(decisions)),'n_padroes_distintos':len(set(patterns))})
    save_table(out/'estabilidade_repeticoes.csv',stability)
    flags=[r for r in selected if r['motivos_revisao']]
    save_table(out/'casos_revisao.csv',flags, list(selected[0]))
    report=['# Análise automática preliminar — 04/12/2026','',
            '**Não contém avaliações humanas de localização ou justificativa.** A rubrica humana é 0: incorreta, contraditória ou sem relação com o código; 1: parcialmente adequada, genérica ou incompleta; 2: tecnicamente adequada, vinculando evidências do código à recomendação ou à decisão de não aplicar padrão.', '',
            f'Auditoria: {len(selected)} respostas atuais, {len(set(tuples))} combinações únicas; {audit["vazias"]} vazias, {audit["problemas_integridade"]} problemas de integridade, {audit["campos_nao_interpretaveis"]} formatos não interpretáveis e {audit["decisoes_inconclusivas"]} decisões explicitamente inconclusivas. {len(excluded)} registros históricos excluídos. {len(identical)} grupos têm texto integral idêntico; são sinalizados, mas não excluídos automaticamente.', '',
            '## Matriz de confusão e métricas por modelo/prompt','',
            '| Modelo | Prompt | TP | FN | U+ | FP | TN | U− | Recall (n=48) | FPR (n=24) | Padrão exato positivos (n=48) | Alternativa condicional |',
            '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for row in metric_rows:
        report.append('| '+' | '.join(str(row[k]) for k in ['provider','prompt','TP','FN','U_positivo','FP','TN','U_controle'])+f' | {row["recall"]:.2%} | {row["taxa_falsos_positivos"]:.2%} | {row["padrao_exato_positivos"]}/48 ({row["concordancia_padrao_positivos"]:.2%}) | {row["alternativas_condicionais"]} |')
    report+=['',f'Total: TP={overall["TP"]}, FN={overall["FN"]}, U+={overall["U_positivo"]}, FP={overall["FP"]}, TN={overall["TN"]}, U−={overall["U_controle"]}. Recall={overall["TP"]}/{overall["positivos"]} ({overall["recall"]:.2%}); FPR={overall["FP"]}/{overall["controles"]} ({overall["taxa_falsos_positivos"]:.2%}).', '',
             '## Comparação pareada e estabilidade','',
             f'Comparação pareada: {len(paired)} pares (24 cenários × 2 modelos × 3 repetições), com {sum(not r["decisoes_iguais"] for r in paired)} mudanças de decisão e {sum(not r["padroes_iguais"] for r in paired)} mudanças de padrão.', '',
             '| Modelo | Prompt | Decisão idêntica nas 3 repetições | Padrão idêntico nas 3 repetições |','| --- | --- | ---: | ---: |']
    for provider,prompt in itertools.product(c.MODELS,['P1','P2']):
        subset=[r for r in stability if r['provider']==provider and r['prompt']==prompt]
        report.append(f'| {provider} | {prompt} | {sum(r["decisao_estavel"] is True for r in subset)}/24 | {sum(r["padrao_estavel"] is True for r in subset)}/24 |')
    report+=['','## Casos para revisão','',f'{len(flags)} respostas sinalizadas em `casos_revisao.csv`. O arquivo mantém o texto original integral.']
    for row in flags:
        report.append(f'- {row["cenario"]}, {row["provider"]}, {row["prompt"]}, repetição {row["repeticao"]}: {", ".join(row["motivos_revisao"])}; decisão `{row["decisao_auto"]}`, padrão `{row["padrao_auto"]}`; ID `{row["id"]}`.')
    report+=['','## Critérios e denominadores','',
        '- Unidade: uma combinação de cenário/modelo/prompt/repetição. Não são 288 cenários independentes: há 24 casos sintéticos com medidas repetidas. Resultados são exploratórios; não se calculam testes inferenciais aqui.',
        '- Fonte primária: JSON individuais em `respostas/reais/registros/`; as cópias consolidadas indicadas pela equipe são verificadas por ID e texto. A seleção exige o ID obtido de código, prompt, parâmetros, modelo e repetição congelados. Erros do Gemini 2.5 e simulações não entram nos denominadores.',
        '- Extração: somente rótulos Oportunidade, Padrão recomendado, Local e Justificativa; intervalos em `classificacoes_288.json` preservam substrings exatas. O texto integral também é mantido, sem resumo. A normalização remove apenas formatação Markdown, caixa, espaços, acentos e pontuação terminal; permite o sufixo `(GoF)`. Não procura nomes na justificativa para decidir o padrão principal.',
        '- Decisão sim/não explícita e consistente é comparada ao gabarito como rótulo. Inconclusivos, contradições ou formatos não interpretáveis ficam U, sem acerto presumido. TP/FN são positivos com sim/não; FP/TN são controles com sim/não. U+ e U− são categorias separadas, não são convertidas silenciosamente em negativas.',
        '- Recall principal = TP / todos os positivos, incluindo U+ no denominador (48 por grupo). Recall entre decisões conclusivas = TP/(TP+FN) é exportado separadamente. FPR = FP / todos os controles (24 por grupo), com U− reportado separadamente. Precisão = TP/(TP+FP), cobertura = decisões binárias/N; denominador zero produz nulo.',
        '- Concordância estrita de padrão = nome canônico esperado nos positivos / todos os positivos (48 por grupo). Exporta-se também a concordância de rótulo em todos os casos (72 por grupo), incluindo `nenhum` nos controles. Coincidência de nome não comprova aplicabilidade, localização nem qualidade da justificativa.',
        '- Alternativas: apenas nomes previamente listados em `alternativas_aceitaveis` são reconhecidos. Proxy em C16 é uma alternativa condicional: requer revisão da interface e das responsabilidades descritas. Não entra automaticamente como acerto estrito nem recebe nota. Ressalvas como Template Method em C08 exigem adjudicação se ocorrerem; o gabarito não foi ampliado nesta análise.',
        '- Comparação P1/P2 preserva cada repetição e informa transições de rótulos; inconclusivo continua uma categoria. Não se força delta numérico quando um lado é U. Estabilidade usa 3 respostas por cenário/modelo/prompt (96 trincas); registra igualdade 3/3, concordância nos 3 pares e maioria de pelo menos 2 votos; empate fica nulo. Estabilidade não é sinônimo de correção.',
        '- Os formulários contêm somente repetição 1 (96 linhas); cada bloco de oito cenários tem 32 linhas. Avaliador, oportunidade, padrão, localização correta, nota e observações começam vazios. `decisao_auto` e `padrao_auto` são sugestões distintas dos campos humanos. Preencher `oportunidade` como sim/nao/inconclusivo, `padrao` como nome canônico/nenhum/inconclusivo, `local_correto` como sim/nao/nao_se_aplica e `justificativa_nota` como 0/1/2. Não atribuir zeros a avaliações pendentes.',
        '- Localização e justificativa são extraídas, mas não julgadas automaticamente. A presença do gabarito e das sugestões pode induzir o avaliador; este formulário facilita revisão assistida e não constitui avaliação cega. Para julgamentos independentes, cada integrante deve preencher uma cópia e as divergências devem ser adjudicadas.',
        '- A aprovação humana dos cenários em 04/12/2026 está no acompanhamento e no congelamento. O gabarito piloto permanece com rótulo histórico preliminar; esta análise usa a aprovação registrada, sem modificar o arquivo original.',
        '- Houve múltiplos projetos Gemini, retomadas e erros de conexão. As tentativas e os lotes foram preservados; modelo solicitado/retornado e parâmetros de geração coincidem. A troca de projetos e os horários diferentes devem ser descritos na coleta e nas limitações do artigo.',
        '- Integridade de arquivos é verificável pelos hashes registrados em `auditoria.json`; a auditoria de conteúdo não prova ausência de erros conceituais na resposta. Saídas deste script não devem ser apresentadas como avaliação humana concluída.', '',
        '## Arquivos e reprodução','',
        '`auditoria.json`: hashes e verificações. `classificacoes_288.json/csv`: textos, extração e comparação preliminar. `avaliacao_humana.csv`: formulário completo; `avaliacao_humana_C01_C08.csv`, `avaliacao_humana_C09_C16.csv`, `avaliacao_humana_C17_C24.csv`: divisão por equipe. `metricas_preliminares.json` e `metricas_modelo_prompt.csv`: matriz e métricas. `comparacao_pareada_P1_P2.csv`: 144 pares. `estabilidade_repeticoes.csv`: 96 trincas. `casos_revisao.csv`: divergências/ambiguidades. `historicos_excluidos.csv`: registros fora da matriz.', '',
        'A partir da raiz do repositório:', '', '```bash','python3 preparar_avaliacao.py','python3 -m unittest discover -s tests -v','```', '',
        'O script usa apenas a biblioteca padrão e não lê chaves nem acessa a rede. Ele recusa sobrescrever formulários que contenham avaliações humanas; nesse caso use `--saida analise/avaliacao_nova_rodada`. Os nomes e metadados das respostas originais não são alterados.']
    c.atomic_text(out/'RELATORIO_PRELIMINAR.md','\n'.join(report)+'\n')
    save_table(out/'historicos_excluidos.csv',excluded)
    # Assert read-only behavior for every audited input.
    for name,sha in inputs.items():
        if hashlib.sha256((c.ROOT/name).read_bytes()).hexdigest()!=sha:raise RuntimeError('Entrada alterada durante análise: '+name)
    print(json.dumps({'saida':str(out),'auditoria':{k:audit[k] for k in ['n_atual','combinacoes_unicas','problemas_integridade','vazias','campos_nao_interpretaveis','decisoes_inconclusivas']},'metricas':metric_rows,'revisar':len(flags),'formularios':len(human)},ensure_ascii=False,indent=2))
    return 0


if __name__=='__main__':
    sys.exit(main())
