from rest_framework import serializers
from apps.accounts.models import Role, User, UserRole
class RoleSerializer(serializers.ModelSerializer):
    class Meta: model=Role; fields=['id','code','name','description','level','is_active']
class UserRoleSerializer(serializers.ModelSerializer):
    role=RoleSerializer(read_only=True)
    class Meta: model=UserRole; fields=['id','role','branch','is_active','starts_at','expires_at']
class UserSerializer(serializers.ModelSerializer):
    roles=serializers.SerializerMethodField()
    class Meta: model=User; fields=['id','username','email','first_name','last_name','phone','branch','is_active','roles']
    def get_roles(self, obj) -> list[dict]: return UserRoleSerializer(obj.user_roles.filter(is_active=True).select_related('role','branch'), many=True).data
