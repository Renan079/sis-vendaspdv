from django.urls import path, include
from rest_framework.routers import DefaultRouter  # type: ignore[reportMissingImports]
from .views import (
    ClienteViewSet, ProdutoViewSet, VendaViewSet,
    EnderecoViewSet, ItensVendaViewSet, FormaPagamentoViewSet, PromissoriaViewSet
)

router = DefaultRouter()
router.register(r'clientes', ClienteViewSet)
router.register(r'produtos', ProdutoViewSet)
router.register(r'vendas', VendaViewSet)
router.register(r'enderecos', EnderecoViewSet)
router.register(r'itens-venda', ItensVendaViewSet)
router.register(r'formas-pagamento', FormaPagamentoViewSet)
router.register(r'promissorias', PromissoriaViewSet)

urlpatterns = [
    path('', include(router.urls)),
]