#!/usr/bin/env python3
"""Coleta independente e retomável. Apenas biblioteca padrão; Linux/Python 3.10+."""

import argparse
import csv
import fcntl
import hashlib
import io
import json
import math
import os
from pathlib import Path
import random
import sys
import tempfile
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
PROTOCOL = "piloto-1"
MODELS = {
    "gemini": ("gemini-3-flash-preview", "GEMINI_API_KEY",
               "https://generativelanguage.googleapis.com/v1beta/models/gemini-3-flash-preview:generateContent"),
    "groq": ("openai/gpt-oss-20b", "GROQ_API_KEY",
             "https://api.groq.com/openai/v1/chat/completions"),
}
TERMINAL = {"success", "empty_response", "invalid_response"}
CSV_FIELDS = ["id", "mode", "scenario", "provider", "model", "returned_model", "prompt",
              "repetition", "created_at", "updated_at", "status", "parameters", "attempts",
              "finish_reason", "response_issue", "raw_response", "errors", "code_sha256",
              "prompt_sha256", "prompt_text"]


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def atomic_text(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".tmp-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def save_json(path, value):
    atomic_text(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def write_csv(path, rows, fields):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow({key: canonical(value) if isinstance(value, (dict, list)) else value
                         for key, value in row.items() if key in fields})
    atomic_text(path, buffer.getvalue())


def read_records(output):
    return [json.loads(path.read_text(encoding="utf-8"))
            for path in sorted((Path(output) / "registros").glob("*.json"))]


def export_results(output):
    records = read_records(output)
    save_json(Path(output) / "resultados.json", records)
    rows = []
    for record in records:
        row = dict(record)
        row["attempts"] = len(record["attempts"])
        row["errors"] = [a["error"] for a in record["attempts"] if a.get("error")]
        rows.append(row)
    write_csv(Path(output) / "resultados.csv", rows, CSV_FIELDS)


def make_spec(scenario, provider, prompt, repetition, *, simulate=False,
              temperature=0.2, max_tokens=4096, thinking_level="low", reasoning_effort="low"):
    code = (ROOT / "cenarios" / f"{scenario}.java").read_text(encoding="utf-8")
    template = (ROOT / "prompts" / f"{prompt}.txt").read_text(encoding="utf-8")
    context = ""
    if prompt == "P2":
        context = json.loads((ROOT / "prompts/contextos.json").read_text(encoding="utf-8"))[scenario]
    rendered = template.format(codigo=code.rstrip(), contexto=context)
    model, _, endpoint = MODELS[provider]
    if provider == "gemini":
        parameters = {"temperature": temperature, "maxOutputTokens": max_tokens,
                      "thinkingConfig": {"thinkingLevel": thinking_level}}
        body = {"contents": [{"role": "user", "parts": [{"text": rendered}]}],
                "generationConfig": parameters}
    else:
        parameters = {"temperature": temperature, "max_completion_tokens": max_tokens,
                      "reasoning_effort": reasoning_effort}
        body = {"model": model, "messages": [{"role": "user", "content": rendered}], **parameters}
    spec = {"protocol": PROTOCOL, "mode": "test_infrastructure" if simulate else "real",
            "scenario": scenario, "provider": provider, "model": model, "prompt": prompt,
            "repetition": repetition, "parameters": parameters, "endpoint": endpoint,
            "code_sha256": digest(code), "prompt_sha256": digest(rendered),
            "prompt_text": rendered, "context": context, "request_body": body}
    spec["id"] = digest(canonical(spec))
    return spec


def post(spec, key, timeout):
    headers = {"Content-Type": "application/json", "User-Agent": "gof-pilot/1"}
    if spec["provider"] == "gemini":
        headers["x-goog-api-key"] = key
    else:
        headers["Authorization"] = "Bearer " + key
    request = Request(spec["endpoint"], data=canonical(spec["request_body"]).encode("utf-8"),
                      headers=headers, method="POST")
    try:
        with urlopen(request, timeout=timeout) as response:
            return response.status, dict(response.headers), response.read().decode("utf-8")
    except HTTPError as error:
        return error.code, dict(error.headers), error.read().decode("utf-8", errors="replace")


def simulated_post(spec, key, timeout):
    message = "[TESTE DE INFRAESTRUTURA — RESPOSTA SIMULADA; SEM CLASSIFICAÇÃO CIENTÍFICA]"
    if spec["provider"] == "gemini":
        body = {"modelVersion": "SIMULADO/gemini-3-flash-preview", "candidates": [
            {"content": {"parts": [{"text": message}]}, "finishReason": "STOP"}]}
    else:
        body = {"model": "SIMULADO/openai/gpt-oss-20b", "choices": [
            {"message": {"content": message}, "finish_reason": "stop"}]}
    return 200, {}, canonical(body)


def parse_response(provider, raw):
    data = json.loads(raw)
    if provider == "gemini":
        candidate = (data.get("candidates") or [{}])[0]
        parts = candidate.get("content", {}).get("parts", [])
        text = "".join(part.get("text", "") for part in parts if not part.get("thought"))
        return text, data.get("modelVersion"), candidate.get("finishReason")
    choice = (data.get("choices") or [{}])[0]
    return (choice.get("message", {}).get("content") or "", data.get("model"),
            choice.get("finish_reason"))


def quota_details(raw):
    """Lê instruções de espera do Gemini sem depender da redação da mensagem."""
    daily, delay = False, None
    try:
        error = json.loads(raw).get("error", {})
        for detail in error.get("details", []):
            for violation in detail.get("violations", []):
                identifier = violation.get("quotaId", "").lower()
                daily |= "perday" in identifier or "per_day" in identifier
            value = detail.get("retryDelay", "")
            if isinstance(value, str) and value.endswith("s"):
                seconds = float(value[:-1])
                if math.isfinite(seconds) and seconds >= 0:
                    delay = max(delay or 0, seconds)
        message = error.get("message", "").lower()
        daily |= "per day limit" in message or "requests per day" in message
    except (ValueError, TypeError, AttributeError):
        pass
    return daily, delay


def retry_delay(headers, attempt, base, raw=""):
    _, body_delay = quota_details(raw)
    value = next((v for k, v in headers.items() if k.lower() == "retry-after"), None)
    if value is not None:
        try:
            seconds = float(value)
            if math.isfinite(seconds):
                return max(0, seconds, body_delay or 0)
        except ValueError:
            try:
                return max(0, parsedate_to_datetime(value).timestamp() - time.time(), body_delay or 0)
            except (ValueError, TypeError, OverflowError):
                pass
    return max(min(60, base * 2 ** (attempt - 1)), body_delay or 0)


def collect_cell(spec, output, *, key="", transport=post, sleep=time.sleep,
                 max_attempts=3, timeout=120, backoff=2, retry_uncertain=False,
                 collection_batch=None):
    path = Path(output) / "registros" / f"{spec['id']}.json"
    record = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {
        **spec, "created_at": now(), "attempts": [], "status": "new",
        "collector_sha256": digest(Path(__file__).read_text(encoding="utf-8")),
        "python_version": sys.version, "raw_response": "", "returned_model": None,
        "finish_reason": None, "response_issue": None,
    }
    if record["status"] in TERMINAL:
        return "skipped"
    if record["status"] in {"running", "uncertain"} and not retry_uncertain:
        return "uncertain_skipped"
    for index in range(1, max_attempts + 1):
        event = {"number": len(record["attempts"]) + 1, "started_at": now(),
                 "collection_batch": collection_batch,
                 "collector_sha256": digest(Path(__file__).read_text(encoding="utf-8")),
                 "timeout_seconds": timeout, "max_attempts_this_run": max_attempts,
                 "backoff_seconds": backoff, "status": "running", "error": None}
        record["attempts"].append(event)
        record.update(status="running", updated_at=now())
        save_json(path, record)
        started = time.monotonic()
        delay = None
        try:
            status, headers, raw = transport(spec, key, timeout)
            # Never persist an API key, even if a provider echoes it in an error.
            raw = raw.replace(key, "[REDACTED]") if key else raw
            event.update(http_status=status, raw_http_body=raw)
            if 200 <= status < 300:
                try:
                    text, version, reason = parse_response(spec["provider"], raw)
                    if not isinstance(text, str):
                        raise ValueError("Conteúdo não textual")
                    record.update(raw_response=text, returned_model=version, finish_reason=reason,
                                  status="success" if text.strip() else "empty_response",
                                  response_issue="truncated" if reason in {"MAX_TOKENS", "length"}
                                  else (None if text.strip() else "empty_or_blocked"))
                except (ValueError, TypeError, KeyError, IndexError, AttributeError):
                    record.update(status="invalid_response", response_issue="invalid_envelope")
                    event["error"] = {"type": "invalid_response", "message": "Envelope inválido; corpo preservado."}
            else:
                event["error"] = {"type": "http_error", "status": status}
                record["status"] = "error"
                daily, body_delay = quota_details(raw)
                if status == 429 and daily:
                    event["daily_quota_exhausted"] = True
                    event["suggested_retry_seconds"] = body_delay
                elif status in {408, 429, 500, 502, 503, 504} and index < max_attempts:
                    delay = retry_delay(headers, index, backoff, raw)
        except (URLError, TimeoutError, OSError) as error:
            # The server may have processed the request: do not silently resample.
            record["status"] = "uncertain"
            event["error"] = {"type": type(error).__name__,
                              "message": "Falha de transporte; conclusão remota desconhecida."}
        event.update(status=record["status"], ended_at=now(),
                     elapsed_seconds=round(time.monotonic() - started, 3), retry_wait_seconds=delay)
        record["updated_at"] = now()
        save_json(path, record)
        if delay is None:
            break
        print(f"  HTTP temporário; nova tentativa em {delay:.1f}s", flush=True)
        sleep(delay)
    return "daily_quota_exhausted" if event.get("daily_quota_exhausted") else record["status"]


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("use um inteiro positivo")
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    available = sorted(path.stem for path in (ROOT / "cenarios").glob("C*.java"))
    parser.add_argument("--cenario", nargs="+", choices=available, default=available)
    parser.add_argument("--modelo", nargs="+", choices=list(MODELS), default=list(MODELS))
    parser.add_argument("--prompt", nargs="+", choices=["P1", "P2"], default=["P1", "P2"])
    parser.add_argument("--repeticoes", type=int, choices=[1, 2, 3], default=1,
                        help="total desejado: 3 mantém a repetição 1 e acrescenta 2 e 3")
    parser.add_argument("--repeticao", type=int, choices=[1, 2, 3], help="executar só esta repetição")
    parser.add_argument("--simular", action="store_true", help="teste sem rede ou chaves")
    parser.add_argument("--dry-run", action="store_true", help="mostrar requisições; não grava nem usa rede")
    parser.add_argument("--saida", type=Path)
    parser.add_argument("--temperatura", type=float, default=0.2)
    parser.add_argument("--max-tokens", type=positive_int, default=4096)
    parser.add_argument("--thinking-level", choices=["low", "medium", "high"], default="low")
    parser.add_argument("--reasoning-effort", choices=["low", "medium", "high"], default="low")
    parser.add_argument("--tentativas", type=positive_int, default=3)
    parser.add_argument("--timeout", type=positive_int, default=120)
    parser.add_argument("--intervalo", type=float, default=2)
    parser.add_argument("--intervalo-gemini", type=float, default=13,
                        help="intervalo mínimo para o Gemini; padrão 13s para até 5 chamadas/minuto")
    parser.add_argument("--lote-coleta", help="identificador operacional da rodada; não altera o ID experimental")
    parser.add_argument("--ordem-seed", type=int, default=20261124)
    parser.add_argument("--retry-uncertain", action="store_true",
                        help="repetir requisições interrompidas; pode haver cobrança remota anterior")
    args = parser.parse_args(argv)
    if not math.isfinite(args.temperatura) or not 0 <= args.temperatura <= 2:
        parser.error("--temperatura deve estar entre 0 e 2")
    if not math.isfinite(args.intervalo) or args.intervalo < 0:
        parser.error("--intervalo deve ser não negativo")
    if not math.isfinite(args.intervalo_gemini) or args.intervalo_gemini < 0:
        parser.error("--intervalo-gemini deve ser não negativo")
    repetitions = [args.repeticao] if args.repeticao else range(1, args.repeticoes + 1)
    specs = [make_spec(s, m, p, r, simulate=args.simular, temperature=args.temperatura,
                       max_tokens=args.max_tokens, thinking_level=args.thinking_level,
                       reasoning_effort=args.reasoning_effort)
             for s in dict.fromkeys(args.cenario) for m in dict.fromkeys(args.modelo)
             for p in dict.fromkeys(args.prompt) for r in repetitions]
    random.Random(args.ordem_seed).shuffle(specs)
    if args.dry_run:
        print(json.dumps(specs, ensure_ascii=False, indent=2))
        return 0
    output = args.saida or ROOT / "respostas" / ("testes" if args.simular else "reais")
    if not args.simular:
        missing = [MODELS[m][1] for m in args.modelo if not os.environ.get(MODELS[m][1])]
        if missing:
            parser.error("Defina no ambiente: " + ", ".join(sorted(set(missing))))
    output.mkdir(parents=True, exist_ok=True)
    with (output / ".coleta.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.error("Já existe coleta em execução nesta pasta.")
        manifest_path = output / "manifesto.json"
        mode = specs[0]["mode"]
        if manifest_path.exists():
            if json.loads(manifest_path.read_text(encoding="utf-8"))["mode"] != mode:
                parser.error("Pasta reservada para outro modo: não misture testes e dados reais.")
        else:
            if read_records(output):
                parser.error("Pasta com registros sem manifesto; use outra pasta.")
            save_json(manifest_path, {"mode": mode, "protocol": PROTOCOL, "created_at": now()})
        print(f"Modo: {mode}; {len(specs)} células; saída: {output}", flush=True)
        bad = False
        blocked_providers = set()
        try:
            for spec in specs:
                if spec["provider"] in blocked_providers:
                    continue
                spec["execution_order_seed"] = args.ordem_seed
                result = collect_cell(spec, output,
                                      key="" if args.simular else os.environ[MODELS[spec["provider"]][1]],
                                      transport=simulated_post if args.simular else post,
                                      max_attempts=args.tentativas, timeout=args.timeout,
                                      retry_uncertain=args.retry_uncertain,
                                      collection_batch=args.lote_coleta)
                print(f"{spec['scenario']} {spec['provider']} {spec['prompt']} r{spec['repetition']}: {result}", flush=True)
                bad |= result not in {"success", "skipped"}
                if result == "daily_quota_exhausted":
                    blocked_providers.add(spec["provider"])
                    print(f"Cota diária de {spec['provider']} esgotada: chamadas restantes deste provedor suspensas nesta execução.", flush=True)
                if result not in {"skipped", "uncertain_skipped"}:
                    export_results(output)
                    if not args.simular:
                        time.sleep(max(args.intervalo, args.intervalo_gemini)
                                   if spec["provider"] == "gemini" else args.intervalo)
        finally:
            export_results(output)
    print("Execução encerrada. " + ("Há pendências; consulte os registros." if bad else
                                   "Seleção percorrida; confira os estados e eventuais respostas inválidas anteriores."), flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nInterrompido. Registros persistidos; revise células running/uncertain antes de retomar.", file=sys.stderr)
        sys.exit(130)
