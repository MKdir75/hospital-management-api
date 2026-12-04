from django.db import DatabaseError, connection
from django.http import JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def health_check(request):
    """
    Check application and database availability.
    """

    try:
        connection.ensure_connection()

        return JsonResponse(
            {
                "status": "healthy",
                "database": "available",
            },
            status=200,
        )

    except DatabaseError:
        return JsonResponse(
            {
                "status": "unhealthy",
                "database": "unavailable",
            },
            status=503,
        )