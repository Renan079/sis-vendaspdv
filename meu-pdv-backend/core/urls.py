from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ClienteViewSet, ProdutoViewSet, VendaViewSet,
    EnderecoViewSet, ItensVendaViewSet, FormaPagamentoViewSet
)

router = DefaultRouter()
router.register(r'clientes', ClienteViewSet)
router.register(r'produtos', ProdutoViewSet)
router.register(r'vendas', VendaViewSet)
router.register(r'enderecos', EnderecoViewSet)
router.register(r'itens-venda', ItensVendaViewSet)
router.register(r'formas-pagamento', FormaPagamentoViewSet)

urlpatterns = [
    path('', include(router.urls)),
]