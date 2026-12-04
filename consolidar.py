#!/usr/bin/env python3
"""Consolida registros e compara somente classificações humanas explícitas."""

import argparse
import csv
import json
from pathlib import Path
import sys
import unicodedata

from coletar import ROOT, digest, now, read_records, save_json, write_csv

HUMAN_FIELDS = ["id", "avaliador", "oportunidade", "padrao", "local_correto",
                "justificativa_nota", "observacoes"]
FIELDS = ["id", "mode", "scenario", "provider", "model", "returned_model", "prompt",
          "repetition", "status", "parameters", "response_issue", "raw_response",
          "gabarito_status", "gabarito_sha256", "codigo_compativel", "oportunidade_esperada",
          "padrao_esperado", "local_esperado", "justificativa_gabarito", "avaliacao_status",
          "avaliador", "oportunidade", "padrao", "local_correto", "justificativa_nota",
          "observacoes", "decisao_correta", "padrao_coincide"]


def normalize(text):
    text = unicodedata.normalize("NFKD", text)
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).lower().split())


def read_evaluations(path):
    if path is None:
        return {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not set(HUMAN_FIELDS).issubset(reader.fieldnames or []):
            raise ValueError("CSV humano não contém todas as colunas do formulário.")
        evaluations = {}
        for row in reader:
            row = {key: (row.get(key) or "").strip() for key in HUMAN_FIELDS}
            identity = row["id"]
            if not identity or identity in evaluations:
                raise ValueError("ID humano vazio ou duplicado.")
            evaluations[identity] = row
        return evaluations


def validate_evaluation(row):
    if not all(row[key] for key in HUMAN_FIELDS if key not in {"observacoes"}):
        return "pendente"
    decision = normalize(row["oportunidade"])
    if decision not in {"sim", "nao", "inconclusivo"}:
        raise ValueError(f"Oportunidade inválida: {row['id']}")
    if normalize(row["local_correto"]) not in {"sim", "nao", "nao_se_aplica"}:
        raise ValueError(f"Local inválido: {row['id']}")
    if row["justificativa_nota"] not in {"0", "1", "2"}:
        raise ValueError(f"Nota inválida: {row['id']}")
    pattern = normalize(row["padrao"])
    if ((decision == "nao" and pattern != "nenhum")
            or (decision == "sim" and pattern in {"nenhum", "inconclusivo"})
            or (decision == "inconclusivo" and pattern != "inconclusivo")):
        raise ValueError(f"Decisão e padrão humano inconsistentes: {row['id']}")
    return "avaliado"


def consolidate(source, output, gold_path, evaluations_path=None, provider=None):
    if source.resolve() == output.resolve():
        raise ValueError("A análise deve ser gravada fora da pasta de coleta.")
    manifest = source / "manifesto.json"
    if not manifest.exists():
        raise ValueError("Coleta inexistente: manifesto.json não encontrado.")
    mode = json.loads(manifest.read_text(encoding="utf-8"))["mode"]
    if mode not in {"real", "test_infrastructure"}:
        raise ValueError("Modo desconhecido.")
    if mode != "real" and evaluations_path is not None:
        raise ValueError("Testes de infraestrutura não admitem avaliação científica.")
    gold_text = gold_path.read_text(encoding="utf-8")
    gold = json.loads(gold_text)
    extension_path = gold_path.parent / "extensao_preliminar.json"
    if extension_path.exists():
        extension = json.loads(extension_path.read_text(encoding="utf-8"))
        overlap = set(gold["cenarios"]) & set(extension["cenarios"])
        if overlap:
            raise ValueError(f"Cenários duplicados nos gabaritos: {sorted(overlap)}")
        gold["cenarios"].update(extension["cenarios"])
        gold_text += extension_path.read_text(encoding="utf-8")
    records = read_records(source)
    if provider:
        records = [record for record in records if record.get("provider") == provider]
    if any(record["mode"] != mode for record in records):
        raise ValueError("Mistura de modos detectada nos registros.")
    evaluations = read_evaluations(evaluations_path)
    unknown = set(evaluations) - {record["id"] for record in records}
    if unknown:
        raise ValueError("CSV humano contém IDs que não pertencem a esta coleta.")
    rows, pending = [], []
    for record in records:
        expected = gold["cenarios"][record["scenario"]]
        compatible = record["code_sha256"] == expected["code_sha256"]
        row = {key: record.get(key) for key in FIELDS if key in record}
        row.update(gabarito_status=gold["status"], gabarito_sha256=digest(gold_text),
                   codigo_compativel=compatible,
                   oportunidade_esperada=expected["oportunidade"],
                   padrao_esperado=expected["padrao_esperado"], local_esperado=expected["local"],
                   justificativa_gabarito=expected["justificativa_gof"],
                   decisao_correta=None, padrao_coincide=None)
        human = evaluations.get(record["id"], {key: "" for key in HUMAN_FIELDS})
        row.update({key: human.get(key, "") for key in HUMAN_FIELDS if key != "id"})
        if mode == "test_infrastructure":
            row["avaliacao_status"] = "teste_infraestrutura_nao_avaliavel"
        elif record["status"] != "success" or record.get("response_issue"):
            row["avaliacao_status"] = "revisar_falha_de_coleta"
        elif not compatible:
            row["avaliacao_status"] = "revisar_versao_do_gabarito"
        else:
            row["avaliacao_status"] = validate_evaluation(human)
            if row["avaliacao_status"] == "avaliado":
                decision = normalize(human["oportunidade"])
                # Inconclusive is retained as such, not silently converted to a negative.
                if decision != "inconclusivo":
                    row["decisao_correta"] = (decision == "sim") == expected["oportunidade"]
                    row["padrao_coincide"] = normalize(human["padrao"]) == normalize(expected["padrao_esperado"])
            else:
                pending.append({**human, "id": record["id"]})
        rows.append(row)
    output.mkdir(parents=True, exist_ok=True)
    existing = output / "consolidado.json"
    if existing.exists() and json.loads(existing.read_text(encoding="utf-8"))["mode"] != mode:
        raise ValueError("Pasta de análise reservada para outro modo.")
    form_path = output / "avaliacao_pendente.csv"
    if evaluations_path and evaluations_path.resolve() == form_path.resolve():
        raise ValueError("Copie o formulário para outro nome antes de preenchê-lo.")
    counts = {}
    for row in rows:
        counts[row["avaliacao_status"]] = counts.get(row["avaliacao_status"], 0) + 1
    save_json(existing, {"mode": mode, "generated_at": now(), "source": str(source.resolve()),
                         "gabarito_status": gold["status"], "contagens_operacionais": counts,
                         "observacao": "Comparações dependem de avaliação humana e de gabarito preliminar; não são validação automática de acerto.",
                         "registros": rows})
    write_csv(output / "consolidado.csv", rows, FIELDS)
    write_csv(form_path, pending, HUMAN_FIELDS)
    return counts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", type=Path, default=ROOT / "respostas/reais")
    parser.add_argument("--saida", type=Path)
    parser.add_argument("--gabarito", type=Path, default=ROOT / "gabarito/preliminar.json")
    parser.add_argument("--avaliacoes", type=Path)
    parser.add_argument("--modelo", choices=["gemini", "groq"])
    args = parser.parse_args(argv)
    try:
        manifest = json.loads((args.entrada / "manifesto.json").read_text(encoding="utf-8"))
        output = args.saida or ROOT / "analise" / ("testes" if manifest["mode"] == "test_infrastructure" else "reais")
        if args.modelo and not args.saida:
            output = output / args.modelo
        counts = consolidate(args.entrada, output, args.gabarito, args.avaliacoes, args.modelo)
    except (ValueError, OSError, KeyError) as error:
        parser.error(str(error))
    print(f"Consolidado em {output}: {json.dumps(counts, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
