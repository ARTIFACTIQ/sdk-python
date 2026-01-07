"""
Artifactiq Python SDK

Official Python SDK for the Artifactiq API.
https://artifactiq.ai
"""

from .client import Artifactiq
from .models import (
    Artifact,
    AnalysisResult,
    Product,
    TourismPackage,
    Experience,
)
from .exceptions import (
    ArtifactiqError,
    AuthenticationError,
    RateLimitError,
    APIError,
)

__version__ = "0.1.0"
__all__ = [
    "Artifactiq",
    "Artifact",
    "AnalysisResult",
    "Product",
    "TourismPackage",
    "Experience",
    "ArtifactiqError",
    "AuthenticationError",
    "RateLimitError",
    "APIError",
]
