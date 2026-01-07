"""
Artifactiq Python SDK - Models

Data models for API responses.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .client import Artifactiq


@dataclass
class BoundingBox:
    """Bounding box for artifact localization."""
    x: int
    y: int
    width: int
    height: int


@dataclass
class Product:
    """Matched product for an artifact."""
    id: str
    name: str
    brand: Optional[str] = None
    price: Optional[float] = None
    currency: str = "USD"
    image_url: Optional[str] = None
    affiliate_link: Optional[str] = None
    similarity_score: float = 0.0
    availability: str = "unknown"


@dataclass
class Experience:
    """Tourism experience."""
    id: str
    name: str
    type: str
    duration_minutes: int
    price: Optional[float] = None
    currency: str = "USD"
    booking_url: Optional[str] = None


@dataclass
class TourismPackage:
    """Generated tourism package."""
    id: str
    title: str
    description: Optional[str] = None
    location_name: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    duration_hours: float = 0.0
    experiences: List[Experience] = field(default_factory=list)
    price_min: Optional[float] = None
    price_max: Optional[float] = None
    currency: str = "USD"
    booking_url: Optional[str] = None


@dataclass
class Artifact:
    """Detected artifact in visual content."""
    id: str
    type: str
    label: str
    confidence: float
    interest_score: float
    bbox: Optional[BoundingBox] = None
    attributes: Dict[str, Any] = field(default_factory=dict)
    _client: Optional["Artifactiq"] = field(default=None, repr=False)

    def get_products(self, limit: int = 10, min_similarity: float = 0.5) -> List[Product]:
        """Get matching products for this artifact."""
        if not self._client:
            raise ValueError("Client not available")

        data = self._client.get_products(
            self.id,
            limit=limit,
            min_similarity=min_similarity
        )
        return [Product(**p) for p in data]

    def get_tourism_packages(self, radius_km: float = 10.0) -> List[TourismPackage]:
        """Get tourism packages for this artifact (if location-based)."""
        if not self._client:
            raise ValueError("Client not available")

        data = self._client.get_tourism_packages(self.id, radius_km=radius_km)
        return [TourismPackage(**p) for p in data]

    @classmethod
    def from_dict(cls, data: dict, client: Optional["Artifactiq"] = None) -> "Artifact":
        """Create Artifact from API response dict."""
        bbox = None
        if "bbox" in data:
            bbox = BoundingBox(**data["bbox"])

        return cls(
            id=data["id"],
            type=data["type"],
            label=data["label"],
            confidence=data["confidence"],
            interest_score=data.get("interest_score", 0.0),
            bbox=bbox,
            attributes=data.get("attributes", {}),
            _client=client,
        )


@dataclass
class AnalysisResult:
    """Result of analyzing an image or video."""
    media_id: str
    status: str
    artifacts: List[Artifact] = field(default_factory=list)
    location_name: Optional[str] = None
    caption: Optional[str] = None
    _client: Optional["Artifactiq"] = field(default=None, repr=False)

    @classmethod
    def from_dict(cls, data: dict, client: Optional["Artifactiq"] = None) -> "AnalysisResult":
        """Create AnalysisResult from API response dict."""
        artifacts = [
            Artifact.from_dict(a, client=client)
            for a in data.get("artifacts", [])
        ]

        return cls(
            media_id=data["media_id"],
            status=data["status"],
            artifacts=artifacts,
            location_name=data.get("location_name"),
            caption=data.get("caption"),
            _client=client,
        )
