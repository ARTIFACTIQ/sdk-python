"""
Artifactiq Python SDK - Exceptions
"""


class ArtifactiqError(Exception):
    """Base exception for Artifactiq SDK."""
    pass


class AuthenticationError(ArtifactiqError):
    """Raised when authentication fails."""
    pass


class RateLimitError(ArtifactiqError):
    """Raised when rate limit is exceeded."""
    pass


class APIError(ArtifactiqError):
    """Raised when API returns an error."""
    pass
