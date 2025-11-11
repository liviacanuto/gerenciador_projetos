from django.db.models import Count, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponseForbidden
from .models import Usuario, Empresa, Projeto

def login_view(request):
    mensagem = ''
    if request.method == 'POST':
        usuario = request.POST.get('usuario')
        senha = request.POST.get('senha')

        try:
            user = Usuario.objects.get(usuario=usuario, senha=senha)
            request.session['usuario_id'] = user.id
            return redirect('dashboard')
        except Usuario.DoesNotExist:
            mensagem = 'Usuário ou senha incorretos.'

    return render(request, 'login.html', {'mensagem': mensagem})

def gerenciar_usuarios_view(request):
    usuarios = Usuario.objects.all()
    return render(request, 'gerenciar_usuarios.html', {'usuarios': usuarios})

def adicionar_usuario_view(request):
    if request.method == 'POST':
        usuario = request.POST.get('usuario')
        senha = request.POST.get('senha')

        if Usuario.objects.filter(usuario=usuario).exists():
            messages.error(request, 'Nome de usuário já existe.')
            return redirect('gerenciar_usuarios')

        Usuario.objects.create(usuario=usuario, senha=senha)
        messages.success(request, 'Usuário adicionado com sucesso!')
        return redirect('gerenciar_usuarios')

    return redirect('gerenciar_usuarios')

def editar_usuario_view(request, usuario_id):
    usuario = get_object_or_404(Usuario, id=usuario_id)

    if request.method == 'POST':
        novo_usuario = request.POST.get('usuario')
        nova_senha = request.POST.get('senha')

        if Usuario.objects.exclude(id=usuario.id).filter(usuario=novo_usuario).exists():
            messages.error(request, 'Nome de usuário já existe.')
            return redirect('gerenciar_usuarios')

        usuario.usuario = novo_usuario
        usuario.senha = nova_senha
        usuario.save()
        messages.success(request, 'Usuário atualizado com sucesso!')
        return redirect('gerenciar_usuarios')

    return redirect('gerenciar_usuarios')

def excluir_usuario_view(request, usuario_id):
    usuario = get_object_or_404(Usuario, id=usuario_id)
    usuario.delete()
    messages.success(request, 'Usuário excluído com sucesso!')
    return redirect('gerenciar_usuarios')

def dashboard_view(request):
    usuario_id = request.session.get('usuario_id')
    if not usuario_id:
        return redirect('login')

    usuario = Usuario.objects.get(id=usuario_id)

    empresas = (
        Empresa.objects.filter(Q(dono=usuario) | Q(membros=usuario))
        .select_related('dono')
        .distinct()
        .annotate(membros_count=Count('membros') + 1)
    )

    for empresa in empresas:
        empresa.eh_proprietario = (empresa.dono == usuario)

    return render(request, 'dashboard.html', {
        'usuario': usuario,
        'empresas': empresas,
    })

def nova_empresa_view(request):
    usuario_id = request.session.get('usuario_id')
    if not usuario_id:
        return redirect('login')

    usuario = Usuario.objects.get(id=usuario_id)

    if request.method == 'POST':
        nome = request.POST.get('nome', '').strip()
        descricao = request.POST.get('descricao', '').strip()

        if not nome:
            messages.error(request, 'O nome da empresa é obrigatório.')
            return redirect('dashboard')

        if Empresa.objects.filter(nome=nome, dono=usuario).exists():
            messages.error(request, 'Você já possui uma empresa com esse nome.')
            return redirect('dashboard')

        Empresa.objects.create(nome=nome, descricao=descricao, dono=usuario)
        messages.success(request, 'Empresa criada com sucesso!')
        return redirect('dashboard')

    return redirect('dashboard')

def editar_empresa_view(request, empresa_id):
    usuario_id = request.session.get('usuario_id')
    if not usuario_id:
        return redirect('login')

    usuario = Usuario.objects.get(id=usuario_id)
    empresa = get_object_or_404(Empresa, id=empresa_id)

    if empresa.dono != usuario:
        messages.error(request, 'Você não tem permissão para editar esta empresa.')
        return redirect('dashboard')

    if request.method == 'POST':
        nome = request.POST.get('nome', '').strip()
        descricao = request.POST.get('descricao', '').strip()

        if not nome:
            messages.error(request, 'O nome da empresa é obrigatório.')
            return redirect('dashboard')

        if Empresa.objects.exclude(id=empresa.id).filter(nome=nome, dono=usuario).exists():
            messages.error(request, 'Você já possui outra empresa com esse nome.')
            return redirect('dashboard')

        empresa.nome = nome
        empresa.descricao = descricao
        empresa.save()

        messages.success(request, 'Empresa atualizada com sucesso!')
        return redirect('dashboard')

    return redirect('dashboard')

def excluir_empresa_view(request, empresa_id):
    usuario_id = request.session.get('usuario_id')
    if not usuario_id:
        return redirect('login')

    usuario = Usuario.objects.get(id=usuario_id)
    empresa = get_object_or_404(Empresa, id=empresa_id)

    if empresa.dono != usuario:
        messages.error(request, 'Você não tem permissão para excluir esta empresa.')
        return redirect('dashboard')

    if request.method == 'POST':
        empresa.delete()
        messages.success(request, 'Empresa excluída com sucesso!')
        return redirect('dashboard')

    return redirect('dashboard')

def gerenciar_membros_empresa_view(request, empresa_id):
    usuario_id = request.session.get('usuario_id')
    if not usuario_id:
        return redirect('login')

    usuario = Usuario.objects.get(id=usuario_id)
    empresa = get_object_or_404(Empresa, id=empresa_id)

    if empresa.dono != usuario:
        return HttpResponseForbidden("Você não tem permissão.")

    todos_usuarios = Usuario.objects.all()
    membros_atual = empresa.membros.all()

    if empresa.dono not in membros_atual:
        membros_atual = list(membros_atual) + [empresa.dono]

    if request.method == 'POST':
        if 'adicionar' in request.POST:
            adicionar_ids = request.POST.getlist('adicionar_membros')
            empresa.membros.add(*Usuario.objects.filter(id__in=adicionar_ids))

        elif 'remover' in request.POST:
            remover_ids = request.POST.getlist('remover_membros')
            empresa.membros.remove(*Usuario.objects.filter(id__in=remover_ids))

        return redirect('gerenciar_membros_empresa', empresa_id=empresa.id)

    disponiveis = todos_usuarios.exclude(id__in=empresa.membros.all()).exclude(id=empresa.dono.id)

    return render(request, 'gerenciar_membros_empresa.html', {
        'empresa': empresa,
        'membros_atual': membros_atual,
        'disponiveis': disponiveis,
        'usuario': usuario,
    })

def projetos_view(request, empresa_id):
    usuario_id = request.session.get('usuario_id')
    if not usuario_id:
        return redirect('login')

    usuario = Usuario.objects.get(id=usuario_id)
    empresa = get_object_or_404(Empresa, id=empresa_id)

    if empresa.dono != usuario and usuario not in empresa.membros.all():
        messages.error(request, 'Você não tem acesso a esta empresa.')
        return redirect('dashboard')

    projetos = (
        Projeto.objects.filter(
            Q(empresa=empresa) & (Q(membros=usuario) | Q(dono=usuario))
        )
        .annotate(membros_count=Count('membros') + 1)
        .distinct()
    )

    for projeto in projetos:
        projeto.eh_proprietario = (projeto.dono == usuario)

    return render(request, 'projetos.html', {
        'usuario': usuario,
        'empresa': empresa,
        'projetos': projetos,
    })

def novo_projeto_view(request, empresa_id):
    usuario_id = request.session.get('usuario_id')
    if not usuario_id:
        return redirect('login')

    usuario = Usuario.objects.get(id=usuario_id)
    empresa = get_object_or_404(Empresa, id=empresa_id)

    if empresa.dono != usuario and usuario not in empresa.membros.all():
        messages.error(request, 'Você não tem permissão para criar projetos nesta empresa.')
        return redirect('dashboard')

    if request.method == 'POST':
        nome = request.POST.get('nome', '').strip()
        descricao = request.POST.get('descricao', '').strip()

        if not nome:
            messages.error(request, 'O nome do projeto é obrigatório.')
            return redirect('projetos', empresa_id=empresa.id)

        if Projeto.objects.filter(nome=nome, empresa=empresa).exists():
            messages.error(request, 'Já existe um projeto com esse nome nesta empresa.')
            return redirect('projetos', empresa_id=empresa.id)

        Projeto.objects.create(empresa=empresa, nome=nome, descricao=descricao, dono=usuario)
        messages.success(request, 'Projeto criado com sucesso!')
        return redirect('projetos', empresa_id=empresa.id)

    return redirect('projetos', empresa_id=empresa.id)

def editar_projeto_view(request, projeto_id):
    usuario_id = request.session.get('usuario_id')
    if not usuario_id:
        return redirect('login')

    usuario = Usuario.objects.get(id=usuario_id)
    projeto = get_object_or_404(Projeto, id=projeto_id)
    empresa = projeto.empresa

    if projeto.dono != usuario:
        return redirect('projetos', empresa_id=empresa.id)

    if request.method == 'POST':
        projeto.nome = request.POST.get('nome')
        projeto.descricao = request.POST.get('descricao')
        projeto.save()
        messages.success(request, 'Projeto atualizado com sucesso!')
        return redirect('projetos', empresa_id=empresa.id)

    return render(request, 'projeto_form.html', {'acao': 'editar', 'empresa': empresa, 'projeto': projeto})

def excluir_projeto_view(request, projeto_id):
    usuario_id = request.session.get('usuario_id')
    if not usuario_id:
        return redirect('login')

    usuario = Usuario.objects.get(id=usuario_id)
    projeto = get_object_or_404(Projeto, id=projeto_id)
    empresa = projeto.empresa

    if projeto.dono != usuario:
        return redirect('projetos', empresa_id=empresa.id)

    if request.method == 'POST':
        projeto.delete()
        messages.success(request, 'Projeto excluído com sucesso!')
        return redirect('projetos', empresa_id=empresa.id)

    return render(request, 'projeto_form.html', {'acao': 'excluir', 'empresa': empresa, 'projeto': projeto})

def gerenciar_membros_projeto_view(request, projeto_id):
    usuario_id = request.session.get('usuario_id')
    if not usuario_id:
        return redirect('login')

    usuario = Usuario.objects.get(id=usuario_id)
    projeto = get_object_or_404(Projeto, id=projeto_id)
    empresa = get_object_or_404(Empresa, id=projeto.empresa_id)
    
    if projeto.dono != usuario:
        return HttpResponseForbidden("Você não tem permissão.")

    todos_usuarios = empresa.membros.all()
    membros_atual = projeto.membros.all()
    mostrar_dono = projeto.dono not in membros_atual

    if request.method == 'POST':
        if 'adicionar' in request.POST:
            adicionar_ids = request.POST.getlist('adicionar_membros')
            projeto.membros.add(*Usuario.objects.filter(id__in=adicionar_ids))
        
        elif 'remover' in request.POST:
            remover_ids = request.POST.getlist('remover_membros')
            projeto.membros.remove(*Usuario.objects.filter(id__in=remover_ids))

        return redirect('gerenciar_membros_projeto', projeto_id=projeto.id)

    disponiveis = todos_usuarios.exclude(id__in=membros_atual)

    return render(request, 'gerenciar_membros_projeto.html', {
        'projeto': projeto,
        'membros_atual': membros_atual,
        'disponiveis': disponiveis,
        'usuario': usuario,
        'mostrar_dono': mostrar_dono,
    })


