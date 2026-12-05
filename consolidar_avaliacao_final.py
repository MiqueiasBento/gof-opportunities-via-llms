#!/usr/bin/env python3
"""Reúne os três blocos humanos e exporta contagens, sem adjudicar respostas."""
import argparse
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'analise/avaliacao_final'
HUMAN = ['avaliador', 'oportunidade', 'padrao', 'local_correto',
         'justificativa_nota', 'observacoes']
BLOCKS = [(1, 8), (9, 16), (17, 24)]


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames
        rows = list(reader)
    if not fields or len(fields) != len(set(fields)):
        raise ValueError(f'Cabeçalho ausente ou duplicado: {path}')
    if any(None in r or any(v is None for v in r.values()) for r in rows):
        raise ValueError(f'Quantidade inconsistente de colunas: {path}')
    return fields, rows


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def csv_text(fields, rows):
    handle = io.StringIO(newline='')
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    return handle.getvalue()


def atomic_write(path, text):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(text, encoding='utf-8', newline='')
    temporary.replace(path)


def prepare():
    fields, central = read(OUT / 'avaliacao_humana.csv')
    _, classified = read(OUT / 'classificacoes_288.csv')
    reference = {r['id']: r for r in classified if r['repeticao'] == '1'}
    central_by_id = {r['id']: r for r in central}
    if len(central) != 96 or len(central_by_id) != 96 or set(central_by_id) != set(reference):
        raise ValueError('Arquivo central não corresponde aos 96 IDs esperados.')
    inputs = [OUT / 'classificacoes_288.csv', OUT / 'casos_revisao.csv', OUT / 'auditoria.json']
    rows = []
    for start, end in BLOCKS:
        path = OUT / f'avaliacao_humana_C{start:02d}_C{end:02d}.csv'
        inputs.append(path)
        header, block = read(path)
        if header != fields or len(block) != 32:
            raise ValueError(f'Bloco com cabeçalho ou tamanho incorreto: {path}')
        for row in block:
            identity = row['id']
            if identity not in reference or not start <= int(row['cenario'][1:]) <= end:
                raise ValueError(f'ID ou cenário fora do bloco: {identity}')
            if row['repeticao'] != '1':
                raise ValueError(f'Repetição indevida: {identity}')
            for key in fields:
                if key not in HUMAN:
                    if row[key] != central_by_id[identity][key] or row[key] != reference[identity][key]:
                        raise ValueError(f'Campo de referência alterado: {identity}/{key}')
            if any(not row[k].strip() for k in HUMAN):
                raise ValueError(f'Avaliação incompleta: {identity}')
            if row['avaliador'].strip().casefold() in {'pre-anotacao', 'ia', 'codex'}:
                raise ValueError(f'Proposta usada como avaliação humana: {identity}')
            if row['oportunidade'] not in {'sim', 'nao', 'inconclusivo'}:
                raise ValueError(f'Decisão inválida: {identity}')
            if row['local_correto'] not in {'sim', 'nao', 'nao_se_aplica'}:
                raise ValueError(f'Local inválido: {identity}')
            if row['justificativa_nota'] not in {'0', '1', '2'}:
                raise ValueError(f'Nota inválida: {identity}')
            if (row['oportunidade'] == 'nao' and row['padrao'] != 'nenhum'
                    or row['oportunidade'] == 'inconclusivo' and row['padrao'] != 'inconclusivo'
                    or row['oportunidade'] == 'sim' and row['padrao'] in {'nenhum', 'inconclusivo', ''}):
                raise ValueError(f'Decisão/padrão inconsistentes: {identity}')
            # Preservar trabalho central prévio: diferenças humanas requerem decisão explícita.
            for key in HUMAN:
                old = central_by_id[identity][key]
                if old.strip() and old != row[key]:
                    raise ValueError(f'Conflito com avaliação central existente: {identity}/{key}')
            rows.append(row)
    if len({r['id'] for r in rows}) != 96 or {r['id'] for r in rows} != set(reference):
        raise ValueError('IDs duplicados ou faltantes nos blocos.')
    order = {r['id']: i for i, r in enumerate(central)}
    rows.sort(key=lambda r: order[r['id']])
    audit = json.loads((OUT / 'auditoria.json').read_text())
    for name, expected in audit['hashes_entrada_sha256'].items():
        if sha(ROOT / name) != expected:
            raise ValueError(f'Arquivo diverge da auditoria: {name}')
    _, cases = read(OUT / 'casos_revisao.csv')
    pending = []
    for row in cases:
        if row['repeticao'] == '1':
            continue
        pending.append({k: row[k] for k in ['id', 'cenario', 'modelo', 'prompt', 'repeticao',
                       'arquivo_origem', 'resposta_original', 'decisao_auto', 'padrao_auto',
                       'padrao_esperado', 'condicoes_alternativas', 'motivos_revisao']})
        pending[-1].update(avaliador='', oportunidade='', padrao='',
                           alternativa_aceita='', observacoes='', status='pendente')
    return fields, rows, pending, inputs, len(audit['hashes_entrada_sha256'])


def summarize(rows):
    groups = [('total', rows)]
    for evaluator in sorted({r['avaliador'] for r in rows}):
        groups.append(('avaliador:' + evaluator, [r for r in rows if r['avaliador'] == evaluator]))
    for model, prompt in sorted({(r['modelo'], r['prompt']) for r in rows}):
        groups.append((model + '/' + prompt, [r for r in rows if (r['modelo'], r['prompt']) == (model, prompt)]))
    summary = []
    for name, group in groups:
        notes = collections.Counter(r['justificativa_nota'] for r in group)
        loc = collections.Counter(r['local_correto'] for r in group)
        denom = loc['sim'] + loc['nao']
        summary.append(dict(grupo=name, n=len(group), nota_0=notes['0'], nota_1=notes['1'],
                            nota_2=notes['2'], local_sim=loc['sim'], local_nao=loc['nao'],
                            local_nao_se_aplica=loc['nao_se_aplica'], local_denominador_aplicavel=denom,
                            local_proporcao_correta_aplicavel=loc['sim'] / denom if denom else '',
                            decisoes_inconclusivas=sum(r['oportunidade'] == 'inconclusivo' for r in group)))
    return summary


def review_status(expected):
    path = OUT / 'revisao_repeticoes_2_3.csv'
    if not path.exists():
        return dict(total=len(expected), revisados=0, pendentes=len(expected), alternativas_aceitas=0)
    _, actual = read(path)
    by_id = {r['id']: r for r in actual}
    if len(actual) != len(expected) or len(by_id) != len(expected) or set(by_id) != {r['id'] for r in expected}:
        raise ValueError('IDs inconsistentes na revisão das repetições 2/3.')
    reviewed = accepted = 0
    human = {'avaliador', 'oportunidade', 'padrao', 'alternativa_aceita', 'observacoes', 'status'}
    for reference in expected:
        row = by_id[reference['id']]
        for key in reference:
            if key not in human and row[key] != reference[key]:
                raise ValueError(f'Referência alterada na revisão: {row["id"]}/{key}')
        if row['status'] not in {'pendente', 'revisado'}:
            raise ValueError(f'Status de revisão inválido: {row["id"]}')
        if row['status'] == 'pendente':
            continue
        if any(not row[k].strip() for k in human):
            raise ValueError(f'Revisão incompleta: {row["id"]}')
        if row['oportunidade'] not in {'sim', 'nao', 'inconclusivo'} or row['alternativa_aceita'] not in {'sim', 'nao', 'nao_se_aplica'}:
            raise ValueError(f'Valor inválido na revisão: {row["id"]}')
        if (row['oportunidade'] == 'nao' and row['padrao'] != 'nenhum'
                or row['oportunidade'] == 'inconclusivo' and row['padrao'] != 'inconclusivo'
                or row['oportunidade'] == 'sim' and row['padrao'] in {'nenhum', 'inconclusivo'}):
            raise ValueError(f'Decisão/padrão inconsistentes na revisão: {row["id"]}')
        reviewed += 1
        accepted += row['alternativa_aceita'] == 'sim'
    return dict(total=len(expected), revisados=reviewed, pendentes=len(expected)-reviewed,
                alternativas_aceitas=accepted, sha256=sha(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verificar', action='store_true', help='Valida sem gravar arquivos.')
    args = parser.parse_args()
    fields, rows, pending, inputs, verified = prepare()
    revision = review_status(pending)
    if (OUT / 'revisao_repeticoes_2_3.csv').exists():
        inputs.append(OUT / 'revisao_repeticoes_2_3.csv')
    summary = summarize(rows)
    manifest = dict(natureza='CONSOLIDACAO_DE_REGISTROS_HUMANOS_SEM_NOVA_ADJUDICACAO',
                    data_utc=datetime.now(timezone.utc).isoformat(),
                    respostas_repeticao_1=96, cenarios_distintos=24,
                    avaliadores=dict(collections.Counter(r['avaliador'] for r in rows)),
                    arquivos_da_auditoria_com_hash_conferido=verified,
                    casos_repeticoes_2_3_sem_registro_humano_no_formulario_gerado=revision['pendentes'],
                    revisao_repeticoes_2_3=revision,
                    divergencias_transcricao_auto=[dict(id=r['id'], campo=k, humano=r[k], automatico=r[a])
                        for r in rows for k, a in [('oportunidade','decisao_auto'), ('padrao','padrao_auto')]
                        if r[k] != r[a]],
                    hashes_blocos_e_referencias={str(f.relative_to(ROOT)):sha(f) for f in inputs},
                    resumo=summary,
                    limites=['Contagens descritivas da repetição 1; não são análise final do artigo.',
                             'Local correto usa denominador sim+nao; nao_se_aplica é separado.',
                             'Não comprova independência ou correção técnica dos julgamentos.',
                             'Aceitação de Proxy é decisão registrada em observações, sem renomear o padrão.',
                             '288 respostas representam 24 cenários, não 288 cenários independentes.'])
    if not args.verificar:
        atomic_write(OUT / 'avaliacao_humana.csv', csv_text(fields, rows))
        atomic_write(OUT / 'resumo_avaliacao_humana.csv', csv_text(list(summary[0]), summary))
        # Não sobrescrever eventual revisão humana das outras repetições.
        pending_path = OUT / 'revisao_repeticoes_2_3.csv'
        if not pending_path.exists():
            atomic_write(pending_path, csv_text(list(pending[0]), pending))
        manifest['hash_central_sha256'] = sha(OUT / 'avaliacao_humana.csv')
        atomic_write(OUT / 'consolidacao_humana.json', json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(dict(validacao='OK', gravado=not args.verificar, n=96,
                          hashes_conferidos=verified, resumo_total=summary[0],
                          divergencias_transcricao_auto=len(manifest['divergencias_transcricao_auto']),
                          casos_repeticoes_2_3=revision), ensure_ascii=False))


if __name__ == '__main__':
    main()
