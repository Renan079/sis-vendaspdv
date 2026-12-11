from django.db import transaction
from rest_framework import serializers
from decimal import Decimal
from .models import Cliente, Produto, Promissoria, Venda, Endereco, ItensVenda, FormaPagamento

class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = '__all__'
        extra_kwargs = {
            'endereco': {
                'required': True,      # Obriga a enviar o campo no JSON
                'allow_null': False,   # Não deixa mandar null
                'error_messages': {
                    'null': 'O endereço não pode ficar em branco.',
                    'required': 'Você precisa informar o endereço.'
                }
            } 
        }

class ProdutoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Produto
        fields = '__all__'

class EnderecoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Endereco
        fields = '__all__'

class ItensVendaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItensVenda
        fields = ['id', 'produto', 'valor_Atual_Produto', 'qtd_produtos']
        read_only_fields = ['valor_Atual_Produto']

    def validate(self, data):
        produto = data['produto']
        qtd = data['qtd_produtos']

        if qtd <= 0:
            raise serializers.ValidationError("A quantidade deve ser maior que zero.")

        if qtd > produto.quantidade:
            raise serializers.ValidationError("Quantidade de produtos insuficiente em estoque.")

        return data

    @staticmethod
    def total_vendido(itens_data, tipo_venda):
        total_venda = Decimal('0.00')
        for item in itens_data:
            produto = item['produto']
            preco = produto.venda_a_vista if tipo_venda == "V" else produto.venda_a_prazo
            total_venda += preco * item['qtd_produtos']

        if total_venda <= Decimal('0.00'):
            raise serializers.ValidationError("O valor total da venda deve ser maior que zero.")
        return total_venda

class FormaPagamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormaPagamento
        fields = ['id', 'forma_pagamento', 'valor']

    def validate (self, data):
        valor = data['valor']
        if valor <= 0:
            raise serializers.ValidationError ("O valor do pagamento não pode ser menor ou igual a 0")
        return data

    @staticmethod
    def somar_pagamentos(pagamentos_data):
        total_pago = sum(pagamento['valor'] for pagamento in pagamentos_data)
        if total_pago <= Decimal('0.00'):
            raise serializers.ValidationError("O valor total do pagamento deve ser maior que zero.")
        return total_pago

    @staticmethod
    def somar_promissorias(pagamentos_data):
        total_promissorias = Decimal('0.00')
        for promissoria in pagamentos_data:
            if promissoria['forma_pagamento'] == 'PM':
                total_promissorias += promissoria['valor']
        return total_promissorias


class PromissoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Promissoria
        fields = '__all__'
        read_only_fields = ['venda', 'cliente', 'valor', 'data_vencimento']




class VendaSerializer(serializers.ModelSerializer):
    itens = ItensVendaSerializer(many=True, allow_empty=False, source='itensvenda_set')
    pagamentos = FormaPagamentoSerializer(many=True, allow_empty=False, source='formapagamento_set')

    class Meta:
        model = Venda
        fields = ['id', 'cliente', 'tipo_venda', 'data_venda', 'itens', 'pagamentos']

    def validate(self, data):
        itens_data = data.get('itensvenda_set', [])
        agrupamento_de_produtos = {}

        for item in itens_data:
            produto = item['produto']
            if produto.id in agrupamento_de_produtos:
                agrupamento_de_produtos[produto.id] += item['qtd_produtos']
            else:
                agrupamento_de_produtos[produto.id] = item.copy()

        for item in agrupamento_de_produtos.values():
            produto = item['produto']
            if item['qtd_produtos'] > produto.quantidade:   
                raise serializers.ValidationError(f"Quantidade de produtos insuficiente em estoque para o produto {produto.nome}.")
        data['itensvenda_set'] = list(agrupamento_de_produtos.values())
        return data

    def create(self, validated_data):
        itens_data = validated_data.pop('itensvenda_set')
        pagamentos_data = validated_data.pop('formapagamento_set')

        with transaction.atomic():
            venda = Venda.objects.create(**validated_data)
            total_venda = ItensVendaSerializer.total_vendido(itens_data, venda.tipo_venda)
            total_pago = FormaPagamentoSerializer.somar_pagamentos(pagamentos_data)

            if venda.tipo_venda == "P":
                if not venda.cliente:
                    raise serializers.ValidationError("Venda a prazo não pode ser realizada sem um cliente.")
                if venda.cliente.limite < total_venda:
                    raise serializers.ValidationError("O cliente não possui limite suficiente para esta compra.")
                

            for item in itens_data:
                produto = item['produto']
                if venda.tipo_venda == "V":
                    ValorDoProduto = produto.venda_a_vista
                else:
                    ValorDoProduto = produto.venda_a_prazo

                produto.quantidade -= item['qtd_produtos']
                produto.save()
                ItensVenda.objects.create(venda=venda, valor_Atual_Produto=ValorDoProduto, **item)
                venda.cliente.limite -= total_venda
                venda.cliente.save()
        
            if total_pago < total_venda:
                raise serializers.ValidationError("O valor total pago é menor que o valor total da venda.")
            elif total_pago > total_venda:
                raise serializers.ValidationError("O valor total pago é maior que o valor total da venda.")

            for pagamento in pagamentos_data:
                FormaPagamento.objects.create(venda=venda, **pagamento)

        return venda