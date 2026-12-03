import pytest

from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    """Return a reusable Django REST Framework API client."""
    return APIClient()
