#!/usr/bin/env python3
"""Executa lotes Gemini identificados por projeto, com credenciais só no ambiente."""
import argparse
import os
import subprocess
import sys

import coletar as c
from retomar_coleta import matrix


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lote', required=True)
    parser.add_argument('--chaves-env', nargs='+', required=True,
                        help='nomes de variáveis de ambiente; nunca valores de chaves')
    args = parser.parse_args()
    names = list(dict.fromkeys(args.chaves_env))
    if any(not os.environ.get(name) for name in names):
        parser.error('Uma das variáveis indicadas está vazia ou ausente.')
    if len({os.environ[name] for name in names}) != len(names):
        parser.error('As variáveis indicadas contêm credenciais repetidas.')
    path = c.ROOT / 'analise' / f'PROJETOS_{args.lote}.json'
    if path.exists():
        parser.error('Identificador já utilizado; confira os processos existentes.')
    report = {'lote': args.lote, 'inicio_utc': c.now(), 'status': 'em_execucao',
              'estado_inicial': matrix(), 'projetos': [],
              'observacao': 'Projetos adicionais fornecidos e autorizados pelo usuário. Nenhum valor de chave é registrado. Cada tentativa identifica seu lote; os parâmetros experimentais permanecem os mesmos.'}
    c.save_json(path, report)
    try:
        for index, name in enumerate(names, 1):
            if matrix()['gemini'].get('success', 0) == 144:
                break
            label = f'{args.lote}_projeto{index}'
            env = os.environ.copy()
            env['GEMINI_API_KEY'] = os.environ[name]
            for other in names:
                if other != 'GEMINI_API_KEY':
                    env.pop(other, None)
            stage = {'projeto': index, 'variavel_ambiente': name, 'lote': label,
                     'inicio_utc': c.now()}
            report['projetos'].append(stage)
            c.save_json(path, report)
            print(f'INICIANDO PROJETO {index}: {label}', flush=True)
            result = subprocess.run([sys.executable, '-u', str(c.ROOT / 'retomar_coleta.py'),
                                     '--lote', label, '--modelo', 'gemini'], cwd=c.ROOT, env=env)
            stage.update(exit_code=result.returncode, fim_utc=c.now(), estado=matrix())
            report['estado_atual'] = matrix()
            c.save_json(path, report)
            print(f'PROJETO {index} ENCERRADO: {report["estado_atual"]["gemini"]}', flush=True)
            if result.returncode not in {0, 1}:
                raise RuntimeError('Erro de execução; conferir o log antes de continuar.')
        report['status'] = ('concluida' if matrix()['gemini'].get('success', 0) == 144
                            else 'encerrada_com_pendencias')
    except BaseException:
        report['status'] = 'interrompida'
        raise
    finally:
        report.update(fim_utc=c.now(), estado_atual=matrix())
        c.save_json(path, report)
        print(f'LOTES DE PROJETOS FINALIZADOS: {report["status"]}', flush=True)
    return 0 if report['status'] == 'concluida' else 1


if __name__ == '__main__':
    sys.exit(main())
