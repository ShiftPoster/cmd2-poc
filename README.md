# cmd2 POC

Proof of concept for cmd2 ideas.

## Console state manager

Context manager for the state of a `rich.console.Console` object. To help with use by a `cmd2.Cmd` class that has a console attribute.

The tests are scant at the moment, sorry about that.

### Usage

```shell
pip install -e .
python -m cmd2_poc
(Cmd) help
(Cmd) err
(Cmd) perr
(Cmd) print hello world
```

[example](docs/example.png)

### Testing

```shell
pytest tests\test_state.py
```
