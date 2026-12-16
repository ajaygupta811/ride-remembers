"""Cognee memory: shared KB, shared de-identified past cases, one private dataset per member (L8)."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone

from .config import CASES_DATASET, DATA, KB_DATASET, SF, member_dataset, setup_cognee
from .kb import articles

cognee = setup_cognee()
from cognee import SearchType  # noqa: E402


# Shared, de-identified past cases. Member-identified seeded cases go to that member's dataset.
SHARED_CASE_FILES = sorted((DATA / "cases").glob("case_*.md"))
MEMBER_CASE_FILES = sorted((SF / "cases").glob("sf_case_*.md"))  # includes the one 00001028


class ScopeError(RuntimeError):
    pass


def allowed_scope(member_id: str) -> list[str]:
    return [member_dataset(member_id), KB_DATASET, CASES_DATASET]


async def scoped_recall(member_id: str, query: str, datasets: list[str], top_k: int, query_type=SearchType.CHUNKS):
    """Every recall is scoped to [member_<id>, peloton_kb, past_cases] (L8)."""
    scope = allowed_scope(member_id)
    if not datasets or any(d not in scope for d in datasets):
        raise ScopeError(f"recall outside scope {scope}: {datasets}")
    return await cognee.recall(query, query_type=query_type, datasets=datasets, top_k=top_k, auto_route=False)


def result_texts(results) -> list[str]:
    """Pull chunk text out of recall results, whatever entry shape this Cognee version returns."""
    texts: list[str] = []

    def walk(obj):
        if obj is None:
            return
        if isinstance(obj, str):
            texts.append(obj)
            return
        if isinstance(obj, dict):
            if isinstance(obj.get("text"), str):
                texts.append(obj["text"])
                return
            for key in ("search_result", "result", "results", "context", "chunks", "content"):
                if key in obj:
                    walk(obj[key])
            return
        if isinstance(obj, (list, tuple)):
            for x in obj:
                walk(x)
            return
        if hasattr(obj, "model_dump"):
            walk(obj.model_dump())
            return
        walk(getattr(obj, "__dict__", None))

    walk(results)
    seen, out = set(), []
    for t in texts:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


async def _dataset_names() -> set[str]:
    try:
        return {d.name for d in await cognee.datasets.list_datasets()}
    except Exception:
        return set()


async def load(reset: bool = False):
    """Load peloton_kb, past_cases and the members' seeded cases. Build docs are never loaded."""
    if reset:
        await cognee.prune.prune_data()
        await cognee.prune.prune_system(metadata=True)
    existing = await _dataset_names()
    if KB_DATASET not in existing:
        await cognee.remember([a.memory_text() for a in articles().values()], dataset_name=KB_DATASET, self_improvement=False, extractor="gliner_demo")
    if CASES_DATASET not in existing:
        await cognee.remember([p.read_text() for p in SHARED_CASE_FILES], dataset_name=CASES_DATASET, self_improvement=False, extractor="gliner_demo")
    for p in MEMBER_CASE_FILES:
        text = p.read_text()
        member_id = re.search(r"Member:\s*(CUST-\d+)", text).group(1)
        ds = member_dataset(member_id)
        if ds not in existing:
            mine = [q.read_text() for q in MEMBER_CASE_FILES if member_id in q.read_text()]
            await cognee.remember(mine, dataset_name=ds, self_improvement=False, extractor="gliner_demo")
            existing.add(ds)


# ---- History records (one per member per article, stored in member_<id>) ----

RECORD_TAG = "HISTORY_RECORD"


def record_text(member_id: str, record: dict, version: int) -> str:
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    payload = json.dumps(record, ensure_ascii=False)
    return (
        f"{RECORD_TAG} v{version} · member {member_id} · article {record['article']} · {stamp}\n"
        f"Troubleshooting history for {record['article']}: status {record['status']}, last step {record['last_step']}.\n"
        f"RECORD_JSON {payload}"
    )


def parse_records(texts: list[str], article: str) -> list[tuple[int, dict]]:
    out = []
    for t in texts:
        for m in re.finditer(rf"{RECORD_TAG} v(\d+)[^\n]*\n(?:.*\n)*?RECORD_JSON (\{{.*\}})", t):
            try:
                rec = json.loads(m.group(2))
            except json.JSONDecodeError:
                continue
            if rec.get("article") == article:
                out.append((int(m.group(1)), rec))
    return out


async def read_history(member_id: str, article: str) -> tuple[int, dict] | None:
    """Latest (version, record) for this member and article, or None."""
    ds = member_dataset(member_id)
    if ds not in await _dataset_names():
        return None
    results = await scoped_recall(member_id, f"{RECORD_TAG} {article}", [ds], top_k=20, query_type=SearchType.CHUNKS_LEXICAL)
    recs = parse_records(result_texts(results), article)
    if not recs:
        results = await scoped_recall(member_id, f"{RECORD_TAG} {article}", [ds], top_k=20)
        recs = parse_records(result_texts(results), article)
    return max(recs, key=lambda r: r[0]) if recs else None


async def write_history(member_id: str, record: dict, version: int):
    """Append a new version of the record. Earlier versions stay (append-only memory)."""
    await cognee.remember(record_text(member_id, record, version), dataset_name=member_dataset(member_id), self_improvement=False, extractor="gliner_demo")


async def reset_member(member_id: str):
    """Forget a member's private memory (history records), then restore their seeded cases."""
    ds = member_dataset(member_id)
    if ds in await _dataset_names():
        await cognee.forget(dataset=ds)
    mine = [p.read_text() for p in MEMBER_CASE_FILES if member_id in p.read_text()]
    if mine:
        await cognee.remember(mine, dataset_name=ds, self_improvement=False, extractor="gliner_demo")
