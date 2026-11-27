# Models gerados com "python manage.py inspectdb" a partir da BD abd_lab_cd e depois
# arrumados por app. managed = False: o Django usa estas tabelas mas nunca as cria nem altera
# (quem as cria é o sql/script_completo.sql). on_delete=DO_NOTHING porque quem protege as
# chaves estrangeiras é a própria BD (ON DELETE RESTRICT).
from django.db import models


class Cargo(models.Model):
    id = models.BigAutoField(primary_key=True)
    designacao = models.CharField(unique=True, max_length=50)

    class Meta:
        managed = False
        db_table = "cargo"

    def __str__(self):
        return self.designacao


class Utilizador(models.Model):
    id = models.BigAutoField(primary_key=True)
    cargo = models.ForeignKey(Cargo, models.DO_NOTHING)
    cliente = models.ForeignKey("clientes.Cliente", models.DO_NOTHING, blank=True, null=True)
    nome = models.CharField(max_length=150)
    email = models.CharField(max_length=254)
    password_hash = models.CharField(max_length=255)
    password_temporaria = models.BooleanField()
    ativo = models.BooleanField()
    aprovado_por = models.ForeignKey("self", models.DO_NOTHING, db_column="aprovado_por", blank=True, null=True)
    data_aprovacao = models.DateTimeField(blank=True, null=True)
    criado_em = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "utilizador"

    def __str__(self):
        return self.nome
