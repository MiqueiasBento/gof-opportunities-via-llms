"""TESTES DE INFRAESTRUTURA: envelopes e avaliações fictícios em pastas temporárias."""

import csv
import json
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

import coletar as c
import consolidar as a


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.output = self.root / "respostas"
        self.spec = c.make_spec("C01", "gemini", "P1", 1, simulate=True)

    def records(self):
        return c.read_records(self.output)

    def collect(self, **kwargs):
        return c.collect_cell(self.spec, self.output, transport=c.simulated_post, **kwargs)

    def test_providers_and_resume_without_new_call(self):
        for provider in c.MODELS:
            spec = c.make_spec("C01", provider, "P1", 1, simulate=True)
            self.assertEqual("success", c.collect_cell(spec, self.output, transport=c.simulated_post))
            with patch.object(c, "simulated_post", side_effect=AssertionError("não chamar")) as fake:
                self.assertEqual("skipped", c.collect_cell(spec, self.output, transport=fake))
        c.export_results(self.output)
        with (self.output / "resultados.csv").open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(2, len(rows))
        self.assertTrue(all("SIMULADA" in r["raw_response"] for r in rows))
        self.assertTrue(all(len(r["attempts"]) == 1 for r in self.records()))

    def test_rate_limit_then_success_preserves_error(self):
        replies = iter([(429, {"Retry-After": "0.25"}, '{"error":"rate limit"}'),
                        c.simulated_post(self.spec, "", 1)])
        waits = []
        result = c.collect_cell(self.spec, self.output, transport=lambda *args: next(replies), sleep=waits.append)
        self.assertEqual("success", result)
        self.assertEqual([0.25], waits)
        self.assertEqual(429, self.records()[0]["attempts"][0]["error"]["status"])

    def test_failure_then_resume_preserves_attempts_and_redacts_key(self):
        result = c.collect_cell(self.spec, self.output, key="secret-fixture",
                                transport=lambda *args: (401, {}, "secret-fixture unauthorized"))
        self.assertEqual("error", result)
        self.assertNotIn("secret-fixture", json.dumps(self.records()))
        self.assertEqual("success", self.collect())
        self.assertEqual(2, len(self.records()[0]["attempts"]))

    def test_retry_exhaustion_and_exponential_backoff(self):
        waits = []
        result = c.collect_cell(self.spec, self.output, transport=lambda *args: (503, {}, "unavailable"),
                                sleep=waits.append, max_attempts=3)
        self.assertEqual("error", result)
        self.assertEqual([2, 4], waits)
        self.assertEqual(3, len(self.records()[0]["attempts"]))

    def test_timeout_requires_explicit_retry(self):
        def fail(*args):
            raise URLError("network")
        self.assertEqual("uncertain", c.collect_cell(self.spec, self.output, transport=fail))
        self.assertEqual("uncertain_skipped", self.collect())
        self.assertEqual("success", self.collect(retry_uncertain=True))

    def test_interruption_leaves_durable_running_record(self):
        def interrupt(*args):
            raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            c.collect_cell(self.spec, self.output, transport=interrupt)
        self.assertEqual("running", self.records()[0]["status"])
        self.assertEqual("uncertain_skipped", self.collect())

    def test_empty_and_invalid_responses_are_not_resampled(self):
        for raw, status in [("{}", "empty_response"), ("not json", "invalid_response")]:
            output = self.root / status
            self.assertEqual(status, c.collect_cell(self.spec, output, transport=lambda *args: (200, {}, raw)))
            self.assertEqual("skipped", c.collect_cell(self.spec, output, transport=c.simulated_post))

    def test_truncated_response_is_flagged(self):
        raw = json.dumps({"candidates": [{"content": {"parts": [{"text": "SIMULADO parcial"}]},
                                         "finishReason": "MAX_TOKENS"}]})
        c.collect_cell(self.spec, self.output, transport=lambda *args: (200, {}, raw))
        self.assertEqual("truncated", self.records()[0]["response_issue"])

    def test_identity_tracks_experiment_changes(self):
        baseline = self.spec["id"]
        alternatives = [c.make_spec("C01", "gemini", "P1", 2, simulate=True),
                        c.make_spec("C01", "gemini", "P2", 1, simulate=True),
                        c.make_spec("C01", "gemini", "P1", 1, simulate=True, temperature=0.5),
                        c.make_spec("C01", "gemini", "P1", 1, simulate=False)]
        self.assertTrue(all(spec["id"] != baseline for spec in alternatives))

    def test_prompts_do_not_contain_answer_key(self):
        for scenario in ["C01", "C02", "C03", "C04"]:
            for prompt in ["P1", "P2"]:
                spec = c.make_spec(scenario, "gemini", prompt, 1)
                text = spec["prompt_text"]
                for leaked in ["Strategy", "Factory Method", "controle", "gabarito"]:
                    self.assertNotIn(leaked, text)
                self.assertIn("nenhum padrão é necessário", text)
                self.assertEqual(1, len(spec["request_body"]["contents"]))

    def test_cli_one_to_three_and_mode_separation(self):
        args = ["--simular", "--saida", str(self.output), "--cenario", "C01", "--modelo", "groq", "--prompt", "P2"]
        with patch.object(c, "post", side_effect=AssertionError("Sem rede")):
            self.assertEqual(0, c.main(args))
            self.assertEqual(0, c.main(args + ["--repeticoes", "3"]))
            self.assertEqual(0, c.main(args + ["--repeticoes", "3"]))
        self.assertEqual(3, len(self.records()))
        self.assertTrue(all(len(record["attempts"]) == 1 for record in self.records()))
        with patch.dict("os.environ", {"GROQ_API_KEY": "fake-test-only"}):
            with self.assertRaises(SystemExit):
                c.main(args[1:])

    def test_dry_run_does_not_create_output(self):
        with patch("builtins.print"), patch.object(c, "post", side_effect=AssertionError("Sem rede")):
            self.assertEqual(0, c.main(["--dry-run", "--saida", str(self.output)]))
        self.assertFalse(self.output.exists())

    def test_rest_adapters_send_expected_endpoint_auth_and_body(self):
        for provider in c.MODELS:
            spec = c.make_spec("C01", provider, "P1", 1)
            with patch.object(c, "urlopen") as open_mock:
                response = open_mock.return_value.__enter__.return_value
                response.status = 200
                response.headers = {"Content-Type": "application/json"}
                response.read.return_value = b'{}'
                self.assertEqual((200, {"Content-Type": "application/json"}, "{}"), c.post(spec, "fixture-key", 9))
                request = open_mock.call_args.args[0]
                headers = {k.lower(): v for k, v in request.header_items()}
                self.assertEqual(c.MODELS[provider][2], request.full_url)
                self.assertEqual("POST", request.get_method())
                self.assertEqual(spec["request_body"], json.loads(request.data))
                self.assertNotIn("fixture-key", request.full_url)
                self.assertNotIn("fixture-key", request.data.decode())
                if provider == "gemini":
                    self.assertEqual("fixture-key", headers["x-goog-api-key"])
                else:
                    self.assertEqual("Bearer fixture-key", headers["authorization"])

    def test_rest_adapter_preserves_http_error_body(self):
        error = HTTPError(self.spec["endpoint"], 429, "rate limit", {"Retry-After": "7"}, io.BytesIO(b'{"error":"quota"}'))
        with patch.object(c, "urlopen", side_effect=error):
            self.assertEqual((429, {"Retry-After": "7"}, '{"error":"quota"}'), c.post(self.spec, "fixture-key", 1))

    def test_retry_after_http_date(self):
        with patch.object(c.time, "time", return_value=0):
            self.assertEqual(5, c.retry_delay({"retry-after": "Thu, 01 Jan 1970 00:00:05 GMT"}, 1, 2))

    def test_mismatched_gold_source_is_not_scored(self):
        self.spec = c.make_spec("C01", "gemini", "P1", 1)
        self.collect()
        c.save_json(self.output / "manifesto.json", {"mode": "real"})
        gold = json.loads((c.ROOT / "gabarito/preliminar.json").read_text())
        gold["cenarios"]["C01"]["code_sha256"] = "incompatible-fixture"
        gold_path = self.root / "gold-fixture.json"
        c.save_json(gold_path, gold)
        counts = a.consolidate(self.output, self.root / "analysis", gold_path)
        self.assertEqual({"revisar_versao_do_gabarito": 1}, counts)

    def test_simulated_analysis_never_classifies(self):
        self.collect()
        c.save_json(self.output / "manifesto.json", {"mode": "test_infrastructure"})
        analysis = self.root / "analise"
        counts = a.consolidate(self.output, analysis, c.ROOT / "gabarito/preliminar.json")
        self.assertEqual({"teste_infraestrutura_nao_avaliavel": 1}, counts)
        row = json.loads((analysis / "consolidado.json").read_text())["registros"][0]
        self.assertIsNone(row["decisao_correta"])
        with self.assertRaises(ValueError):
            a.consolidate(self.output, analysis, c.ROOT / "gabarito/preliminar.json", self.root / "fake.csv")

    def test_human_comparison_only_after_explicit_annotation(self):
        # Synthetic real-shaped fixture, temporary only; no scientific data is produced.
        self.spec = c.make_spec("C01", "gemini", "P1", 1)
        self.collect()
        c.save_json(self.output / "manifesto.json", {"mode": "real"})
        analysis = self.root / "analise"
        gold = c.ROOT / "gabarito/preliminar.json"
        self.assertEqual({"pendente": 1}, a.consolidate(self.output, analysis, gold))
        human = self.root / "human-fixture.csv"
        row = {"id": self.spec["id"], "avaliador": "TESTE FICTÍCIO", "oportunidade": "sim",
               "padrao": "Strategy", "local_correto": "sim", "justificativa_nota": "2", "observacoes": "FIXTURE"}
        c.write_csv(human, [row], a.HUMAN_FIELDS)
        self.assertEqual({"avaliado": 1}, a.consolidate(self.output, analysis, gold, human))
        result = json.loads((analysis / "consolidado.json").read_text())["registros"][0]
        self.assertTrue(result["decisao_correta"])
        self.assertTrue(result["padrao_coincide"])
        row.update(oportunidade="inconclusivo", padrao="inconclusivo")
        c.write_csv(human, [row], a.HUMAN_FIELDS)
        a.consolidate(self.output, analysis, gold, human)
        result = json.loads((analysis / "consolidado.json").read_text())["registros"][0]
        self.assertIsNone(result["decisao_correta"])


if __name__ == "__main__":
    unittest.main()
