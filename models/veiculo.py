import json
import unicodedata
import re
from datetime import datetime
from extensions import db


class FotoVeiculo(db.Model):
    __tablename__ = 'foto_veiculo'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    veiculo_id = db.Column(db.Integer, db.ForeignKey('veiculo.id', ondelete='CASCADE'), nullable=False)
    caminho = db.Column(db.String(255), nullable=False)
    ordem = db.Column(db.SmallInteger, default=0)

    def __repr__(self):
        return f'<Foto {self.caminho}>'


class Veiculo(db.Model):
    __tablename__ = 'veiculo'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    titulo = db.Column(db.String(200), nullable=False)
    tipo = db.Column(db.Enum('carro', 'moto', 'caminhao', 'nautico'), nullable=False, default='carro')
    marca = db.Column(db.String(80), nullable=False)
    modelo = db.Column(db.String(100), nullable=False)
    versao = db.Column(db.String(150))
    ano_fabricacao = db.Column(db.SmallInteger)
    ano_modelo = db.Column(db.SmallInteger)
    cor = db.Column(db.String(60))
    COMBUSTIVEL_OPCOES = ('flex', 'gasolina', 'diesel', 'eletrico', 'hibrido', 'alcool', 'gnv')
    combustivel = db.Column(db.Enum(*COMBUSTIVEL_OPCOES), default='flex')
    cambio = db.Column(db.Enum('manual', 'automatico', 'cvt', 'semiautomatico'), default='manual')
    quilometragem = db.Column(db.Integer, default=0)
    preco = db.Column(db.Numeric(12, 2), nullable=False)
    preco_promocional = db.Column(db.Numeric(12, 2), nullable=True)
    desconto_validade = db.Column(db.Date, nullable=True)
    blindado = db.Column(db.SmallInteger, default=0)
    placa_final = db.Column(db.String(1))
    numero_portas = db.Column(db.SmallInteger, default=4)
    cor_interna = db.Column(db.String(60))
    descricao = db.Column(db.Text)
    opcionais = db.Column(db.Text)  # JSON array
    destaque = db.Column(db.SmallInteger, default=0)
    ativo = db.Column(db.SmallInteger, default=1)
    visualizacoes = db.Column(db.Integer, default=0)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
    atualizado_em = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    fotos = db.relationship('FotoVeiculo', backref='veiculo', lazy='dynamic',
                            order_by='FotoVeiculo.ordem', cascade='all, delete-orphan',
                            passive_deletes=True)

    def get_opcionais_list(self):
        if not self.opcionais:
            return []
        try:
            return json.loads(self.opcionais)
        except (json.JSONDecodeError, TypeError):
            return []

    def set_opcionais_list(self, lista):
        self.opcionais = json.dumps(lista, ensure_ascii=False)

    def get_foto_principal(self):
        foto = FotoVeiculo.query.filter_by(veiculo_id=self.id, ordem=0).first()
        if not foto:
            foto = FotoVeiculo.query.filter_by(veiculo_id=self.id).order_by(FotoVeiculo.ordem).first()
        return foto

    def get_slug(self):
        texto = f"{self.marca}-{self.modelo}-{self.versao or ''}-{self.ano_modelo or self.ano_fabricacao or ''}"
        texto = texto.lower()
        texto = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode('ascii')
        texto = re.sub(r'[^\w\s-]', '', texto)
        texto = re.sub(r'[-\s]+', '-', texto).strip('-')
        return texto

    def get_preco_promocional_ativo(self):
        if self.preco_promocional:
            if self.desconto_validade:
                if datetime.utcnow().date() <= self.desconto_validade:
                    return float(self.preco_promocional)
            else:
                return float(self.preco_promocional)
        return None

    def get_preco_display(self):
        promo = self.get_preco_promocional_ativo()
        if promo:
            return promo
        return float(self.preco)

    def to_dict(self):
        foto = self.get_foto_principal()
        return {
            'id': self.id,
            'titulo': self.titulo,
            'tipo': self.tipo,
            'marca': self.marca,
            'modelo': self.modelo,
            'versao': self.versao,
            'ano_fabricacao': self.ano_fabricacao,
            'ano_modelo': self.ano_modelo,
            'cor': self.cor,
            'combustivel': self.combustivel,
            'cambio': self.cambio,
            'quilometragem': self.quilometragem,
            'preco': float(self.preco),
            'preco_promocional': float(self.preco_promocional) if self.preco_promocional else None,
            'desconto_validade': self.desconto_validade.strftime('%Y-%m-%d') if self.desconto_validade else None,
            'blindado': bool(self.blindado),
            'destaque': bool(self.destaque),
            'ativo': bool(self.ativo),
            'visualizacoes': self.visualizacoes,
            'foto_principal': foto.caminho if foto else None,
            'slug': self.get_slug(),
            'url': f'/veiculo/{self.id}/{self.get_slug()}',
        }

    def __repr__(self):
        return f'<Veiculo {self.titulo}>'
