# Models gerados com "python manage.py inspectdb" (ver contas/models.py).
from django.db import models


class Cliente(models.Model):
    id = models.BigAutoField(primary_key=True)
    nome = models.CharField(max_length=150)
    nif = models.CharField(unique=True, max_length=9)
    morada_faturacao = models.CharField(max_length=255, blank=True, null=True)
    email = models.CharField(max_length=254, blank=True, null=True)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    ativo = models.BooleanField()
    criado_em = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "cliente"

    def __str__(self):
        return self.nome


class AlteracaoCliente(models.Model):
    id = models.BigAutoField(primary_key=True)
    # o inspectdb pôs OneToOneField por causa do índice único parcial (só 1 pedido
    # pendente por clínica); na verdade uma clínica pode ter vários pedidos
    cliente = models.ForeignKey(Cliente, models.DO_NOTHING)
    pedido_por = models.ForeignKey("contas.Utilizador", models.DO_NOTHING, db_column="pedido_por")
    nome = models.CharField(max_length=150, blank=True, null=True)
    morada_faturacao = models.CharField(max_length=255, blank=True, null=True)
    email = models.CharField(max_length=254, blank=True, null=True)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    estado = models.CharField(max_length=20)
    data_pedido = models.DateTimeField()
    decidido_por = models.ForeignKey("contas.Utilizador", models.DO_NOTHING, db_column="decidido_por",
                                     related_name="alteracoes_decididas", blank=True, null=True)
    data_decisao = models.DateTimeField(blank=True, null=True)
    motivo_rejeicao = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "alteracao_cliente"
