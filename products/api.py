from django.db.models import Q
from rest_framework import permissions, viewsets
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_staff)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        qs = Product.objects.filter(is_active=True).select_related('category')
        query = self.request.query_params.get('q')
        category = self.request.query_params.get('category')
        if query:
            qs = qs.filter(Q(name__icontains=query) | Q(description__icontains=query))
        if category:
            qs = qs.filter(category__slug=category)
        return qs
