import sys
from contextlib import contextmanager
from typing import IO, Any, Iterator
from enum import Enum

from cmd2.rich_utils import ALLOW_STYLE, APP_THEME, AllowStyle
from rich.console import Console, ThemeContext

_ATTRIBUTES = (
    "_force_terminal",
    "is_interactive",
    "_thread_locals",
    "soft_wrap",
    "_markup",
    "_emoji",
    "_highlight",
    "_file",
)


def _on_broken_pipe(self: Console) -> None:
    """Override which raises BrokenPipeError instead of SystemExit."""
    # NOTE: The obvious downside to not subclassing Console
    self.quiet = True
    raise


class _Methods(Enum):
    on_broken_pipe = _on_broken_pipe


def verify_updatable(console: Console | None = None):
    if console is None:
        console = Console()
    # Make sure they didnt update something under my 👃
    missing = tuple(_ for _ in _ATTRIBUTES if not hasattr(console, _))
    if missing:
        raise AttributeError(f"Console object missing these attributes: {missing}")


def get_udpate(
    file: IO[str],
    soft_wrap: bool = False,
    markup: bool = True,
    emoji: bool = True,
    highlight: bool = True,
) -> dict[str, Any]:
    force_terminal: bool | None = None
    force_interactive: bool | None = None
    if ALLOW_STYLE == AllowStyle.ALWAYS:
        force_terminal = True

        # Turn off interactive mode if dest is not actually a terminal which supports it
        tmp_console = Console(file=file)
        force_interactive = tmp_console.is_interactive
    elif ALLOW_STYLE == AllowStyle.NEVER:
        force_terminal = False
    update_console = Console(
        soft_wrap=soft_wrap,
        markup=markup,
        emoji=emoji,
        highlight=highlight,
        file=file,
        force_interactive=force_interactive,
        force_terminal=force_terminal,
    )
    verify_updatable(update_console)
    update = {}
    for attr in _ATTRIBUTES:
        update[attr] = getattr(update_console, attr)
    # 🙈⚠️ This will change the __dict__
    for method in _Methods:
        update[method.name] = method.value
    return update


@contextmanager
def state_base(
    console: Console,
    file: IO[str],
    soft_wrap: bool = False,
    markup: bool = True,
    emoji: bool = True,
    highlight: bool = True,
) -> Iterator[ThemeContext]:
    backup = {}
    to_pop = (_ for _ in _Methods if _.name not in console.__dict__)

    for key, value in get_udpate(
        file=file,
        soft_wrap=soft_wrap,
        markup=markup,
        emoji=emoji,
        highlight=highlight,
    ).items():
        # Create backup ➡️💾
        backup[key] = getattr(console, key)
        # Make adjustments 🔨
        setattr(console, key, value)

    # Print away 🖨️
    try:
        # NOTE: ⚠️ Never used Console.use_theme, so I'm not sure how well it works ⚠️
        with console.use_theme(APP_THEME) as theme_ctx:
            # NOTE: ❓ not really sure what would be best to yield here ❓
            yield theme_ctx
    finally:
        # Restore backup 💾➡️
        for key, value in backup.items():
            setattr(console, key, value)
        # Restore console.__dict__ 🙊
        for method in to_pop:
            console.__dict__.pop(method.name, None)


@contextmanager
def state_general(
    console: Console, file: IO[str] = sys.stdout
) -> Iterator[ThemeContext]:
    with state_base(
        console,
        soft_wrap=True,
        markup=False,
        emoji=False,
        highlight=False,
        file=file,
    ) as _:
        yield _


@contextmanager
def state_exception(
    console: Console, file: IO[str] = sys.stderr
) -> Iterator[ThemeContext]:
    with state_general(console, file=file) as _:
        yield _


@contextmanager
def state_argparser(console: Console, file: IO[str]) -> Iterator[ThemeContext]:
    """I am not sure if this one is feasible because i couldnt find references to `Cmd2RichArgparseConsole` in cmd2."""
    with state_base(
        console,
        markup=False,
        emoji=False,
        highlight=False,
        file=file,
    ) as _:
        yield _
