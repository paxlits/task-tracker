from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from users.models import User
from .models import Project, ProjectMember
from .serializers import ProjectSerializer, ProjectCreateSerializer, ProjectMemberSerializer
from .permissions import IsProjectMember, IsProjectOwnerOrAdmin


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ('update', 'partial_update', 'destroy',
                           'add_member', 'remove_member'):
            return [permissions.IsAuthenticated(), IsProjectOwnerOrAdmin()]
        return [permissions.IsAuthenticated(), IsProjectMember()]

    def get_queryset(self):
        if self.request.user.role == 'admin':
            return Project.objects.all()
        return Project.objects.filter(members__user=self.request.user).distinct()

    def get_serializer_class(self):
        if self.action == 'create':
            return ProjectCreateSerializer
        return ProjectSerializer

    def perform_create(self, serializer):
        project = serializer.save(owner=self.request.user)
        ProjectMember.objects.create(
            project=project,
            user=self.request.user,
            role=ProjectMember.Role.ADMIN,
        )

    @action(detail=True, methods=['get'])
    def members(self, request, pk=None):
        """Список участников проекта"""
        project = self.get_object()
        members = project.members.all()
        serializer = ProjectMemberSerializer(members, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def add_member(self, request, pk=None):
        """Добавить участника в проект"""
        project = self.get_object()
        user_id = request.data.get('user_id')
        role = request.data.get('role', 'member')

        if not user_id:
            return Response(
                {'detail': 'Укажите user_id'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = get_object_or_404(User, id=user_id)

        if ProjectMember.objects.filter(project=project, user=user).exists():
            return Response(
                {'detail': 'Пользователь уже в проекте'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if role not in dict(ProjectMember.Role.choices):
            return Response(
                {'detail': 'Неверная роль'},
                status=status.HTTP_400_BAD_REQUEST
            )

        membership = ProjectMember.objects.create(
            project=project,
            user=user,
            role=role
        )
        serializer = ProjectMemberSerializer(membership)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def remove_member(self, request, pk=None):
        """Удалить участника из проекта"""
        project = self.get_object()
        user_id = request.data.get('user_id')

        if not user_id:
            return Response(
                {'detail': 'Укажите user_id'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Нельзя удалить владельца проекта
        if project.owner_id == user_id:
            return Response(
                {'detail': 'Нельзя удалить владельца проекта'},
                status=status.HTTP_400_BAD_REQUEST
            )

        membership = get_object_or_404(
            ProjectMember,
            project=project,
            user_id=user_id
        )
        membership.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)