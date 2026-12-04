from django.db import transaction
from rest_framework import serializers
from decimal import Decimal
from .models import Cliente, Produto, Venda, Endereco, ItensVenda, FormaPagamento

class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = '__all__'

class ProdutoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Produto
        fields = '__all__'

class EnderecoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Endereco
        fields = '__all__'

# 1. Declaramos os serializers filhos PRIMEIRO
class ItensVendaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItensVenda
        fields = ['id', 'produto', 'valor_Atual_Produto', 'qtd_produtos']
        read_only_fields = ['valor_Atual_Produto']

class FormaPagamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormaPagamento
        fields = ['id', 'forma_pagamento', 'valor']

# 2. Agora o VendaSerializer consegue enxergar os dois acima
class VendaSerializer(serializers.ModelSerializer):
    itens = ItensVendaSerializer(many=True, source='itensvenda_set')
    pagamentos = FormaPagamentoSerializer(many=True, source='formapagamento_set')

    class Meta:
        model = Venda
        fields = ['id', 'cliente', 'tipo_venda', 'data_venda', 'itens', 'pagamentos']

    def create(self, validated_data):
        itens_data = validated_data.pop('itensvenda_set')
        pagamentos_data = validated_data.pop('formapagamento_set')

        with transaction.atomic():
            venda = Venda.objects.create(**validated_data)
            total_venda = Decimal('0.00')
            total_pago = Decimal('0.00')

            for item in itens_data: 
                produto = item['produto']
                if venda.tipo_venda == "V":   
                    ValorDoProduto = produto.venda_a_vista
                else:
                    ValorDoProduto = produto.venda_a_prazo

                total_venda += ValorDoProduto * item['qtd_produtos']

                if item['qtd_produtos'] > produto.quantidade:
                    raise serializers.ValidationError("Quantidade de produtos insuficiente em estoque.")
                else:
                    produto.quantidade -= item['qtd_produtos']
                    print("Quantidade de produtos pedidos está abaixo da quantidade em estoque, realizando baixa no estoque.")
                    print(f"Quantidade de produtos atualizada: {produto.quantidade}")
                    produto.save()
                    ItensVenda.objects.create(venda=venda, valor_Atual_Produto = ValorDoProduto, **item)

            for pagamento in pagamentos_data:
                total_pago += pagamento['valor']
                FormaPagamento.objects.create(venda=venda, **pagamento)
                
            if total_pago < total_venda:
                raise serializers.ValidationError("O valor total pago é menor que o valor total da venda.")
               
        return venda