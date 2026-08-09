from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from users.models import User
from tasks.tasks import send_task_notification
from projects.models import ProjectMember
from .models import Task, Comment
from .serializers import TaskSerializer, TaskCreateSerializer, CommentSerializer
from projects.permissions import IsProjectMember, IsProjectOwnerOrAdmin


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsProjectMember]

    ALLOWED_TRANSITIONS = {
        'new': ['in_progress'],
        'in_progress': ['review', 'new'],
        'review': ['done', 'in_progress'],
        'done': [],
    }

    def get_permissions(self):
        if self.action in ('update', 'partial_update', 'destroy'):
            return [permissions.IsAuthenticated(), IsProjectOwnerOrAdmin()]
        return [permissions.IsAuthenticated(), IsProjectMember()]

    def get_queryset(self):
        queryset = Task.objects.select_related('project', 'assignee')

        if self.request.user.role != 'admin':
            queryset = queryset.filter(
                project__members__user=self.request.user
            )

        project_id = self.request.query_params.get('project_id')
        status_filter = self.request.query_params.get('status')
        priority_filter = self.request.query_params.get('priority')
        assignee_id = self.request.query_params.get('assignee')

        if project_id:
            queryset = queryset.filter(project_id=project_id)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if priority_filter:
            queryset = queryset.filter(priority=priority_filter)
        if assignee_id:
            queryset = queryset.filter(assignee_id=assignee_id)

        return queryset.distinct()

    def get_serializer_class(self):
        if self.action == 'create':
            return TaskCreateSerializer
        return TaskSerializer

    def perform_create(self, serializer):
        serializer.save()

    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        task = self.get_object()
        user_id = request.data.get('user_id')

        if not user_id:
            return Response(
                {'detail': 'Укажите user_id'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = get_object_or_404(User, id=user_id)

        if not ProjectMember.objects.filter(
            project=task.project,
            user=user
        ).exists():
            return Response(
                {'detail': 'Пользователь не является участником проекта'},
                status=status.HTTP_400_BAD_REQUEST
            )

        task.assignee = user
        task.save()
        send_task_notification.delay(
            user_email=user.email,
            task_title=task.title,
            action='вы назначены исполнителем'
        )
        serializer = TaskSerializer(task)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def change_status(self, request, pk=None):
        task = self.get_object()
        new_status = request.data.get('status')

        if not new_status:
            return Response(
                {'detail': 'Укажите status'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_status not in dict(Task.Status.choices):
            return Response(
                {'detail': f'Неверный статус. Доступны: {", ".join(dict(Task.Status.choices).keys())}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        allowed = self.ALLOWED_TRANSITIONS.get(task.status, [])
        if new_status not in allowed:
            return Response(
                {
                    'detail': f'Нельзя перевести задачу из "{task.get_status_display()}" в "{dict(Task.Status.choices)[new_status]}"',
                    'allowed_transitions': allowed
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        task.status = new_status
        task.save()
        serializer = TaskSerializer(task)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def my(self, request):
        queryset = self.get_queryset().filter(assignee=request.user)

        status_filter = request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = TaskSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = TaskSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def comments(self, request, pk=None):
        """Список комментариев задачи"""
        task = self.get_object()
        task_comments = task.comments.select_related('author').all()
        serializer = CommentSerializer(task_comments, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def add_comment(self, request, pk=None):
        """Добавить комментарий к задаче"""
        task = self.get_object()
        text = request.data.get('text')

        if not text:
            return Response(
                {'detail': 'Укажите текст комментария'},
                status=status.HTTP_400_BAD_REQUEST
            )

        comment = Comment.objects.create(
            task=task,
            author=request.user,
            text=text
        )
        serializer = CommentSerializer(comment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)