from django.contrib import admin
from .models import Cliente, Produto, Endereco, Venda, ItensVenda, FormaPagamento

admin.site.register(Cliente)
admin.site.register(Produto)
admin.site.register(Endereco)
admin.site.register(Venda)
admin.site.register(ItensVenda)
admin.site.register(FormaPagamento)