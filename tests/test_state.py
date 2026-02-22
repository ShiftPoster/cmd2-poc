from rich.console import Console

from cmd2_poc.console import state_general


def test_backup() -> None:
    console = Console()
    before = dict(vars(console))
    before_on_broken_pipe = console.on_broken_pipe
    with state_general(console):
        print(console.on_broken_pipe)
    assert before_on_broken_pipe == console.on_broken_pipe
    assert before == vars(console)
