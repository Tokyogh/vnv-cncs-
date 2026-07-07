from apps.audit.models import AuditLog
def audit_log(*, user=None, action, target=None, before=None, after=None, metadata=None):
    label = oid = rep = ''
    if target is not None:
        label=f'{target._meta.app_label}.{target._meta.model_name}'; oid=str(target.pk or ''); rep=str(target)
    return AuditLog.objects.create(user=user if getattr(user,'is_authenticated',False) else None, action=action, object_repr=rep, content_type_label=label, object_id=oid, before=before or {}, after=after or {}, metadata=metadata or {})
