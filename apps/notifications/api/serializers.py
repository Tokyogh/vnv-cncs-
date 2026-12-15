"""ES: Este módulo serializa y valida contratos de API para el dominio de notificaciones.

EN: This module serializes and validates API contracts for the notifications domain.

Contexto existente / Existing context:
REST serializers and API validation for the notifications domain.
"""

from rest_framework import serializers

from apps.notifications.models import NotificationMessage, NotificationRecipient, NotificationTemplate


class NotificationTemplateSerializer(serializers.ModelSerializer):
    created_by_name = serializers.SerializerMethodField()

    class Meta:
        model = NotificationTemplate
        fields = ["id", "name", "template_type", "subject", "body", "is_active", "created_by", "created_by_name", "created_at", "updated_at"]
        read_only_fields = ["created_by"]

    def get_created_by_name(self, obj) -> str:
        if not obj.created_by_id or obj.created_by is None:
            return ""
        return obj.created_by.get_full_name() or obj.created_by.username or obj.created_by.email or ""


class NotificationRecipientSerializer(serializers.ModelSerializer):
    user_name = serializers.SerializerMethodField()
    customer_name = serializers.SerializerMethodField()

    class Meta:
        model = NotificationRecipient
        fields = ["id", "notification", "recipient_type", "user", "user_name", "customer", "customer_name", "display_name_snapshot", "email_snapshot", "status", "read_at", "archived_at", "created_at", "updated_at"]
        read_only_fields = ["read_at", "archived_at"]

    def get_user_name(self, obj) -> str:
        if not obj.user_id or obj.user is None:
            return ""
        return obj.user.get_full_name() or obj.user.username or obj.user.email or ""

    def get_customer_name(self, obj) -> str:
        return obj.customer.display_name if obj.customer_id and obj.customer is not None else ""


class NotificationMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source="sender_display_name", read_only=True)
    branch_name = serializers.SerializerMethodField()
    customer_name = serializers.SerializerMethodField()
    vehicle_label = serializers.SerializerMethodField()
    sale_number = serializers.SerializerMethodField()
    recipient_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = NotificationMessage
        fields = [
            "id", "title", "body", "message_type", "priority", "status", "sender", "sender_name", "template", "branch", "branch_name", "related_customer", "customer_name", "related_vehicle", "vehicle_label", "related_sale", "sale_number", "related_document", "sent_at", "recipient_count", "created_by", "created_at", "updated_at",
        ]
        read_only_fields = ["sender", "created_by", "sent_at"]

    def get_vehicle_label(self, obj) -> str:
        return str(obj.related_vehicle) if obj.related_vehicle else ""

    def get_branch_name(self, obj) -> str:
        return obj.branch.name if obj.branch_id and obj.branch is not None else ""

    def get_customer_name(self, obj) -> str:
        return obj.related_customer.display_name if obj.related_customer_id and obj.related_customer is not None else ""

    def get_sale_number(self, obj) -> str:
        return obj.related_sale.number if obj.related_sale_id and obj.related_sale is not None else ""
