from .models import AuditLog


class AuditLogService:

    @staticmethod
    def record(
        *,
        action,
        target_model,
        object_id,
        actor=None,
        description="",
        metadata=None,
        request=None,
    ):
        ip_address = None
        user_agent = ""

        if request is not None:
            # REMOTE_ADDR ব্যবহার করছি; X-Forwarded-For সরাসরি বিশ্বাস করছি না।
            ip_address = request.META.get("REMOTE_ADDR")
            user_agent = request.META.get("HTTP_USER_AGENT", "")

        return AuditLog.objects.create(
            actor=actor,
            action=action,
            target_model=target_model,
            object_id=str(object_id),
            description=description,
            metadata=metadata or {},
            ip_address=ip_address,
            user_agent=user_agent[:500],
        )