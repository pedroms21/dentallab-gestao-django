# Models gerados com "python manage.py inspectdb" (ver contas/models.py).
from django.db import models


class TipoFicheiro(models.Model):
    id = models.BigAutoField(primary_key=True)
    designacao = models.CharField(unique=True, max_length=50)

    class Meta:
        managed = False
        db_table = "tipo_ficheiro"

    def __str__(self):
        return self.designacao


class Ficheiro(models.Model):
    id = models.BigAutoField(primary_key=True)
    tipo_ficheiro = models.ForeignKey(TipoFicheiro, models.DO_NOTHING)
    ordem_trabalho = models.ForeignKey("ordens.OrdemTrabalho", models.DO_NOTHING, blank=True, null=True)
    trabalho = models.ForeignKey("producao.Trabalho", models.DO_NOTHING, blank=True, null=True)
    carregado_por = models.ForeignKey("contas.Utilizador", models.DO_NOTHING, db_column="carregado_por")
    nome = models.CharField(max_length=255)
    localizacao = models.TextField()
    data_carregamento = models.DateTimeField()
    eliminado_em = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "ficheiro"


class Comentario(models.Model):
    id = models.BigAutoField(primary_key=True)
    ordem_trabalho = models.ForeignKey("ordens.OrdemTrabalho", models.DO_NOTHING, blank=True, null=True)
    trabalho = models.ForeignKey("producao.Trabalho", models.DO_NOTHING, blank=True, null=True)
    utilizador = models.ForeignKey("contas.Utilizador", models.DO_NOTHING)
    conteudo = models.TextField()
    data_criacao = models.DateTimeField()
    data_edicao = models.DateTimeField(blank=True, null=True)
    eliminado_em = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "comentario"


class Notificacao(models.Model):
    id = models.BigAutoField(primary_key=True)
    utilizador = models.ForeignKey("contas.Utilizador", models.DO_NOTHING)
    ordem_trabalho = models.ForeignKey("ordens.OrdemTrabalho", models.DO_NOTHING, blank=True, null=True)
    trabalho = models.ForeignKey("producao.Trabalho", models.DO_NOTHING, blank=True, null=True)
    mensagem = models.CharField(max_length=500)
    data_criacao = models.DateTimeField()
    data_leitura = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "notificacao"


class RegistoAuditoria(models.Model):
    id = models.BigAutoField(primary_key=True)
    utilizador = models.ForeignKey("contas.Utilizador", models.DO_NOTHING, blank=True, null=True)
    acao = models.CharField(max_length=50)
    entidade_afetada = models.CharField(max_length=100)
    id_entidade_afetada = models.BigIntegerField(blank=True, null=True)
    data_hora = models.DateTimeField()
    valores_anteriores = models.JSONField(blank=True, null=True)
    valores_posteriores = models.JSONField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "registo_auditoria"
