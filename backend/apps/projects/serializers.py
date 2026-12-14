from rest_framework import serializers

from .models import Project, Category


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name', 'slug')


class ProjectListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Project
        fields = ('id', 'title', 'slug', 'short_description', 'category', 'image', 'created_at', 'github_url', 'demo_url')


class ProjectDetailSerializer(ProjectListSerializer):
    class Meta(ProjectListSerializer.Meta):
        fields = ProjectListSerializer.Meta.fields + ('description', 'install_command', 'usage', 'updated_at')
