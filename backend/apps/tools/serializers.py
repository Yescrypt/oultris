from rest_framework import serializers

from .models import Tool, ToolCategory


class ToolCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ToolCategory
        fields = ('id', 'name', 'slug', 'icon')


class ToolListSerializer(serializers.ModelSerializer):
    category = ToolCategorySerializer(read_only=True)

    class Meta:
        model = Tool
        fields = ('id', 'title', 'slug', 'short_description', 'category', 'image', 'created_at')


class ToolDetailSerializer(ToolListSerializer):
    class Meta(ToolListSerializer.Meta):
        fields = ToolListSerializer.Meta.fields + ('description', 'install_command', 'usage_example', 'updated_at')
