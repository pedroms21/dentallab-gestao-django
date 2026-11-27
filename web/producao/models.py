# Models gerados com "python manage.py inspectdb" (ver contas/models.py).
from django.db import models


class TipoTrabalho(models.Model):
    id = models.BigAutoField(primary_key=True)
    nome = models.CharField(unique=True, max_length=100)
    descricao = models.TextField(blank=True, null=True)
    ativo = models.BooleanField()

    class Meta:
        managed = False
        db_table = "tipo_trabalho"

    def __str__(self):
        return self.nome


class Etapa(models.Model):
    id = models.BigAutoField(primary_key=True)
    nome = models.CharField(unique=True, max_length=100)
    descricao = models.TextField(blank=True, null=True)
    ativa = models.BooleanField()

    class Meta:
        managed = False
        db_table = "etapa"

    def __str__(self):
        return self.nome


# Chave primária composta (tipo_trabalho_id, ordem): suportada desde o Django 5.2
class EtapaTipoTrabalho(models.Model):
    pk = models.CompositePrimaryKey("tipo_trabalho_id", "ordem")
    tipo_trabalho = models.ForeignKey(TipoTrabalho, models.DO_NOTHING)
    ordem = models.SmallIntegerField()
    etapa = models.ForeignKey(Etapa, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = "etapa_tipo_trabalho"


class Trabalho(models.Model):
    id = models.BigAutoField(primary_key=True)
    ordem_trabalho = models.ForeignKey("ordens.OrdemTrabalho", models.DO_NOTHING)
    tipo_trabalho = models.ForeignKey(TipoTrabalho, models.DO_NOTHING)
    natureza = models.CharField(max_length=10)
    cor = models.CharField(max_length=10, blank=True, null=True)
    eliminado_em = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "trabalho"


class TrabalhoDente(models.Model):
    pk = models.CompositePrimaryKey("trabalho_id", "numero_fdi")
    trabalho = models.ForeignKey(Trabalho, models.DO_NOTHING)
    numero_fdi = models.SmallIntegerField()

    class Meta:
        managed = False
        db_table = "trabalho_dente"


class EtapaTrabalho(models.Model):
    id = models.BigAutoField(primary_key=True)
    trabalho = models.ForeignKey(Trabalho, models.DO_NOTHING)
    etapa = models.ForeignKey(Etapa, models.DO_NOTHING, blank=True, null=True)
    nome = models.CharField(max_length=100)
    ordem = models.SmallIntegerField()
    responsavel = models.ForeignKey("contas.Utilizador", models.DO_NOTHING, blank=True, null=True)
    data_inicio = models.DateTimeField(blank=True, null=True)
    data_conclusao = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "etapa_trabalho"
