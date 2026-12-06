"""Starting runs: wires the catalog, provider, executor, gate and store together.

For A3, runs execute in the API process as background tasks. The worker service in
Docker Compose takes this over when runs move to a queue.
"""

from vanguard import catalog, origins
from vanguard.agent import run_once
from vanguard.contracts import (
    EnforcementOption,
    PerceptionMode,
    PersonaStatus,
    RunConfig,
    RunSummary,
)
from vanguard.executor import Executor, FakeExecutor
from vanguard.providers import make_run_provider
from vanguard.settings import Settings
from vanguard.store import RunStore


class RunRejected(ValueError):
    pass


# Preview personas: nothing is enforced on their actions or checked, but their
# perception can be bounded (option 3).
PREVIEW_OPTIONS = {EnforcementOption.PROMPT_ONLY, EnforcementOption.BOUNDED_PERCEPTION}


def bounds_perception(config: RunConfig) -> bool:
    """Whether the run's observations are bounded to what the persona's user perceives.

    Always with bounded perception (option 3). With the gate too, for personas whose limit
    is a perception limit (the screen-reader and magnifier users): the gate enforces
    actions, and for them bounded perception is what enforces the limit itself, so a
    gated run would otherwise leave their main limit unenforced."""
    if EnforcementOption.BOUNDED_PERCEPTION in config.enforcement:
        return True
    if EnforcementOption.GATE not in config.enforcement:
        return False
    perception = catalog.persona(config.persona_id).perception
    return perception in (PerceptionMode.ACCESSIBILITY_TREE, PerceptionMode.MAGNIFIED)


def max_steps(config: RunConfig, settings: Settings) -> int:
    """The run's step limit: its own, else the larger budget when perception is bounded to
    a screen-reader or magnifier user's, else the default."""
    if config.max_steps:
        return config.max_steps
    if bounds_perception(config) and catalog.persona(config.persona_id).perception in (
        PerceptionMode.ACCESSIBILITY_TREE,
        PerceptionMode.MAGNIFIED,
    ):
        return settings.max_steps_bounded_perception
    return settings.max_steps_per_run


def make_executor(
    settings: Settings, config: RunConfig | None = None, run_id: str | None = None
) -> Executor:
    if settings.executor == "fake":
        return FakeExecutor()
    if settings.executor == "playwright":
        from vanguard import live
        from vanguard.executor.playwright import PlaywrightExecutor  # added with the worker

        return PlaywrightExecutor(
            settings,
            live_path=live.frame_path(settings, run_id) if run_id and settings.live_view else None,
            conditions=config.conditions if config else None,
            bounded_perception=bool(config and bounds_perception(config)),
        )
    raise RunRejected(f"Unknown executor {settings.executor!r}")


def validate(config: RunConfig, settings: Settings) -> None:
    persona = catalog.persona(config.persona_id)
    task = catalog.task(config.task_id)
    if task.site_id != config.site_id:
        raise RunRejected(f"Task {task.id} does not belong to site {config.site_id}")
    catalog.site(config.site_id)
    if persona.status is PersonaStatus.PREVIEW and not set(config.enforcement) <= PREVIEW_OPTIONS:
        raise RunRejected(
            f"{persona.name} is a preview persona: only prompt_only and bounded_perception"
            " runs are available"
        )
    if config.provider not in settings.enabled_providers:
        raise RunRejected(f"Provider {config.provider!r} is not enabled here")


def prompt_versions() -> dict[str, str]:
    """The versions of every prompt a run can use, recorded with the run."""
    from vanguard import explain, verifier
    from vanguard.agent import PROMPT_VERSION

    return {
        "agent": PROMPT_VERSION,
        "verifier": verifier.PROMPT_VERSION,
        "explanation": explain.PROMPT_VERSION,
    }


def complete(config: RunConfig, settings: Settings) -> RunConfig:
    """Fill the settings a run records about itself: actions per call and the prompt
    versions, so every result can be traced to the exact prompts that produced it."""
    update: dict = {}
    if config.actions_per_call is None:
        update["actions_per_call"] = settings.actions_per_call
    if config.prompt_versions is None:
        update["prompt_versions"] = prompt_versions()
    return config.model_copy(update=update) if update else config


def create(config: RunConfig, settings: Settings, store: RunStore) -> RunSummary:
    """Validate and store a run. Use the returned summary's config to execute it."""
    validate(config, settings)
    return store.create_run(complete(config, settings))


async def execute(
    run_id: str, config: RunConfig, settings: Settings, store: RunStore
) -> RunSummary:
    from vanguard import live

    config = complete(config, settings)
    site = catalog.site(config.site_id)
    provider = make_run_provider(config.provider, settings)
    # Why a model call is slow (busy model, fallback, rate limit), for the run page.
    status = live.status_path(settings, run_id)
    provider.report = lambda message, until=None: live.write_status(status, message, until)
    try:
        return await run_once(
            run_id,
            config,
            catalog.persona(config.persona_id),
            site,
            catalog.task(config.task_id),
            provider,
            make_executor(settings, config, run_id),
            store,
            allowed_origins=origins.allowed_origins(settings),
            max_steps=max_steps(config, settings),
            stuck_after=settings.stuck_after_steps,
            give_up_after_refusals=settings.give_up_after_refusals,
        )
    finally:
        live.write_status(status, None)
