from django.db import models

class Usuario(models.Model):
    usuario = models.CharField(max_length=50, unique=True)
    senha = models.CharField(max_length=50)

    def __str__(self):
        return self.usuario

class Empresa(models.Model):
    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True)
    dono = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='empresas_dono')
    membros = models.ManyToManyField(Usuario, related_name='empresas_membro', blank=True)

    def __str__(self):
        return self.nome

class Projeto(models.Model):
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name='projetos')
    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True)
    dono = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='projetos_dono')
    membros = models.ManyToManyField(Usuario, related_name='projetos_membro', blank=True)

    def __str__(self):
        return self.nome
