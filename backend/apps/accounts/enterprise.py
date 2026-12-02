from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import transaction
from django.db.models import Q
from rest_framework import serializers, generics
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from .models import AuditEvent
from .rbac import ROLES, roles, is_admin, EnterpriseAccess, ManageUsers
from .views import revoke
User = get_user_model()
class Page(PageNumberPagination):
    page_size = 20
class UserRow(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()
    def get_roles(self, obj): return roles(obj)
    class Meta:
        model = User
        fields = ('id','username','email','is_active','is_superuser','roles','date_joined')
class AuditRow(serializers.ModelSerializer):
    class Meta:
        model = AuditEvent
        fields = ('id','actor','target','action','detail','created_at')
class Change(serializers.Serializer):
    role = serializers.ChoiceField(choices=list(ROLES), required=False)
    is_active = serializers.BooleanField(required=False)
    def validate(self, attrs):
        if not attrs: raise serializers.ValidationError('Specify a change.')
        return attrs
class Access(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        return Response({'roles':roles(request.user),'enterprise':bool(EnterpriseAccess().has_permission(request,self)), 'manage_users':bool(ManageUsers().has_permission(request,self)), 'superuser':request.user.is_superuser})
class Dashboard(generics.GenericAPIView):
    permission_classes = [EnterpriseAccess]
    def get(self, request):
        data = {'roles':roles(request.user)}
        if is_admin(request.user):
            data.update(total_users=User.objects.count(),active_users=User.objects.filter(is_active=True).count(), inactive_users=User.objects.filter(is_active=False).count(), audit_events=AuditEvent.objects.count())
        return Response(data)
class Matrix(generics.GenericAPIView):
    permission_classes = [EnterpriseAccess]
    def get(self, request): return Response({'roles':ROLES,'note':'Super Admin group is distinct from Django superuser. Future module permissions are not active.'})
class Users(generics.ListAPIView):
    permission_classes = [ManageUsers]
    serializer_class = UserRow
    pagination_class = Page
    def get_queryset(self):
        qs = User.objects.prefetch_related('groups').order_by('id')
        q = self.request.query_params.get('q','')[:200]
        if q: qs=qs.filter(Q(username__icontains=q)|Q(email__icontains=q))
        role=self.request.query_params.get('role')
        if role in ROLES:
            qs=qs.filter(Q(groups__name=role)|Q(is_superuser=True)) if role=='Super Admin' else qs.filter(groups__name=role,is_superuser=False)
        active=self.request.query_params.get('active')
        if active in ('true','false'): qs=qs.filter(is_active=active=='true')
        return qs.distinct()
class UpdateUser(generics.GenericAPIView):
    permission_classes = [ManageUsers]
    serializer_class = Change
    @transaction.atomic
    def patch(self, request, pk):
        s=self.get_serializer(data=request.data); s.is_valid(raise_exception=True); d=s.validated_data
        # Serialize administrative mutations, then recheck actor authority.
        locked=list(User.objects.select_for_update().filter(pk__in=[request.user.pk,pk]).order_by('pk'))
        by_id={u.pk:u for u in locked}; actor=by_id.get(request.user.pk); target=by_id.get(pk)
        if not actor or not actor.is_active or not is_admin(actor): return Response({'detail':'Forbidden'},status=403)
        if not target: return Response({'detail':'Not found'},status=404)
        if target.pk==actor.pk or target.is_superuser or target.is_staff or (not actor.is_superuser and (is_admin(target) or target.user_permissions.exists() or target.groups.exclude(name__in=ROLES).exists() or d.get('role')=='Super Admin')):
            return Response({'detail':'Protected account or role'},status=403)
        before={'roles':roles(target),'is_active':target.is_active}
        if 'role' in d:
            target.groups.remove(*Group.objects.filter(name__in=ROLES)); target.groups.add(Group.objects.get(name=d['role']))
        if 'is_active' in d:
            target.is_active=d['is_active']; target.save(update_fields=['is_active'])
            if not target.is_active: revoke(target)
        AuditEvent.objects.create(actor=actor,target=target,action='user.update',detail={'before':before,'after':{'roles':roles(target),'is_active':target.is_active}})
        return Response(UserRow(target).data)
class Audit(generics.ListAPIView):
    permission_classes = [ManageUsers]
    serializer_class = AuditRow
    pagination_class = Page
    queryset = AuditEvent.objects.all()
