# Models gerados com "python manage.py inspectdb" (ver contas/models.py).
from django.db import models


class EstadoOrdem(models.Model):
    id = models.BigAutoField(primary_key=True)
    designacao = models.CharField(unique=True, max_length=50)

    class Meta:
        managed = False
        db_table = "estado_ordem"

    def __str__(self):
        return self.designacao


class OrdemTrabalho(models.Model):
    id = models.BigAutoField(primary_key=True)
    cliente = models.ForeignKey("clientes.Cliente", models.DO_NOTHING)
    criado_por = models.ForeignKey("contas.Utilizador", models.DO_NOTHING, db_column="criado_por")
    aceite_por = models.ForeignKey("contas.Utilizador", models.DO_NOTHING, db_column="aceite_por",
                                   related_name="ordens_aceites", blank=True, null=True)
    estado_ordem = models.ForeignKey(EstadoOrdem, models.DO_NOTHING)
    nome_medico_responsavel = models.CharField(max_length=150)
    nome_paciente = models.CharField(max_length=150, blank=True, null=True)
    sexo_paciente = models.CharField(max_length=1, blank=True, null=True)
    idade_paciente = models.SmallIntegerField(blank=True, null=True)
    data_proxima_consulta = models.DateField(blank=True, null=True)
    observacoes = models.TextField(blank=True, null=True)
    prazo_entrega = models.DateField(blank=True, null=True)
    data_criacao = models.DateTimeField()
    data_aceitacao = models.DateTimeField(blank=True, null=True)
    data_inicio = models.DateTimeField(blank=True, null=True)
    data_conclusao = models.DateTimeField(blank=True, null=True)
    data_entrega = models.DateTimeField(blank=True, null=True)
    motivo_espera = models.TextField(blank=True, null=True)
    motivo_rejeicao = models.TextField(blank=True, null=True)
    eliminado_em = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "ordem_trabalho"


class MaterialRecebido(models.Model):
    id = models.BigAutoField(primary_key=True)
    ordem_trabalho = models.ForeignKey(OrdemTrabalho, models.DO_NOTHING)
    descricao = models.TextField()
    observacoes = models.TextField(blank=True, null=True)
    data_registo = models.DateTimeField()
    data_rececao = models.DateTimeField(blank=True, null=True)
    eliminado_em = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "material_recebido"
