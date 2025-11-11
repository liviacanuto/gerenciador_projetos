from django.db.models.signals import post_migrate
from django.dispatch import receiver
from .models import Usuario, Empresa, Projeto

@receiver(post_migrate)
def criar_usuarios_padrao(sender, **kwargs):
    if sender.name == 'usuarios':
        usuarios_padrao = [
            {"usuario": "user1", "senha": "senha_caso1"},
            {"usuario": "user2", "senha": "senha_caso2"},
            {"usuario": "user3", "senha": "senha_caso3"},
            {"usuario": "user4", "senha": "senha_caso4"},
        ]
        for u in usuarios_padrao:
            Usuario.objects.get_or_create(usuario=u["usuario"], defaults={"senha": u["senha"]})

        user1 = Usuario.objects.get(usuario='user1')
        user2 = Usuario.objects.get(usuario='user2')
        user3 = Usuario.objects.get(usuario='user3')
        user4 = Usuario.objects.get(usuario='user4')

        if not Empresa.objects.filter(dono=user1).exists():
            empresa_a = Empresa.objects.create(
                nome='Empresa A',
                descricao='Descrição da Empresa A',
                dono=user1
            )

            empresa_a.membros.add(user2, user3, user4)

            Empresa.objects.create(
                nome='Empresa B',
                descricao='Descrição da Empresa B',
                dono=user1
            )

            projeto1 = Projeto.objects.create(
                empresa=empresa_a,
                nome='Projeto 1 - user2',
                descricao='Primeiro projeto criado por user2 na Empresa A',
                dono=user2
            )
            projeto2 = Projeto.objects.create(
                empresa=empresa_a,
                nome='Projeto 2 - user2',
                descricao='Segundo projeto criado por user2 na Empresa A',
                dono=user2
            )
            projeto3 = Projeto.objects.create(
                empresa=empresa_a,
                nome='Projeto 3 - user2',
                descricao='Terceiro projeto criado por user2 na Empresa A',
                dono=user2
            )

            projeto1.membros.add(user3)
            projeto2.membros.add(user3)

            projeto3.membros.add(user4)

            print("✅ Dados de teste criados com sucesso!")

