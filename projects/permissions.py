from rest_framework import permissions


class IsProjectMember(permissions.BasePermission):
    """
    Доступ к проекту/задаче только у участников проекта или глобального админа.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True

        # obj — это Project или Task (у Task есть project)
        project = obj if hasattr(obj, 'owner') else obj.project
        return project.members.filter(user=request.user).exists()


class IsProjectOwnerOrAdmin(permissions.BasePermission):
    """
    Удалять/редактировать проект может:
    - глобальный админ
    - владелец проекта (owner)
    - админ проекта (ProjectMember с role='admin')
    """
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True

        project = obj if hasattr(obj, 'owner') else obj.project

        if project.owner == request.user:
            return True

        return project.members.filter(user=request.user, role='admin').exists()