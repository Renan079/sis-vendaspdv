from datetime import timedelta
from django.utils import timezone
from django.db import models

def vencimento_padrao():
    return timezone.now().date() + timedelta(days=30)

class Endereco(models.Model):
    cep = models.CharField(max_length=8, null=True, blank=True)
    bairro = models.CharField(max_length=25, null=True, blank=True)
    numero = models.IntegerField(null=True, blank=True)
    cidade = models.CharField(max_length=25)
    estado = models.CharField(max_length=2)
    referencia = models.CharField(max_length=150)

    def __str__(self):
        return f"{self.bairro}, {self.numero} - {self.cidade}/{self.estado}"


class Cliente(models.Model):
    nome = models.CharField(max_length=150)
    cpf = models.CharField(max_length=11, null=True, blank=True)
    telefone = models.CharField(max_length=12, null=True, blank=True)
    limite = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    apelido = models.CharField(max_length=50, null=True, blank=True)
    endereco = models.ForeignKey('Endereco', on_delete=models.PROTECT, null=True, blank=True)

    def __str__(self):
        return f"{self.nome} (CPF: {self.cpf})"


class Produto(models.Model):
    nome = models.CharField(max_length=150)
    codigo_barras = models.CharField(max_length=13, null=True, blank=True)
    custo = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    quantidade = models.IntegerField()
    venda_a_vista = models.DecimalField(max_digits=8, decimal_places=2)
    venda_a_prazo = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"{self.nome} - R$ {self.venda_a_vista}"


class Venda(models.Model):
    OPCOES_TIPO_VENDA = (
        ('V', 'À Vista'),
        ('P', 'À Prazo'),
    )

    cliente = models.ForeignKey('Cliente', on_delete=models.PROTECT)
    tipo_venda = models.CharField(max_length=1, choices=OPCOES_TIPO_VENDA, default='V')
    data_venda = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Venda #{self.id} - Cliente: {self.cliente.nome}"


class ItensVenda(models.Model):
    venda = models.ForeignKey('Venda', on_delete=models.CASCADE)
    produto = models.ForeignKey('Produto', on_delete=models.PROTECT)
    valor_Atual_Produto = models.DecimalField(max_digits=8, decimal_places=2)
    qtd_produtos = models.IntegerField()

    def __str__(self):
        return f"Venda #{self.venda.id} - Item: {self.produto.nome} (x{self.qtd_produtos})"


class FormaPagamento(models.Model):
    OPCOES_FORMA_PAGAMENTO = (
        ('DR', 'Dinheiro'),
        ('PX', 'Pix'),
        ('CC', 'Cartão de Crédito'),
        ('CD', 'Cartão de Débito'),
        ('PM', 'Promissória'),
    )

    venda = models.ForeignKey('Venda', on_delete=models.CASCADE)
    forma_pagamento = models.CharField(max_length=2, choices=OPCOES_FORMA_PAGAMENTO, default='DR')
    valor = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"Venda #{self.venda.id} - {self.get_forma_pagamento_display()}: R$ {self.valor}"

class Promissoria(models.Model):
    venda = models.ForeignKey('Venda', on_delete=models.PROTECT)
    cliente = models.ForeignKey('Cliente', on_delete=models.PROTECT)
    valor = models.DecimalField(max_digits=8, decimal_places=2) 
    data_lancamento = models.DateField(auto_now_add=True)
    data_vencimento = models.DateField(default=vencimento_padrao, blank=True)
    data_pagamento = models.DateField(null=True, blank=True)
    pago = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.cliente.nome} (CPF: {self.cliente.cpf})"