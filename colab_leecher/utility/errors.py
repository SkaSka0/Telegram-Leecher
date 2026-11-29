# copyright 2024 © Xron Trix | https://github.com/Xrontrix10


class LinkError(Exception):
    """A single link failed; the rest of the batch can continue."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


class TaskAbort(Exception):
    """A task-wide failure; the whole task must stop."""
