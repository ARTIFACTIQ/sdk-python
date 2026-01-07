"""
Artifactiq Python SDK - Client

Main client for interacting with the Artifactiq API.
"""

from typing import Optional, Union
from pathlib import Path
import httpx

from .models import AnalysisResult, Artifact
from .exceptions import ArtifactiqError, AuthenticationError, RateLimitError, APIError


class Artifactiq:
    """
    Artifactiq API client.

    Usage:
        client = Artifactiq(api_key="your_api_key")
        result = client.analyze("image.jpg")

        for artifact in result.artifacts:
            print(f"Found: {artifact.label}")
            products = artifact.get_products()
    """

    DEFAULT_BASE_URL = "https://api.artifactiq.ai/v1"

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        timeout: float = 30.0,
    ):
        """
        Initialize Artifactiq client.

        Args:
            api_key: Your Artifactiq API key
            base_url: Optional custom API base URL
            timeout: Request timeout in seconds
        """
        self.api_key = api_key
        self.base_url = base_url or self.DEFAULT_BASE_URL
        self.timeout = timeout
        self._client = httpx.Client(
            base_url=self.base_url,
            timeout=timeout,
            headers={
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "artifactiq-python/0.1.0",
            }
        )

    def analyze(
        self,
        source: Union[str, Path, bytes],
        *,
        detect_objects: bool = True,
        detect_locations: bool = True,
        generate_merchandise: bool = True,
        generate_tourism: bool = True,
        min_confidence: float = 0.5,
    ) -> AnalysisResult:
        """
        Analyze an image or video.

        Args:
            source: Image/video path, URL, or bytes
            detect_objects: Enable object detection
            detect_locations: Enable location recognition
            generate_merchandise: Generate product matches
            generate_tourism: Generate tourism packages
            min_confidence: Minimum detection confidence

        Returns:
            AnalysisResult with detected artifacts and monetization links
        """
        # Prepare the request
        if isinstance(source, (str, Path)):
            source_path = Path(source)
            if source_path.exists():
                # Local file
                files = {"file": open(source_path, "rb")}
                data = None
            else:
                # URL
                files = None
                data = {"url": str(source)}
        elif isinstance(source, bytes):
            files = {"file": source}
            data = None
        else:
            raise ValueError(f"Invalid source type: {type(source)}")

        params = {
            "detect_objects": detect_objects,
            "detect_locations": detect_locations,
            "generate_merchandise": generate_merchandise,
            "generate_tourism": generate_tourism,
            "min_confidence": min_confidence,
        }

        response = self._request("POST", "/analyze", files=files, data=data, params=params)
        return AnalysisResult.from_dict(response, client=self)

    def get_artifact(self, artifact_id: str) -> Artifact:
        """Get details for a specific artifact."""
        response = self._request("GET", f"/artifacts/{artifact_id}")
        return Artifact.from_dict(response, client=self)

    def get_products(
        self,
        artifact_id: str,
        *,
        limit: int = 10,
        min_similarity: float = 0.5,
    ):
        """Get product matches for an artifact."""
        response = self._request(
            "GET",
            f"/artifacts/{artifact_id}/merchandise",
            params={"limit": limit, "min_similarity": min_similarity}
        )
        return response.get("products", [])

    def get_tourism_packages(
        self,
        artifact_id: str,
        *,
        radius_km: float = 10.0,
    ):
        """Get tourism packages for a location artifact."""
        response = self._request(
            "GET",
            f"/artifacts/{artifact_id}/tourism",
            params={"radius_km": radius_km}
        )
        return response.get("packages", [])

    def _request(self, method: str, path: str, **kwargs):
        """Make an API request."""
        try:
            response = self._client.request(method, path, **kwargs)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                raise AuthenticationError("Invalid API key")
            elif e.response.status_code == 429:
                raise RateLimitError("Rate limit exceeded")
            else:
                raise APIError(f"API error: {e.response.text}")
        except Exception as e:
            raise ArtifactiqError(f"Request failed: {e}")

    def close(self):
        """Close the client."""
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
