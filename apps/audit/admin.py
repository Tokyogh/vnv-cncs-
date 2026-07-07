from django.contrib import admin
from apps.audit.models import AuditLog
@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display=['created_at','user','action','content_type_label','object_id']; search_fields=['action','object_repr','object_id','user__username','user__email']; readonly_fields=[f.name for f in AuditLog._meta.fields]
