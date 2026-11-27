from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ["id", "email", "username", "password"]
        extra_kwargs = {
            "email": {"required": True},
            "username": {"required": False},
        }

    def create(self, validated_data):
        username = validated_data.get("username") or validated_data["email"]
        return User.objects.create_user(
            username=username,
            email=validated_data["email"],
            password=validated_data["password"],
        )