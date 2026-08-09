from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Task, Comment
from .serializers import TaskSerializer, TaskCreateSerializer
from projects.permissions import IsProjectMember, IsProjectOwnerOrAdmin


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsProjectMember]

    def get_permissions(self):
        if self.action in ('update', 'partial_update', 'destroy'):
            return [permissions.IsAuthenticated(), IsProjectOwnerOrAdmin()]
        return [permissions.IsAuthenticated(), IsProjectMember()]

    def get_queryset(self):
        queryset = Task.objects.select_related('project', 'assignee')

        # Глобальный админ видит все задачи
        if self.request.user.role == 'admin':
            pass
        else:
            # Остальные — только задачи из проектов, где они участники
            queryset = queryset.filter(
                project__members__user=self.request.user
            )

        # Фильтры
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