from extensions import db


class Configuracoes(db.Model):
    __tablename__ = 'configuracao'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    chave = db.Column(db.String(80), unique=True, nullable=False)
    valor = db.Column(db.Text)

    @staticmethod
    def get(chave, default=''):
        cfg = Configuracoes.query.filter_by(chave=chave).first()
        return cfg.valor if cfg else default

    @staticmethod
    def set(chave, valor):
        cfg = Configuracoes.query.filter_by(chave=chave).first()
        if cfg:
            cfg.valor = valor
        else:
            cfg = Configuracoes(chave=chave, valor=valor)
            db.session.add(cfg)
        db.session.commit()

    @staticmethod
    def get_all_dict():
        return {c.chave: c.valor for c in Configuracoes.query.all()}

    def __repr__(self):
        return f'<Config {self.chave}={self.valor}>'
