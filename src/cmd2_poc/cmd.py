import sys
from typing import IO, Any

from cmd2 import Cmd
from cmd2.rich_utils import RichPrintKwargs, prepare_objects_for_rendering
from cmd2.styles import Cmd2Style
from rich.console import Console
from rich.highlighter import ReprHighlighter
from rich.style import StyleType
from rich.text import Text
from rich.traceback import Traceback

from cmd2_poc.console import state_exception, state_general


class MyCmd(Cmd):
    console: Console

    def __init__(self, *args, console: Console | None = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.console = console if console else Console(file=self.stdout)

    def print_to(
        self,
        file: IO[str],
        *objects: Any,
        sep: str = " ",
        end: str = "\n",
        style: StyleType | None = None,
        soft_wrap: bool = True,
        emoji: bool = False,
        markup: bool = False,
        highlight: bool = False,
        rich_print_kwargs: RichPrintKwargs | None = None,
        **kwargs: Any,  # noqa: ARG002
    ) -> None:
        prepared_objects = prepare_objects_for_rendering(*objects)

        try:
            with state_general(self.console, file):
                self.console.print(
                    *prepared_objects,
                    sep=sep,
                    end=end,
                    style=style,
                    soft_wrap=soft_wrap,
                    emoji=emoji,
                    markup=markup,
                    highlight=highlight,
                    **(
                        rich_print_kwargs if rich_print_kwargs is not None else {}
                    ),  # ??? why type error
                )
        except BrokenPipeError:
            if self.broken_pipe_warning and file != sys.stderr:
                with state_general(self.console, file):
                    self.console.print(self.broken_pipe_warning)

    def pexcept(
        self,
        exception: BaseException,
        **kwargs: Any,  # noqa: ARG002
    ) -> None:

        # Only print a traceback if we're in debug mode and one exists.
        if self.debug and sys.exc_info() != (None, None, None):
            traceback = Traceback(
                width=None,  # Use all available width
                code_width=None,  # Use all available width
                show_locals=True,
                max_frames=0,  # 0 means full traceback.
                word_wrap=True,  # Wrap long lines of code instead of truncate
            )
            with state_exception(self.console):
                self.console.print(traceback)
                self.console.print()
            return

        # Print the exception in the same style Rich uses after a traceback.
        exception_str = str(exception)

        if exception_str:
            highlighter = ReprHighlighter()

            final_msg = Text.assemble(
                (f"{type(exception).__name__}: ", "traceback.exc_type"),
                highlighter(exception_str),
            )
        else:
            final_msg = Text(f"{type(exception).__name__}", style="traceback.exc_type")

        # If not in debug mode and the 'debug' setting is available,
        # inform the user how to enable full tracebacks.
        if not self.debug and "debug" in self.settables:
            help_msg = Text.assemble(
                "\n\n",
                (
                    "To enable full traceback, run the following command: ",
                    Cmd2Style.WARNING,
                ),
                ("set debug true", Cmd2Style.COMMAND_LINE),
            )
            final_msg.append(help_msg)

        with state_exception(self.console):
            self.console.print(final_msg)
            self.console.print()

    def do_print(self, string: str):
        self.poutput(string)
        self.pfeedback(string)
        self.perror(string)
        self.pwarning(string)

    def do_err(self, *args, **kwargs):
        raise Exception("You have successfully raised an error!")

    def do_perr(self, *args, **kwargs):
        raise BrokenPipeError("Pipe is broken!")
