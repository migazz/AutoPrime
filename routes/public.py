from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from sqlalchemy import or_
from extensions import db
from models.veiculo import Veiculo, FotoVeiculo

public_bp = Blueprint('public', __name__)

VEICULOS_POR_PAGINA = 12


@public_bp.route('/')
def index():
    return redirect(url_for('public.estoque'))


@public_bp.route('/estoque')
def estoque():
    tipo = request.args.get('tipo', '')
    marca = request.args.get('marca', '')
    modelo = request.args.get('modelo', '')
    preco_min = request.args.get('preco_min', 0, type=float)
    preco_max = request.args.get('preco_max', 999999999, type=float)  # Limite bem alto por padrão
    ano_min = request.args.get('ano_min', 1900, type=int)  # Permitir carros antigos
    ano_max = request.args.get('ano_max', 2100, type=int)  # Futuro próximo
    combustivel = request.args.getlist('combustivel')
    cambio = request.args.getlist('cambio')
    blindado = request.args.get('blindado', '')
    cor = request.args.get('cor', '')
    ordem = request.args.get('ordem', 'recente')
    pagina = request.args.get('pagina', 1, type=int)

    query = Veiculo.query.filter_by(ativo=1)

    if tipo:
        query = query.filter(Veiculo.tipo == tipo)
    if marca:
        query = query.filter(Veiculo.marca == marca)
    if modelo:
        query = query.filter(Veiculo.modelo == modelo)
    if preco_min and preco_min > 0:
        query = query.filter(Veiculo.preco >= preco_min)
    if preco_max and preco_max < 500000:
        query = query.filter(Veiculo.preco <= preco_max)
    if ano_min and ano_min > 2000:
        query = query.filter(Veiculo.ano_modelo >= ano_min)
    if ano_max and ano_max < 2026:
        query = query.filter(Veiculo.ano_modelo <= ano_max)
    if combustivel:
        query = query.filter(Veiculo.combustivel.in_(combustivel))
    if cambio:
        query = query.filter(Veiculo.cambio.in_(cambio))
    if blindado == '1':
        query = query.filter(Veiculo.blindado == 1)
    if cor:
        query = query.filter(Veiculo.cor.ilike(f'%{cor}%'))

    # Ordenação
    if ordem == 'menor_preco':
        query = query.order_by(Veiculo.preco.asc())
    elif ordem == 'maior_preco':
        query = query.order_by(Veiculo.preco.desc())
    elif ordem == 'mais_novo':
        query = query.order_by(Veiculo.ano_modelo.desc())
    elif ordem == 'menos_rodado':
        query = query.order_by(Veiculo.quilometragem.asc())
    else:
        query = query.order_by(Veiculo.criado_em.desc())

    total_encontrados = query.count()
    paginacao = query.paginate(page=pagina, per_page=VEICULOS_POR_PAGINA, error_out=False)

    # Dados para filtros
    marcas_disp = db.session.query(Veiculo.marca).filter_by(ativo=1).distinct().order_by(Veiculo.marca).all()
    marcas_disp = [m[0] for m in marcas_disp]

    modelos_disp = []
    if marca:
        modelos_disp = [m[0] for m in db.session.query(Veiculo.modelo).filter_by(
            ativo=1, marca=marca).distinct().order_by(Veiculo.modelo).all()]
    else:
        modelos_disp = [m[0] for m in db.session.query(Veiculo.modelo).filter_by(
            ativo=1).distinct().order_by(Veiculo.modelo).all()]

    cores_disp = db.session.query(Veiculo.cor).filter_by(ativo=1).filter(
        Veiculo.cor.isnot(None)).distinct().order_by(Veiculo.cor).all()
    cores_disp = [c[0] for c in cores_disp if c[0]]

    return render_template('estoque.html',
                           veiculos=paginacao.items,
                           paginacao=paginacao,
                           total_encontrados=total_encontrados,
                           marcas_disp=marcas_disp,
                           modelos_disp=modelos_disp,
                           cores_disp=cores_disp,
                           tipo=tipo, marca=marca, modelo=modelo,
                           preco_min=preco_min, preco_max=preco_max,
                           ano_min=ano_min, ano_max=ano_max,
                           combustivel=combustivel, cambio=cambio,
                           blindado=blindado, cor=cor, ordem=ordem)


@public_bp.route('/veiculo/<int:id>/<slug>')
def detalhes(id, slug):
    veiculo = Veiculo.query.filter_by(id=id, ativo=1).first_or_404()
    # Incrementar visualizações
    veiculo.visualizacoes = (veiculo.visualizacoes or 0) + 1
    db.session.commit()

    fotos = FotoVeiculo.query.filter_by(veiculo_id=id).order_by(FotoVeiculo.ordem).all()
    opcionais = veiculo.get_opcionais_list()

    # Veículos relacionados
    relacionados = Veiculo.query.filter(
        Veiculo.id != id,
        Veiculo.ativo == 1,
        or_(Veiculo.marca == veiculo.marca, Veiculo.tipo == veiculo.tipo)
    ).limit(4).all()

    return render_template('detalhes.html', veiculo=veiculo, fotos=fotos,
                           opcionais=opcionais, relacionados=relacionados)


# APIs JSON internas

@public_bp.route('/api/marcas')
def api_marcas():
    tipo = request.args.get('tipo', '')
    q = db.session.query(Veiculo.marca).filter_by(ativo=1)
    if tipo:
        q = q.filter(Veiculo.tipo == tipo)
    marcas = [m[0] for m in q.distinct().order_by(Veiculo.marca).all()]
    return jsonify(marcas)


@public_bp.route('/api/modelos')
def api_modelos():
    marca = request.args.get('marca', '')
    q = db.session.query(Veiculo.modelo).filter_by(ativo=1)
    if marca:
        q = q.filter(Veiculo.marca == marca)
    modelos = [m[0] for m in q.distinct().order_by(Veiculo.modelo).all()]
    return jsonify(modelos)


@public_bp.route('/api/estoque/total')
def api_total():
    total = Veiculo.query.filter_by(ativo=1).count()
    return jsonify({'total': total})
