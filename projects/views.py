from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import Project, ProjectMember
from .serializers import ProjectSerializer, ProjectCreateSerializer
from .permissions import IsProjectMember, IsProjectOwnerOrAdmin


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ('update', 'partial_update', 'destroy'):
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