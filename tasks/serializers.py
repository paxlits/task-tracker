from rest_framework import serializers
from .models import Task, Comment


class CommentSerializer(serializers.ModelSerializer):
    author_username = serializers.CharField(source='author.username', read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'task', 'author', 'author_username', 'text', 'created_at')
        read_only_fields = ('id', 'author', 'created_at')


class TaskSerializer(serializers.ModelSerializer):
    project_name = serializers.CharField(source='project.name', read_only=True)
    assignee_username = serializers.CharField(source='assignee.username', read_only=True)
    comments_count = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = (
            'id', 'title', 'description', 'project', 'project_name',
            'assignee', 'assignee_username', 'status', 'priority',
            'comments_count', 'created_at', 'updated_at', 'deadline'
        )
        read_only_fields = ('id', 'created_at', 'updated_at')

    def get_comments_count(self, obj):
        return obj.comments.count()


class TaskCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ('title', 'description', 'project', 'priority', 'deadline')

    def validate_project(self, value):
        user = self.context['request'].user
        if user.role != 'admin' and not value.members.filter(user=user).exists():
            raise serializers.ValidationError('Вы не участник этого проекта')
        return value