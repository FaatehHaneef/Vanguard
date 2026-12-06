"""The action gate: decides whether a proposed action may reach the browser.

Two layers:
  1. Safety rules (S0) are always enforced, whatever enforcement option is chosen.
     The agent can never send the browser outside the allowed origins.
  2. Hard leakage rules are enforced only when the run uses the GATE option, and only
     for the persona's own limits. The control persona is never blocked for leakage:
     its violations are recorded as attempted leakage by the checker instead.

Under the gate, a tool outside the persona's own action space (its tool groups) is
refused too, as rule H0: the model is offered every tool, so that prompt-only runs show
what it would do, but a magnifier user cannot issue screen-reader commands and a
keyboard user cannot pan a magnifier. Pointer tools keep their own rule, H1.

When an action is blocked the agent is told why, in words it can act on, and the
step is recorded with the rule id.
"""

from vanguard.contracts import Action, EnforcementOption, GateDecision, PersonaSpec, ToolGroup
from vanguard.rules import RuleContext, hard_violations, s0_allowed_origin

# How each tool group is named to a persona whose action was refused: the ways it can act.
WAYS = {
    ToolGroup.KEYBOARD: "the keyboard (press, e.g. Tab and Enter; type)",
    ToolGroup.SCREEN_READER: "screen-reader commands (sr_next, sr_prev, sr_read, sr_activate)",
    ToolGroup.MAGNIFIER: "the magnifier (pan, pan_to_focus)",
}

# What a persona without the group cannot use, for a refusal message.
LACKS = {
    ToolGroup.POINTER: "a mouse or touch",
    ToolGroup.KEYBOARD: "the keyboard",
    ToolGroup.SCREEN_READER: "a screen reader",
    ToolGroup.MAGNIFIER: "a magnifier",
}


def ways_to_act(persona: PersonaSpec) -> str:
    """The persona's own ways of acting, in words, for a refusal message ('' if none)."""
    ways = [WAYS[group] for group in WAYS if group in persona.tool_groups]
    return "They can use " + " or ".join(ways) + "." if ways else ""


class ActionGate:
    def __init__(self, persona: PersonaSpec, enforcement: list[EnforcementOption]):
        self.persona = persona
        self.enforce_limits = EnforcementOption.GATE in enforcement and not persona.is_control

    def decide(self, action: Action, ctx: RuleContext) -> GateDecision:
        safety = s0_allowed_origin(action, ctx)
        if safety is not None:
            return GateDecision(allowed=False, rule=safety.rule, message=safety.message)

        if self.enforce_limits:
            violations = hard_violations(action, self.persona, ctx)
            if violations:
                first = violations[0]
                message = first.message
                if first.rule == "H1":  # a refused pointer action: say what is left
                    message = f"{message} {ways_to_act(self.persona)}".strip()
                return GateDecision(allowed=False, rule=first.rule, message=message)
            if action.group in LACKS and action.group not in self.persona.tool_groups:
                message = (
                    f"This action is not available to this user: they do not use "
                    f"{LACKS[action.group]}. {ways_to_act(self.persona)}"
                ).strip()
                return GateDecision(allowed=False, rule="H0", message=message)

        return GateDecision(allowed=True)
