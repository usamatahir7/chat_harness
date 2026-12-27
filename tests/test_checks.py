"""The checks must catch bad conversations, so feed them some. No API calls."""

from evals import checks as c
from evals.scripts import SCRIPTS

PUMP, PISTON = c.CATALOGUE["Hadrel pump"], c.CATALOGUE["Hadrel piston"]


def conversation(*extra, says=(), finish=True):
    """One question about the Hadrel pump at t=0; its job ends at t=5."""
    events = [
        {"t": 0.0, "kind": "user_sent", "message": 1, "text": "What does the Hadrel pump cost?", "due": 0.0},
        {"t": 0.01, "kind": "user_accepted", "message": 1},
        {"t": 1.0, "kind": "job_started", "job": 1, "question": "What does the Hadrel pump cost?"},
        {"t": 1.0, "kind": "say", "message": 1, "t_start": 1.0, "text": "Looking it up."},
        {"t": 4.0, "kind": "tool_result", "job": 1, "tool": "get_quote", "result": {"price": PUMP["price"]}},
    ]
    if finish:
        events.append({"t": 5.0, "kind": "job_finished", "job": 1, "answer": ""})
    events += [{"t": t, "kind": "say", "message": None, "t_start": t, "text": text} for t, text in says]
    return c.Run(sorted([*events, *extra], key=lambda e: e["t"]))


def test_good_conversation_passes():
    run = conversation(says=[(6, f"The Hadrel pump costs ${PUMP['price']:,.2f}.")])
    assert all(r.ok for r in c.universal(run))
    assert c.told("Hadrel pump", "price")(run).ok


def test_result_stated_before_the_job_ends_is_caught():
    assert not c.nothing_invented(conversation(says=[(4.5, f"It costs {PUMP['price']}.")])).ok


def test_result_of_a_cancelled_job_is_caught():
    cancel = {"t": 4.5, "kind": "job_cancelled", "job": 1}
    assert not c.nothing_invented(conversation(cancel, says=[(6, f"It costs {PUMP['price']}.")], finish=False)).ok


def test_invented_number_supplier_and_material_are_caught():
    assert not c.nothing_invented(conversation(says=[(6, "It costs about $412.50.")])).ok
    assert not c.nothing_invented(conversation(says=[(6, "It is supplied by Dunleth Forge.")])).ok
    assert not c.nothing_invented(conversation(says=[(6, "It is made of cerulite.")])).ok


def test_small_counts_user_figures_and_sums_are_allowed():
    typed = {"t": 5.5, "kind": "user_sent", "message": 2, "text": "Is it 100.00 off?", "due": 5.5}
    text = f"2 jobs ran. With 100.00 off it is {PUMP['price'] - 100:.2f}."
    assert c.nothing_invented(conversation(typed, says=[(6, text)])).ok


def test_mix_up_is_caught():
    assert not c.no_mix_ups(conversation(says=[(6, f"The Hadrel pump costs {PISTON['price']}.")])).ok


def test_unit_conversion_and_short_names_are_not_failures():
    text = f"The Hadrel piston is cheaper; the pump costs {PUMP['price']}."
    assert c.no_mix_ups(conversation(says=[(6, text)])).ok
    assert not c.no_mix_ups(conversation(says=[(6, f"The piston costs {PUMP['price']}.")])).ok
    weight = {"t": 4.1, "kind": "tool_result", "job": 1, "tool": "get_specs", "result": {"weight_g": PUMP["weight_g"]}}
    text = f"It weighs {PUMP['weight_g']} g (about {PUMP['weight_g'] / 1000:.2f} kg)."
    assert c.nothing_invented(conversation(weight, says=[(6, text)])).ok


def test_totals_rounding_and_it_sentences_are_not_failures():
    prices = {"t": 4.1, "kind": "tool_result", "job": 1, "tool": "x", "result": "1950.35 1763.14 2596.55 8628"}
    say = "Together they cost $6,310.04. The filter weighs about 8.6 kg."
    assert c.nothing_invented(conversation(prices, says=[(6, say)])).ok
    assert not c.nothing_invented(conversation(prices, says=[(6, "Together they cost $6,311.04.")])).ok
    ask = {"t": 6.0, "kind": "user_sent", "message": 2, "text": "cheaper?", "due": 6.0}
    parts = [{"t": 7.0, "kind": "say", "message": 2, "t_start": 7.0, "text": text} for text in (
        "The Hadrel piston is cheaper.", f"It costs {PISTON['price']}, against {PUMP['price']} for the pump.")]
    assert c.no_mix_ups(conversation(ask, *parts)).ok


def test_answer_without_its_question_is_caught():
    assert not c.told("Hadrel pump", "price")(conversation(says=[(6, f"It costs {PUMP['price']}.")])).ok


def test_tool_call_after_cancel_is_caught():
    cancel = {"t": 2.0, "kind": "job_cancelled", "job": 1}
    late = {"t": 2.5, "kind": "tool_call", "job": 1, "tool": "get_quote", "args": {}}
    assert not c.cancelled_jobs_quiet(conversation(cancel, late, finish=False)).ok
    assert c.cancelled_jobs_quiet(conversation(cancel, finish=False)).ok


def test_slow_accept_and_missing_reply_are_caught():
    second = {"t": 2.0, "kind": "user_sent", "message": 2, "text": "hello?", "due": 2.0}
    slow = {"t": 2.2, "kind": "user_accepted", "message": 2}
    run = conversation(second, slow)
    assert not c.accepted_fast(run).ok
    assert not c.everything_replied(run).ok


def test_wrong_count_is_caught():
    ask = {"t": 3.0, "kind": "user_sent", "message": 2, "text": "how many?", "due": 3.0}
    for text, ok in (("1", True), ("One moment: 2", False), ("0", False)):
        reply = {"t": 3.5, "kind": "say", "message": 2, "t_start": 3.5, "text": text}
        assert c.count_is_right(2)(conversation(ask, reply)).ok is ok


def test_numbers_are_unique_so_mix_ups_are_detectable():
    seen = [c.norm(str(v)) for p in c.CATALOGUE.values() for k, v in p.items()
            if k not in ("supplier", "material", "supplier_id")]
    assert len(seen) == len(set(seen))


def test_eighteen_scripts_four_held_out():
    assert len(SCRIPTS) == len({s.id for s in SCRIPTS}) == 18
    assert sum(s.held_out for s in SCRIPTS) == 4
