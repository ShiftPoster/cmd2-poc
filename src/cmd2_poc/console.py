import sys
from contextlib import contextmanager
from typing import IO, Iterator

from cmd2.rich_utils import APP_THEME
from rich.console import Console, ThemeContext
from rich.highlighter import ReprHighlighter
from rich.style import StyleType
from rich.text import Text
from rich.traceback import Traceback

_DISALLOWED_ATTRIBUTES = {
    "force_terminal": "Passing 'force_terminal' is not allowed. Its behavior is controlled by the 'ALLOW_STYLE' setting.",
    "force_interactive": "Passing 'force_interactive' is not allowed. Its behavior is controlled by the 'ALLOW_STYLE' setting.",
    "theme": "Passing 'theme' is not allowed. Its behavior is controlled by the global APP_THEME and set_theme().",
}


def _on_broken_pipe(self: Console) -> None:
    """Override which raises BrokenPipeError instead of SystemExit."""
    # NOTE: The obvious downside to not subclassing Console
    self.quiet = True
    raise


@contextmanager
def state_base(console: Console, **attrs) -> Iterator[ThemeContext]:
    backup = {}
    attrs.setdefault("on_broken_pipe", _on_broken_pipe)

    # These aren't allowed 🙅‍♂️
    # FIXME: these go to private attributes from __init__
    for attr, error in _DISALLOWED_ATTRIBUTES.items():
        if attr in attrs:
            # Naughty! 😒
            raise TypeError(error)

    # Make sure they didnt update something under my 👃
    missing = tuple(_ for _ in attrs if not hasattr(console, _))
    if missing:
        raise AttributeError(f"Console object missing these attributes: {missing}")

    for key, value in attrs.items():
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


@contextmanager
def state_general(
    console: Console, file: IO[str] = sys.stdout
) -> Iterator[ThemeContext]:
    with state_base(
        console,
        soft_wrap=True,
        _markup=False,
        _emoji=False,
        _highlight=False,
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
        _markup=False,
        _emoji=False,
        _highlight=False,
        file=file,
    ) as _:
        yield _
