#!/usr/bin/env python3
"""Extrai campos declarados pelo modelo; não julga correção científica."""
import argparse
import csv
import json
import re
import unicodedata
from pathlib import Path
from coletar import ROOT, read_records, write_csv

LABELS = {
    'oportunidade': r'oportunidade',
    'padrao': r'padr[aã]o recomendado',
    'local': r'local',
    'justificativa': r'justificativa',
}
RX = re.compile(r'^\s*(?:[-*]\s*)?(?:\*\*|__)?\s*('+'|'.join(LABELS.values())+r')\s*(?:\*\*|__)?\s*:\s*(.*)$', re.I)
FIELDS = ['id','scenario','model','prompt','repetition','status','oportunidade_extraida','padrao_extraido','local_extraido','justificativa_extraida','status_extracao']

def norm(value):
    return ''.join(c for c in unicodedata.normalize('NFKD',value).lower() if not unicodedata.combining(c))

def extract(record):
    result={k:'' for k in FIELDS}
    result.update({k:record.get(k,'') for k in ['id','scenario','model','prompt','repetition','status']})
    if record.get('status')!='success' or record.get('response_issue'):
        result['status_extracao']='revisar_falha_de_coleta';return result
    chunks={}; current=None
    for line in record.get('raw_response','').splitlines():
        normalized_line=re.sub(r'\*\*|__', '', line)
        match=RX.match(normalized_line)
        if match:
            label=norm(match.group(1))
            current=next((key for key in LABELS if key=='padrao' and label.startswith('padrao') or key==label),None)
            if current and current not in chunks:chunks[current]=[match.group(2)]
            else:current=None
        elif current:chunks[current].append(line)
    for key in LABELS:
        if key in chunks:result[key+('_extraida' if key in {'oportunidade','justificativa'} else '_extraido')]='\n'.join(chunks[key]).strip()
    decision=norm(re.sub(r'[*_`]', '', result['oportunidade_extraida'])).strip().rstrip('.')
    if decision in {'sim','nao','inconclusivo'} and result['padrao_extraido'] and result['local_extraido']:
        result['status_extracao']='campos_extraidos_revisar_humano'
    else:result['status_extracao']='revisar_formato_ou_ambiguidade'
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--entrada',type=Path,default=ROOT/'respostas/reais')
    parser.add_argument('--saida',type=Path,default=ROOT/'analise/reais/extracao.csv')
    args=parser.parse_args()
    rows=[extract(record) for record in read_records(args.entrada)]
    write_csv(args.saida,rows,FIELDS)
    print(f'{len(rows)} registros examinados; conferir manualmente {args.saida}')
if __name__=='__main__':main()
