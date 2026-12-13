import os
import sys
import types

# Stub heavy/optional runtime modules so parse_critique_response can be unit-tested offline.
if "langchain_groq" not in sys.modules:
    groq_mod = types.ModuleType("langchain_groq")
    groq_mod.ChatGroq = object
    sys.modules["langchain_groq"] = groq_mod
if "langchain_core" not in sys.modules:
    lc_core = types.ModuleType("langchain_core")
    lc_msgs = types.ModuleType("langchain_core.messages")
    lc_msgs.SystemMessage = object
    lc_msgs.HumanMessage = object
    sys.modules["langchain_core"] = lc_core
    sys.modules["langchain_core.messages"] = lc_msgs
if "state" not in sys.modules:
    state_mod = types.ModuleType("state")
    state_mod.ResearchState = dict
    sys.modules["state"] = state_mod

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.critique_agent import parse_critique_response


def test_parse_json_fence():
    score, feedback = parse_critique_response('```json\n{"score": 9, "feedback": "Strong citations."}\n```')
    assert score == 9
    assert feedback == "Strong citations."


def test_parse_plain_fence():
    score, feedback = parse_critique_response('```\n{"score": 6, "feedback": "Needs sources."}\n```')
    assert score == 6
    assert feedback == "Needs sources."


def test_parse_clamps_out_of_range_scores():
    high_score, _ = parse_critique_response('{"score": 15, "feedback": "Great"}')
    low_score, _ = parse_critique_response('{"score": 0, "feedback": "Poor"}')
    assert high_score == 10
    assert low_score == 1


if __name__ == "__main__":
    test_parse_json_fence()
    test_parse_plain_fence()
    test_parse_clamps_out_of_range_scores()
    print("All critique tests passed.")
