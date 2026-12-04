#!/usr/bin/env python3
"""Retoma Groq e Gemini, consolida resultados e registra andamento e término."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import coletar as c


def matrix():
    records={record['id']:record for record in c.read_records(c.ROOT/'respostas/reais')}
    counts={provider:collections.Counter() for provider in c.MODELS}
    for n in range(1,25):
        for provider in c.MODELS:
            for prompt in ['P1','P2']:
                for repetition in [1,2,3]:
                    spec=c.make_spec(f'C{n:02d}',provider,prompt,repetition)
                    record=records.get(spec['id'],{})
                    status=record.get('status','nao_iniciada')
                    if record.get('response_issue'):status+=':'+record['response_issue']
                    counts[provider][status]+=1
    return {key:dict(value) for key,value in counts.items()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lote',required=True)
    parser.add_argument('--modelo', nargs='+', choices=['groq','gemini'], default=['groq','gemini'])
    args=parser.parse_args()
    path=c.ROOT/'analise'/f'RETOMADA_{args.lote}.json'
    if path.exists():
        raise SystemExit('Registro deste lote já existe. Confira o processo antes de iniciar outro.')
    freeze=json.loads((c.ROOT/'analise/CONGELAMENTO_2026-12-04.json').read_text())
    for name,expected in freeze['hashes_sha256'].items():
        if name.startswith(('cenarios/','gabarito/','prompts/')):
            if hashlib.sha256((c.ROOT/name).read_bytes()).hexdigest()!=expected:
                raise SystemExit(f'Artefato científico diverge do congelamento: {name}')
    protected={str(p.relative_to(c.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
               for p in (c.ROOT/'respostas/reais/registros').glob('*.json')
               if json.loads(p.read_text())['status'] in c.TERMINAL}
    record={'lote':args.lote,'inicio_utc':c.now(),'status':'em_execucao','estado_inicial':matrix(),
            'alteracoes_operacionais':'RetryInfo, suspensão por cota diária e intervalo mínimo Gemini de 13s; mensagens, parâmetros de geração e IDs preservados.',
            'credenciais':'Gemini: novo projeto informado pelo usuário; chaves recebidas exclusivamente pelo ambiente.',
            'retry_uncertain':'Autorizado pelo usuário nesta conversa; histórico anterior preservado.',
            'collector_sha256':hashlib.sha256((c.ROOT/'coletar.py').read_bytes()).hexdigest(),
            'etapas':[]}
    c.save_json(path,record)
    try:
        for provider in dict.fromkeys(args.modelo):
            command=[sys.executable,'-u',str(c.ROOT/'coletar.py'),'--modelo',provider,
                     '--repeticoes','3','--retry-uncertain','--lote-coleta',args.lote]
            stage={'modelo':provider,'inicio_utc':c.now(),'comando':command[2:]}
            record['etapas'].append(stage);c.save_json(path,record)
            print(f'INICIANDO {provider}',flush=True)
            stage['exit_code']=subprocess.run(command,cwd=c.ROOT).returncode
            stage['fim_utc']=c.now()
            analysis=c.ROOT/'analise/reais'/provider
            stage['consolidacao_exit_code']=subprocess.run([
                sys.executable,str(c.ROOT/'consolidar.py'),'--modelo',provider,
                '--saida',str(analysis)],cwd=c.ROOT).returncode
            record['estado_atual']=matrix();c.save_json(path,record)
            print(f'ETAPA {provider} ENCERRADA: {record["estado_atual"][provider]}',flush=True)
        subprocess.run([sys.executable,str(c.ROOT/'extrair.py')],cwd=c.ROOT,check=True)
        for name,expected in protected.items():
            if hashlib.sha256((c.ROOT/name).read_bytes()).hexdigest()!=expected:
                raise RuntimeError('Resposta concluída anterior alterada: '+name)
        record['respostas_anteriores_preservadas']=len(protected)
        counts=matrix()
        complete=all(counts[p].get('success',0)==144 for p in c.MODELS)
        record['status']='concluida' if complete else 'encerrada_com_pendencias'
    except BaseException as error:
        record['status']='interrompida'
        record['erro_tipo']=type(error).__name__
        raise
    finally:
        record['fim_utc']=c.now();record['estado_atual']=matrix();c.save_json(path,record)
        print('RETOMADA FINALIZADA: '+record['status'],flush=True)
    return 0 if record['status']=='concluida' else 1


if __name__=='__main__':
    sys.exit(main())
