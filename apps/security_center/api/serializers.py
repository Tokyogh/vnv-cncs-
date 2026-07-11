import hashlib

from rest_framework import serializers

from apps.security_center.models import ActiveSession, SecurityPolicy


class SecurityPolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = SecurityPolicy
        fields = "__all__"
        read_only_fields = ["id", "created_at", "updated_at"]


class ActiveSessionSerializer(serializers.ModelSerializer):
    user_display = serializers.CharField(source="user.get_full_name", read_only=True)
    session_reference = serializers.SerializerMethodField()
    ip_reference = serializers.SerializerMethodField()

    class Meta:
        model = ActiveSession
        fields = [
            "id", "user", "user_display", "session_reference", "ip_reference", "user_agent",
            "created_at", "last_seen_at", "two_factor_verified_at", "revoked_at", "revoke_reason",
        ]
        read_only_fields = fields

    def get_session_reference(self, obj) -> str:
        return hashlib.sha256(obj.session_key.encode("utf-8")).hexdigest()[:12]

    def get_ip_reference(self, obj) -> str:
        return (obj.ip_hash or "")[:12]
