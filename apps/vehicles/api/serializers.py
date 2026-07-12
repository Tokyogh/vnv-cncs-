from rest_framework import serializers
from apps.vehicles.models import Vehicle, VehicleMedia, VehiclePartSpecification


class VehicleMediaSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = VehicleMedia
        fields = ["id", "media_type", "title", "alt_text", "order", "file_url"]

    def get_file_url(self, obj) -> str | None:
        return obj.resource.file.url if obj.resource.file else None


class VehiclePartSpecificationSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = VehiclePartSpecification
        fields = [
            "id",
            "part_code",
            "title",
            "summary",
            "description",
            "specs",
            "hotspot_label",
            "hotspot_x",
            "hotspot_y",
            "hotspot_z",
            "order",
            "image_url",
        ]

    def get_image_url(self, obj) -> str | None:
        return obj.image.file.url if obj.image and obj.image.file else None


class VehicleSerializer(serializers.ModelSerializer):
    brand_name = serializers.CharField(source="brand.name", read_only=True)
    model_name = serializers.CharField(source="model.name", read_only=True)
    media = VehicleMediaSerializer(many=True, read_only=True)
    part_specs = VehiclePartSpecificationSerializer(many=True, read_only=True)

    class Meta:
        model = Vehicle
        fields = [
            "id",
            "brand",
            "brand_name",
            "model",
            "model_name",
            "branch",
            "year",
            "version",
            "internal_code",
            "vin",
            "plate",
            "color",
            "mileage",
            "price",
            "status",
            "short_description",
            "description",
            "public_slug",
            "is_featured",
            "media",
            "part_specs",
        ]
