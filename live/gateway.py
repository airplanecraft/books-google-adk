"""Meter every outbound text request in a persistent local ledger.
Book: Chapter 4, section 4.4
Run: python -m live.run
"""
import sqlite3
from pathlib import Path

from dotenv import dotenv_values
from google.adk.models.google_llm import Gemini
from google.genai import types
from pydantic import PrivateAttr

MODEL = "gemini-3.1-flash-lite"
LIMIT = 24
CAP = 1_000_000  # micro-CAD
RESERVE = 20_000


def charge(prompt: int, output: int) -> int:
    # USD 0.25/1.50 per million, conservative assumption CAD 2 per USD.
    return (prompt + 6 * output + 1) // 2


def config_size(cfg) -> int:
    # ADK can carry a Pydantic class until the SDK builds the wire schema.
    return len(cfg.model_dump_json(fallback=lambda schema: schema.model_json_schema()).encode())


class Budget:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with sqlite3.connect(path) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS calls (
                id INTEGER PRIMARY KEY, at TEXT DEFAULT CURRENT_TIMESTAMP,
                user TEXT DEFAULT 'reader', feature TEXT, model TEXT, status TEXT,
                input INTEGER, output INTEGER, microcad INTEGER)""")

    def reserve(self, feature: str) -> int:
        with sqlite3.connect(self.path) as db:
            db.execute("BEGIN IMMEDIATE")
            count, spent = db.execute(
                "SELECT count(*), coalesce(sum(microcad),0) FROM calls").fetchone()
            if count >= LIMIT or spent + RESERVE > CAP:
                raise RuntimeError("Local lab limit reached")
            return db.execute(
                "INSERT INTO calls(feature,model,status,microcad) VALUES(?,?,?,?)",
                (feature, MODEL, "reserved", RESERVE)).lastrowid

    def finish(self, token: int, prompt: int, output: int) -> None:
        with sqlite3.connect(self.path) as db:
            db.execute("UPDATE calls SET input=?, output=?, microcad=?, status='ok' WHERE id=?",
                       (prompt, output, charge(prompt, output), token))


class MeteredGemini(Gemini):
    _budget: Budget = PrivateAttr()
    _feature: str = PrivateAttr()

    async def generate_content_async(self, llm_request, stream=False):
        if stream or llm_request.model != MODEL:
            raise ValueError("Use the fixed text model without streaming.")
        cfg = llm_request.config
        cfg.max_output_tokens = 512
        cfg.thinking_config = types.ThinkingConfig(thinking_level="MINIMAL")
        cfg.automatic_function_calling = types.AutomaticFunctionCallingConfig(disable=True)
        size = sum(len(c.model_dump_json().encode()) for c in llm_request.contents)
        if size + config_size(cfg) > 16000:
            raise ValueError("Unexpected request size")
        token = self._budget.reserve(self._feature)
        async for response in super().generate_content_async(llm_request, stream=False):
            usage = response.usage_metadata
            if not usage or not usage.total_token_count or not usage.prompt_token_count:
                raise RuntimeError("Missing usage metadata")
            prompt = usage.prompt_token_count
            self._budget.finish(token, prompt, usage.total_token_count - prompt)
            yield response


def gateway(feature: str, env_file: Path, ledger: Path) -> MeteredGemini:
    key = dotenv_values(env_file, interpolate=False).get("GEMINI_API_KEY")
    if not key:
        raise ValueError("Configure GEMINI_API_KEY in .env")
    model = MeteredGemini(model=MODEL, client_kwargs={"api_key": key, "vertexai": False},
                          base_url="https://generativelanguage.googleapis.com",
                          retry_options=types.HttpRetryOptions(attempts=1))
    model._budget = Budget(ledger)
    model._feature = feature
    return model
