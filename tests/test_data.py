"""Offline checks on the static inputs. No Cognee, no API key, no network."""

import re

from ride_remembers import config
from ride_remembers.kb import GUIDED_ARTICLE, articles, search


def test_seven_guided_steps_in_order():
    steps = config.steps()["steps"]
    assert [s["step_no"] for s in steps] == list(range(1, 8))
    assert all(s["text"] for s in steps)


def test_support_exits_only_where_expected():
    exits = {s["step_no"] for s in config.steps()["steps"] if s["support_exit_condition"]}
    assert exits == {1, 5, 7}


def test_eight_exact_escalation_reasons():
    reasons = config.escalation_reasons()
    assert len(reasons) == 8
    assert reasons["L5"] == "Guided troubleshooting step requires support"


def test_turn_limit_covers_three_turns_per_step():
    assert config.TURN_LIMIT == 3 * len(config.steps()["steps"])


def test_kb_registry_has_one_guided_article_with_intents():
    arts = articles()
    assert len(arts) == 4
    assert [a.name for a in arts.values() if a.guided] == [GUIDED_ARTICLE]
    assert all(a.intent for a in arts.values())


def test_build_docs_are_never_loaded_as_kb():
    paths = {a.path.name for a in articles().values()}
    assert not paths & {"BUILD_BRIEF.md", "EXPORT_NOTES.md", "flows.md"}


def test_in_memory_search_ranks_warranty_article_for_warranty_question():
    top = search("is accidental damage like a spill covered by the care plan", k=1)[0]
    assert "Care Plan" in top.title


def test_members_are_synthetic_and_scoped_dataset_names():
    for member_id, m in config.members().items():
        assert "Synthetic" in m["note"]
        assert config.member_dataset(member_id).startswith("member_cust_")


BRAND = re.compile("pel" + "oton", re.I)  # split so the repo-wide brand scan stays clean


def test_no_brand_terms_in_data():
    """The demo content is fictional: no real brand name anywhere under data/ or ontology/."""
    hits = [p for d in ("data", "ontology") for p in (config.ROOT / d).rglob("*")
            if p.is_file() and re.search(BRAND, p.read_text(encoding="utf-8", errors="ignore"))]
    assert hits == []
