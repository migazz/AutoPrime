from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuario'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    nivel = db.Column(db.Enum('admin', 'editor'), default='editor', nullable=False)
    ativo = db.Column(db.SmallInteger, default=1)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
    reset_token = db.Column(db.String(100), unique=True, nullable=True)
    token_expiracao = db.Column(db.DateTime, nullable=True)

    def set_password(self, password):
        self.senha_hash = generate_password_hash(password, method='pbkdf2:sha256')

    def check_password(self, password):
        return check_password_hash(self.senha_hash, password)

    def is_admin(self):
        return self.nivel == 'admin'

    def get_id(self):
        return str(self.id)

    @property
    def is_active(self):
        return bool(self.ativo)

    def __repr__(self):
        return f'<Usuario {self.email}>'
