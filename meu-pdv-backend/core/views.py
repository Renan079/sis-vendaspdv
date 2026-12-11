from rest_framework import viewsets
import rest_framework.decorators as decorators
import response as rest_framework_response
from django.db import transaction
from django.utils import timezone
from .models import Cliente, Produto, Promissoria, Venda, Endereco, ItensVenda, FormaPagamento
from .serializers import (
    ClienteSerializer, ProdutoSerializer, PromissoriaSerializer, VendaSerializer,
    EnderecoSerializer, ItensVendaSerializer, FormaPagamentoSerializer
)

class ClienteViewSet(viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer

class ProdutoViewSet(viewsets.ModelViewSet):
    queryset = Produto.objects.all()
    serializer_class = ProdutoSerializer

class VendaViewSet(viewsets.ModelViewSet):
    queryset = Venda.objects.all()
    serializer_class = VendaSerializer

class EnderecoViewSet(viewsets.ModelViewSet):
    queryset = Endereco.objects.all()
    serializer_class = EnderecoSerializer

class ItensVendaViewSet(viewsets.ModelViewSet):
    queryset = ItensVenda.objects.all()
    serializer_class = ItensVendaSerializer

class FormaPagamentoViewSet(viewsets.ModelViewSet):
    queryset = FormaPagamento.objects.all()
    serializer_class = FormaPagamentoSerializer

class PromissoriaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Promissoria.objects.all()
    serializer_class = PromissoriaSerializer

    @decorators.action(detail=True, methods=['post'])
    def pagar(self, request, pk=None):
        with transaction.atomic():
            promissoria = self.get_object()
            if promissoria.pago == True:
                return rest_framework_response.Response({"detail": "Esta promissória já foi paga."}, status=400)
            else:
                promissoria.data_pagamento = timezone.now().date()  
                promissoria.pago = True 
                promissoria.cliente.limite += promissoria.valor
                promissoria.cliente.save()
                promissoria.save()
                return rest_framework_response.Response({"detail": "Promissória paga com sucesso."}, status=200)
