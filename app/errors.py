class NotFoundError(Exception):
    """Raised when a requested record does not exist. Mapped to 404 in REST,
    surfaced as a GraphQL error in the GraphQL layer."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message
