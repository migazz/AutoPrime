import os
from flask import Flask, render_template
from extensions import db, login_manager, csrf, limiter
from config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Inicializar extensões
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    login_manager.login_view = 'admin.login'
    login_manager.login_message = 'Faça login para acessar esta página.'
    login_manager.login_message_category = 'warning'

    # Registrar blueprints
    from routes.public import public_bp
    from routes.admin import admin_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')

    # Criar pasta de uploads
    uploads_path = os.path.join(app.root_path, app.config['UPLOAD_FOLDER'])
    os.makedirs(uploads_path, exist_ok=True)

    # Criar pasta de uploads da loja
    loja_path = os.path.join(app.root_path, 'static', 'uploads', 'loja')
    os.makedirs(loja_path, exist_ok=True)

    # Filtros Jinja2 personalizados
    @app.template_filter('moeda')
    def moeda_filter(value):
        if value is None:
            return 'R$ 0,00'
        return f"R$ {value:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')

    @app.template_filter('quilometragem')
    def km_filter(value):
        if value is None:
            return '0 km'
        return f"{value:,} km".replace(',', '.')

    @app.template_filter('slugify')
    def slugify_filter(value):
        import unicodedata
        import re
        value = str(value).lower()
        value = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode('ascii')
        value = re.sub(r'[^\w\s-]', '', value)
        value = re.sub(r'[-\s]+', '-', value).strip('-')
        return value

    # Variáveis de contexto globais
    @app.context_processor
    def inject_globals():
        from models.veiculo import Veiculo
        from models.configuracoes import Configuracoes
        try:
            total_estoque = Veiculo.query.filter_by(ativo=1).count()
            config_dict = {c.chave: c.valor for c in Configuracoes.query.all()}
        except Exception:
            total_estoque = 0
            config_dict = {}
        return {
            'total_estoque': total_estoque,
            'site_config': config_dict,
            'contatos_nao_lidos': 0,
        }

    # Páginas de erro
    @app.errorhandler(404)
    def pagina_nao_encontrada(e):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def erro_interno(e):
        return render_template('500.html'), 500

    return app


@login_manager.user_loader
def load_user(user_id):
    from models.usuario import Usuario
    return Usuario.query.get(int(user_id))


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=app.config['DEBUG'])
