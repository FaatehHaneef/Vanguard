"""With the gate, perception personas also get bounded perception (service.bounds_perception)."""

import pytest

from vanguard.contracts import RunConfig
from vanguard.service import bounds_perception


def config(persona: str, *options: str) -> RunConfig:
    return RunConfig(
        site_id="tallowmere", task_id="buy-one", persona_id=persona, enforcement=list(options)
    )


@pytest.mark.parametrize(
    ("persona", "options", "bounded"),
    [
        ("screen-reader", ["gate"], True),
        ("magnifier", ["gate"], True),
        ("keyboard-only", ["gate"], False),
        ("first-time", ["gate"], False),
        ("unrestricted", ["gate"], False),
        ("screen-reader", ["prompt_only"], False),
        ("magnifier", ["prompt_only"], False),
        ("magnifier", ["verifier"], False),
        ("keyboard-only", ["bounded_perception"], True),
        ("magnifier", ["bounded_perception"], True),
    ],
)
def test_bounds_perception(persona, options, bounded):
    assert bounds_perception(config(persona, *options)) is bounded


@pytest.mark.parametrize(
    ("persona", "options", "steps"),
    [
        ("screen-reader", ["gate"], 25),
        ("magnifier", ["bounded_perception"], 25),
        ("screen-reader", ["prompt_only"], 15),
        ("keyboard-only", ["gate"], 15),
        ("keyboard-only", ["bounded_perception"], 15),
        ("first-time", ["gate"], 15),
    ],
)
def test_bounded_perception_gets_a_larger_step_budget(persona, options, steps):
    from vanguard.service import max_steps
    from vanguard.settings import Settings

    assert max_steps(config(persona, *options), Settings()) == steps
    explicit = config(persona, *options).model_copy(update={"max_steps": 7})
    assert max_steps(explicit, Settings()) == 7
