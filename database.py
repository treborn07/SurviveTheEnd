from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
import json

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Atributos obrigatórios para Flask-Login
    is_active = db.Column(db.Boolean, default=True)
    is_authenticated = db.Column(db.Boolean, default=True)
    is_anonymous = db.Column(db.Boolean, default=False)
    
    # Relacionamentos
    recursos = db.relationship('Recurso', backref='user', lazy=True)
    financas = db.relationship('Financa', backref='user', lazy=True)
    locais = db.relationship('Local', backref='user', lazy=True)
    atividades = db.relationship('Atividade', backref='user', lazy=True)
    alertas = db.relationship('Alerta', backref='user', lazy=True)

    def get_id(self):
        return str(self.id)

# ... resto dos modelos permanecem iguais ...

class Recurso(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)  # comida, agua, equipamento, remedio, livro
    nome = db.Column(db.String(100), nullable=False)
    quantidade = db.Column(db.Float, nullable=False)
    unidade = db.Column(db.String(20), nullable=False)
    qualidade = db.Column(db.String(20), default='Boa')  # Boa, Media, Ruim
    validade = db.Column(db.Date)
    local_armazenamento = db.Column(db.String(100))
    prioridade = db.Column(db.String(20), default='Media')  # Alta, Media, Baixa
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Financa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)  # bitcoin, real, dinheiro_fisico, bem_valioso
    descricao = db.Column(db.String(200), nullable=False)
    valor = db.Column(db.Float, nullable=False)
    quantidade = db.Column(db.Float, default=1.0)
    local_armazenamento = db.Column(db.String(100))
    liquidez = db.Column(db.String(20), default='Media')  # Alta, Media, Baixa
    risco = db.Column(db.String(20), default='Medio')  # Alto, Medio, Baixo
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Local(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # seguro, perigoso, neutro
    endereco = db.Column(db.String(200))
    coordenadas = db.Column(db.String(100))  # lat,lng
    recursos_disponiveis = db.Column(db.Text)  # JSON com recursos
    perigos = db.Column(db.Text)  # JSON com perigos
    nivel_seguranca = db.Column(db.Integer, default=3)  # 1-5
    observacoes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Atividade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)  # forca, cardio, sobrevivencia, defesa
    nome = db.Column(db.String(100), nullable=False)
    duracao = db.Column(db.Integer)  # em minutos
    intensidade = db.Column(db.String(20))  # Baixa, Media, Alta
    calorias = db.Column(db.Integer)
    descricao = db.Column(db.Text)
    data = db.Column(db.Date, nullable=False)
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Alerta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)  # perigo, recurso, saude, segurança
    titulo = db.Column(db.String(200), nullable=False)
    mensagem = db.Column(db.Text, nullable=False)
    prioridade = db.Column(db.String(20), default='Media')  # Alta, Media, Baixa
    lido = db.Column(db.Boolean, default=False)
    expira_em = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class DicaSobrevivencia(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    categoria = db.Column(db.String(50), nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    conteudo = db.Column(db.Text, nullable=False)
    prioridade = db.Column(db.String(20), default='Media')
    tags = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)