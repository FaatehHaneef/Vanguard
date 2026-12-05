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
