import os, json, time
from typing import Dict, Any, List, Tuple
from dotenv import load_dotenv
from .domain import IRAGService, IVectorStore, Doc
from .api_client import ApiClient

load_dotenv()

class SimpleRAG(IRAGService):
    def __init__(self, store: IVectorStore, model: str | None = None, artefacts_dir: str = "../artefacts"):
        self.store = store
        self.model = model or os.getenv("MODEL", "gpt-4o-mini")
        self.api = ApiClient()
        self.artefacts_dir = artefacts_dir

    def _build_prompt(self, hits: List[Tuple[Doc, float]], q: str) -> str:
        ctx = "\n\n".join([f"[{i+1}] {d.title}\n{d.text}" for i, (d, _) in enumerate(hits)])
        return (
            "Responde SOLO con el CONTEXTO. Si falta info, di 'No sé'. "
            "Usa citas [1], [2].\n\n"
            f"CONTEXTO:\n{ctx}\n\nPREGUNTA: {q}\nRESPUESTA:"
        )

    def _parse_llm_response(self, resp: Any) -> str:
        # Responses API
        if isinstance(resp, dict) and "output" in resp and isinstance(resp["output"], str):
            return resp["output"]
        # Chat Completions
        if isinstance(resp, dict) and "choices" in resp:
            try:
                return resp["choices"][0]["message"]["content"]
            except Exception:
                pass
        # Desconocido: devolver str del objeto
        return str(resp)

    def answer(self, question: str, k: int = 4, threshold: float = 0.12) -> Dict[str, Any]:
        t0 = time.time()
        hits = self.store.search(question, k)
        best = max([s for _, s in hits], default=0.0)
        if not hits or best < threshold:
            out = {"answer": "No sé", "sources": []}
            self._log(question, k, threshold, time.time() - t0, hits, out)
            return out

        prompt = self._build_prompt(hits, question)
        resp = self.api.post({"model": self.model, "input": prompt}) or {}
        answer_text = self._parse_llm_response(resp)

        out = {
            "answer": answer_text,
            "sources": [{"id": d.id, "title": d.title, "score": round(s, 3)} for d, s in hits],
        }
        self._log(question, k, threshold, time.time() - t0, hits, out)
        return out

    def _log(self, q: str, k: int, threshold: float, latency_s: float, hits, out) -> None:
        os.makedirs(self.artefacts_dir, exist_ok=True)
        rec = {
            "question": q,
            "k": k,
            "threshold": threshold,
            "latency_ms": int(latency_s * 1000),
            "sources": [{"id": d.id, "title": d.title, "score": s} for d, s in hits],
            "answer_preview": (out.get("answer") or "")[:200],
        }
        with open(os.path.join(self.artefacts_dir, "logs.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
