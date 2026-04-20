import os
import uuid
import secrets
from datetime import datetime, timedelta
from flask import (Blueprint, render_template, request, redirect,
                   url_for, flash, jsonify, current_app)
from flask_login import login_user, logout_user, login_required, current_user
from PIL import Image
from extensions import db, limiter
from models.usuario import Usuario
from models.veiculo import Veiculo, FotoVeiculo
from models.configuracoes import Configuracoes

admin_bp = Blueprint('admin', __name__)

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_image(file):
    if not file or file.filename == '':
        return None
    if not allowed_file(file.filename):
        return None

    ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else 'jpg'
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    upload_folder = os.path.join(current_app.root_path, current_app.config['UPLOAD_FOLDER'])
    os.makedirs(upload_folder, exist_ok=True)
    filepath = os.path.join(upload_folder, unique_name)

    img = Image.open(file)
    img = img.convert('RGB')
    img.thumbnail((1200, 800), Image.LANCZOS)
    img.save(filepath, quality=85, optimize=True)

    # Thumbnail (400x300)
    thumb_name = f"thumb_{unique_name}"
    thumb_path = os.path.join(upload_folder, thumb_name)
    img_thumb = Image.open(filepath)
    img_thumb.thumbnail((400, 300), Image.LANCZOS)
    img_thumb.save(thumb_path, quality=80, optimize=True)

    return unique_name


# ---------- Auth ----------

@admin_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("10 per minute")
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard'))

    erro = None
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        senha = request.form.get('senha', '')
        remember = bool(request.form.get('remember'))

        usuario = Usuario.query.filter_by(email=email, ativo=1).first()
        if usuario and usuario.check_password(senha):
            login_user(usuario, remember=remember)
            return redirect(url_for('admin.dashboard'))
        else:
            erro = 'Email ou senha incorretos.'

    return render_template('admin/login.html', erro=erro)


@admin_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Você saiu do sistema.', 'info')
    return redirect(url_for('admin.login'))


@admin_bp.route('/esqueci-senha', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def esqueci_senha():
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/esqueci_senha.html')


@admin_bp.route('/enviar-token-senha', methods=['POST'])
@limiter.limit("3 per 10 minutes")
def enviar_token_senha():
    email = request.form.get('email', '').strip()
    usuario = Usuario.query.filter_by(email=email, ativo=1).first()

    if not usuario:
        flash('Usuário não encontrado.', 'error')
        return redirect(url_for('admin.esqueci_senha'))

    token = secrets.token_urlsafe(32)
    usuario.reset_token = token
    usuario.token_expiracao = datetime.utcnow() + timedelta(hours=1)
    db.session.commit()

    link = url_for('admin.resetar_senha', token=token, _external=True)
    whatsapp = Configuracoes.get('whatsapp', '').replace('(', '').replace(')', '').replace(' ', '').replace('-', '')

    # Se tiver whatsapp configurado, redireciona para abrir o zap com o link
    if whatsapp:
        msg = f"Olá! Aqui está o seu link de recuperação de senha para o AutoPrime: {link}"
        import urllib.parse
        target = f"https://wa.me/55{whatsapp}?text={urllib.parse.quote(msg)}"
        return redirect(target)

    # Fallback: Mostra o link na tela com aviso (já que SMTP foi removido)
    flash(f'WhatsApp não configurado. Use este link de emergência: {link}', 'warning')
    return redirect(url_for('admin.esqueci_senha'))


@admin_bp.route('/reset-via-master', methods=['POST'])
def reset_via_master():
    chave_digitada = request.form.get('master_key', '').strip()
    master_key_real = Configuracoes.get('master_key', '').strip()
    email = request.form.get('email', '').strip()

    if not master_key_real or chave_digitada != master_key_real:
        flash('Chave Mestra inválida ou não configurada.', 'error')
        return redirect(url_for('admin.esqueci_senha'))

    usuario = Usuario.query.filter_by(email=email, ativo=1).first()
    if not usuario:
        flash('E-mail não reconhecido.', 'error')
        return redirect(url_for('admin.esqueci_senha'))

    # Gera um token automático e já redireciona para a tela de nova senha
    token = secrets.token_urlsafe(32)
    usuario.reset_token = token
    usuario.token_expiracao = datetime.utcnow() + timedelta(minutes=10)
    db.session.commit()

    return redirect(url_for('admin.resetar_senha', token=token))


@admin_bp.route('/resetar-senha/<token>', methods=['GET', 'POST'])
def resetar_senha(token):
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard'))

    usuario = Usuario.query.filter_by(reset_token=token).first()

    if not usuario or not usuario.token_expiracao or datetime.utcnow() > usuario.token_expiracao:
        flash('Link de recuperação inválido ou expirado.', 'error')
        return redirect(url_for('admin.login'))

    if request.method == 'POST':
        nova_senha = request.form.get('senha')
        confirmacao = request.form.get('confirmacao')

        if len(nova_senha) < 6:
            flash('A senha deve ter pelo menos 6 caracteres.', 'error')
        elif nova_senha != confirmacao:
            flash('As senhas não coincidem.', 'error')
        else:
            usuario.set_password(nova_senha)
            usuario.reset_token = None
            usuario.token_expiracao = None
            db.session.commit()
            flash('Senha redefinida com sucesso! Faça seu login.', 'success')
            return redirect(url_for('admin.login'))

    return render_template('admin/resetar_senha.html', token=token)


# ---------- Dashboard ----------

@admin_bp.route('/')
@login_required
def dashboard():
    total_veiculos = Veiculo.query.filter_by(ativo=1).count()
    veiculos_recentes = Veiculo.query.order_by(Veiculo.criado_em.desc()).limit(5).all()

    return render_template('admin/dashboard.html',
                           total_veiculos=total_veiculos,
                           veiculos_recentes=veiculos_recentes)


# ---------- Veículos ----------

@admin_bp.route('/veiculos')
@login_required
def veiculos_lista():
    pagina = request.args.get('pagina', 1, type=int)
    busca = request.args.get('busca', '')
    tipo = request.args.get('tipo', '')
    marca = request.args.get('marca', '')
    ativo = request.args.get('ativo', '')

    query = Veiculo.query
    if busca:
        termo = f'%{busca}%'
        query = query.filter(
            db.or_(Veiculo.marca.ilike(termo), Veiculo.modelo.ilike(termo),
                   Veiculo.titulo.ilike(termo))
        )

    if tipo:
        query = query.filter(Veiculo.tipo == tipo)
    if marca:
        query = query.filter(Veiculo.marca == marca)
    if ativo != '':
        query = query.filter(Veiculo.ativo == int(ativo))

    paginacao = query.order_by(Veiculo.criado_em.desc()).paginate(page=pagina, per_page=20, error_out=False)

    # Buscar marcas e modelos para os filtros
    marcas = [m[0] for m in db.session.query(Veiculo.marca).distinct().order_by(Veiculo.marca).all()]

    return render_template('admin/veiculos_lista.html',
                           paginacao=paginacao,
                           busca=busca,
                           tipo=tipo,
                           marca=marca,
                           marcas=marcas,  # Passando a lista de marcas aqui
                           ativo=ativo)


@admin_bp.route('/veiculos/novo', methods=['GET', 'POST'])
@login_required
def veiculo_novo():
    return _veiculo_form(veiculo=None)


@admin_bp.route('/veiculos/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def veiculo_editar(id):
    veiculo = Veiculo.query.get_or_404(id)
    return _veiculo_form(veiculo=veiculo)


def _veiculo_form(veiculo):
    fotos_existentes = []
    if veiculo:
        fotos_existentes = FotoVeiculo.query.filter_by(veiculo_id=veiculo.id).order_by(FotoVeiculo.ordem).all()

    opcionais_categorias = {
        'Conforto': ['Ar condicionado', 'Ar condicionado digital', 'Direção elétrica',
                     'Direção hidráulica', 'Vidro elétrico', 'Teto solar', 'Banco de couro',
                     'Banco elétrico', 'Desembaçador traseiro', 'Volante multifuncional'],
        'Segurança': ['Air bag motorista', 'Air bag passageiro', 'Air bag lateral',
                      'ABS', 'Controle de estabilidade', 'Controle de tração',
                      'Freio a disco nas 4 rodas', 'Câmera de ré', 'Sensor de estacionamento',
                      'Alarme', 'Trava elétrica'],
        'Entretenimento': ['Som/rádio', 'Bluetooth', 'GPS', 'Câmera de ré tela',
                           'Controle no volante', 'USB/Auxiliar', 'Android Auto',
                           'Apple CarPlay', 'Tela multimídia'],
        'Exterior': ['Rodas de liga leve', 'Farol de neblina', 'Farol de LED',
                     'Spoiler', 'Para-choque esportivo', 'Grade cromada',
                     'Retrovisores elétricos', 'Teto panorâmico'],
    }

    if request.method == 'POST':
        dados = request.form
        opcionais_sel = request.form.getlist('opcionais')

        if veiculo is None:
            veiculo = Veiculo()
            db.session.add(veiculo)

        veiculo.titulo = dados.get('titulo', '').strip()
        veiculo.tipo = dados.get('tipo', 'carro')
        veiculo.marca = dados.get('marca', '').strip().upper()
        veiculo.modelo = dados.get('modelo', '').strip().upper()
        veiculo.versao = dados.get('versao', '').strip().upper()
        veiculo.ano_fabricacao = int(dados.get('ano_fabricacao') or 0) or None
        veiculo.ano_modelo = int(dados.get('ano_modelo') or 0) or None
        veiculo.cor = dados.get('cor', '').strip()
        veiculo.combustivel = dados.get('combustivel', 'flex')
        veiculo.cambio = dados.get('cambio', 'manual')
        # Tratar máscaras de KM e Preço
        # O JS submit interceptor já envia valores limpos,
        # mas mantemos a limpeza aqui como fallback de segurança
        km_raw = dados.get('quilometragem', '0')
        km_raw = km_raw.replace(' km', '').replace('km', '').replace('.', '').replace(',', '').strip()
        veiculo.quilometragem = int(km_raw or 0)

        preco_raw = dados.get('preco', '0')
        # Remove prefixo R$, espaços, pontos de milhar
        preco_raw = preco_raw.replace('R$', '').replace(' ', '').strip()
        # Se ainda tem vírgula (formato BR: 89.900,00), converter
        if ',' in preco_raw:
            preco_raw = preco_raw.replace('.', '').replace(',', '.')
        # Agora deve estar em formato float padrão (ex: "89900.00")
        try:
            veiculo.preco = float(preco_raw or 0)
        except ValueError:
            veiculo.preco = 0

        preco_promo_raw = dados.get('preco_promocional', '0').replace('R$', '').replace(' ', '').strip()
        if ',' in preco_promo_raw:
            preco_promo_raw = preco_promo_raw.replace('.', '').replace(',', '.')
        try:
            val_promo_raw = float(preco_promo_raw or 0)
            veiculo.preco_promocional = val_promo_raw if val_promo_raw > 0 else None
        except ValueError:
            veiculo.preco_promocional = None

        desconto_raw = dados.get('desconto_validade', '').strip()
        if desconto_raw:
            try:
                veiculo.desconto_validade = datetime.strptime(desconto_raw, '%Y-%m-%d').date()
            except ValueError:
                veiculo.desconto_validade = None
        else:
            veiculo.desconto_validade = None

        veiculo.destaque = 1 if dados.get('destaque') else 0

        veiculo.blindado = 1 if dados.get('blindado') else 0
        veiculo.placa_final = dados.get('placa_final', '').strip()[:1]
        veiculo.numero_portas = int(dados.get('numero_portas') or 4)
        veiculo.cor_interna = dados.get('cor_interna', '').strip()
        veiculo.descricao = dados.get('descricao', '').strip()
        veiculo.ativo = 1 if dados.get('ativo') else 0
        veiculo.set_opcionais_list(opcionais_sel)
        veiculo.atualizado_em = datetime.utcnow()

        db.session.flush()

        # Processar fotos
        fotos_ordem = request.form.get('fotos_ordem', '').split(',')
        for idx, foto_id_str in enumerate(fotos_ordem):
            foto_id_str = foto_id_str.strip()
            if foto_id_str and foto_id_str.isdigit():
                foto = FotoVeiculo.query.get(int(foto_id_str))
                if foto and foto.veiculo_id == veiculo.id:
                    foto.ordem = idx

        # Fotos removidas
        fotos_remover = request.form.get('fotos_remover', '').split(',')
        for fid in fotos_remover:
            fid = fid.strip()
            if fid and fid.isdigit():
                foto = FotoVeiculo.query.get(int(fid))
                if foto and foto.veiculo_id == veiculo.id:
                    try:
                        folder = current_app.config['UPLOAD_FOLDER']
                        caminho_abs = os.path.join(current_app.root_path, folder, foto.caminho)
                        if os.path.exists(caminho_abs):
                            os.remove(caminho_abs)
                        thumb_path = os.path.join(current_app.root_path, folder, f"thumb_{foto.caminho}")
                        if os.path.exists(thumb_path):
                            os.remove(thumb_path)
                    except Exception:
                        pass
                    db.session.delete(foto)

        # Novas fotos
        nova_ordem_base = FotoVeiculo.query.filter_by(veiculo_id=veiculo.id).count()
        files = request.files.getlist('fotos')
        for i, file in enumerate(files):
            if file and file.filename:
                nome_arquivo = save_image(file)
                if nome_arquivo:
                    foto = FotoVeiculo(veiculo_id=veiculo.id, caminho=nome_arquivo, ordem=nova_ordem_base + i)
                    db.session.add(foto)

        db.session.commit()
        flash('Veículo salvo com sucesso!', 'success')
        return redirect(url_for('admin.veiculos_lista'))

    opcionais_atuais = veiculo.get_opcionais_list() if veiculo else []
    return render_template('admin/veiculo_form.html',
                           veiculo=veiculo,
                           fotos_existentes=fotos_existentes,
                           opcionais_categorias=opcionais_categorias,
                           opcionais_atuais=opcionais_atuais)


@admin_bp.route('/veiculos/<int:id>/excluir', methods=['POST'])
@login_required
def veiculo_excluir(id):
    veiculo = Veiculo.query.get_or_404(id)
    for foto in veiculo.fotos:
        try:
            folder = current_app.config['UPLOAD_FOLDER']
            caminho_abs = os.path.join(current_app.root_path, folder, foto.caminho)
            if os.path.exists(caminho_abs):
                os.remove(caminho_abs)
            thumb_path = os.path.join(current_app.root_path, folder, f"thumb_{foto.caminho}")
            if os.path.exists(thumb_path):
                os.remove(thumb_path)
        except Exception:
            pass
    db.session.delete(veiculo)
    db.session.commit()
    flash('Veículo excluído com sucesso.', 'success')
    return redirect(url_for('admin.veiculos_lista'))


@admin_bp.route('/api/veiculo/<int:id>/toggle-ativo', methods=['POST'])
@login_required
def toggle_ativo(id):
    veiculo = Veiculo.query.get_or_404(id)
    veiculo.ativo = 0 if veiculo.ativo else 1
    db.session.commit()
    return jsonify({'ok': True, 'novo_estado': bool(veiculo.ativo)})


# ---------- Configurações ----------

@admin_bp.route('/configuracoes', methods=['GET', 'POST'])
@login_required
def configuracoes():
    if not current_user.is_admin():
        flash('Acesso negado. Apenas administradores podem acessar esta página.', 'error')
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        Configuracoes.set('cor_principal', request.form.get('cor_principal', '#1A1F2E').strip())
        Configuracoes.set('whatsapp', request.form.get('whatsapp', '').strip())
        Configuracoes.set('whatsapp_flut', '1' if request.form.get('whatsapp_flut') else '0')
        Configuracoes.set('layout_grade', request.form.get('layout_grade', '3').strip())
        Configuracoes.set('master_key', request.form.get('master_key', '').strip())

        flash('Configurações aplicadas com sucesso!', 'success')
        return redirect(url_for('admin.configuracoes'))

    configs = Configuracoes.get_all_dict()
    return render_template('admin/configuracoes.html', configs=configs)

# ---------- Alterar senha ----------


@admin_bp.route('/alterar-senha', methods=['GET', 'POST'])
@login_required
def alterar_senha():
    erro = None
    if request.method == 'POST':
        senha_atual = request.form.get('senha_atual', '')
        nova_senha = request.form.get('nova_senha', '')
        confirmar = request.form.get('confirmar_senha', '')

        if not current_user.check_password(senha_atual):
            erro = 'Senha atual incorreta.'
        elif len(nova_senha) < 8:
            erro = 'A nova senha deve ter pelo menos 8 caracteres.'
        elif nova_senha != confirmar:
            erro = 'As senhas não conferem.'
        else:
            current_user.set_password(nova_senha)
            db.session.commit()
            flash('Senha alterada com sucesso!', 'success')
            return redirect(url_for('admin.dashboard'))

    return render_template('admin/alterar_senha.html', erro=erro)
