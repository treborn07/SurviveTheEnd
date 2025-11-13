from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import json
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SECRET_KEY'] = 'sobrevivatech-apocalypse-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///sobrevivatech.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Modelos
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relacionamentos
    recursos = db.relationship('Recurso', backref='user', lazy=True)
    financas = db.relationship('Financa', backref='user', lazy=True)
    locais = db.relationship('Local', backref='user', lazy=True)
    atividades = db.relationship('Atividade', backref='user', lazy=True)
    alertas = db.relationship('Alerta', backref='user', lazy=True)

class Recurso(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    quantidade = db.Column(db.Float, nullable=False)
    unidade = db.Column(db.String(20), nullable=False)
    qualidade = db.Column(db.String(20), default='Boa')
    validade = db.Column(db.Date)
    local_armazenamento = db.Column(db.String(100))
    prioridade = db.Column(db.String(20), default='Media')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Financa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)
    descricao = db.Column(db.String(200), nullable=False)
    valor = db.Column(db.Float, nullable=False)
    quantidade = db.Column(db.Float, default=1.0)
    local_armazenamento = db.Column(db.String(100))
    liquidez = db.Column(db.String(20), default='Media')
    risco = db.Column(db.String(20), default='Medio')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Local(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)
    endereco = db.Column(db.String(200))
    coordenadas = db.Column(db.String(100))
    recursos_disponiveis = db.Column(db.Text)
    perigos = db.Column(db.Text)
    nivel_seguranca = db.Column(db.Integer, default=3)
    observacoes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Atividade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)
    nome = db.Column(db.String(100), nullable=False)
    duracao = db.Column(db.Integer)
    intensidade = db.Column(db.String(20))
    calorias = db.Column(db.Integer)
    descricao = db.Column(db.Text)
    data = db.Column(db.Date, nullable=False)
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Alerta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    mensagem = db.Column(db.Text, nullable=False)
    prioridade = db.Column(db.String(20), default='Media')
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

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Dicas de sobrevivência
DICAS_SOBREVIVENCIA = [
    {
        'categoria': 'Água',
        'titulo': 'Purificação de Água',
        'conteudo': 'Ferva a água por pelo menos 5 minutos ou use tablets de purificação. Água contaminada pode causar doenças graves.',
        'prioridade': 'Alta',
        'tags': 'água,purificação,saúde'
    },
    {
        'categoria': 'Fogo',
        'titulo': 'Fogo de Emergência',
        'conteudo': 'Sempre carregue isqueiros à prova d\'água e materiais inflamáveis. O fogo fornece calor, luz e permite cozinhar.',
        'prioridade': 'Alta',
        'tags': 'fogo,calor,cozinhar'
    },
    {
        'categoria': 'Alimentação',
        'titulo': 'Racionamento de Comida',
        'conteudo': 'Estabeleça um sistema de racionamento desde o início. Adultos precisam de pelo menos 1200 calorias por dia para sobreviver.',
        'prioridade': 'Alta',
        'tags': 'comida,racionamento,calorias'
    },
    {
        'categoria': 'Segurança',
        'titulo': 'Defesa Pessoal',
        'conteudo': 'Mantenha sempre uma arma de defesa acessível. Evite confrontos desnecessários - a sobrevivência é o objetivo.',
        'prioridade': 'Alta',
        'tags': 'defesa,segurança,armas'
    },
    {
        'categoria': 'Saúde',
        'titulo': 'Kit de Primeiros Socorros',
        'conteudo': 'Verifique regularmente a validade dos medicamentos. Inclua antissépticos, analgésicos, antibióticos e material de sutura.',
        'prioridade': 'Alta',
        'tags': 'saúde,medicamentos,primeiros socorros'
    }
]

# Rotas de Autenticação
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user, remember=True)
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Credenciais inválidas!', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form.get('confirm_password', '')
        
        # Validações
        if not username or not password:
            flash('Preencha todos os campos!', 'error')
        elif len(username) < 3:
            flash('Usuário deve ter pelo menos 3 caracteres!', 'error')
        elif len(password) < 4:
            flash('Senha deve ter pelo menos 4 caracteres!', 'error')
        elif password != confirm_password:
            flash('As senhas não coincidem!', 'error')
        elif User.query.filter_by(username=username).first():
            flash('Usuário já existe!', 'error')
        else:
            try:
                user = User(
                    username=username,
                    password=generate_password_hash(password)
                )
                db.session.add(user)
                db.session.commit()
                
                # Criar alerta de boas-vindas
                alerta = Alerta(
                    user_id=user.id,
                    tipo='recurso',
                    titulo='Bem-vindo ao SobrevivaTech!',
                    mensagem='Configure seus recursos e locais seguros o mais rápido possível.',
                    prioridade='Alta'
                )
                db.session.add(alerta)
                db.session.commit()
                
                flash('Conta criada com sucesso! Faça login.', 'success')
                return redirect(url_for('login'))
            except Exception as e:
                db.session.rollback()
                flash(f'Erro ao criar conta: {str(e)}', 'error')
    
    return render_template('login.html', register=True)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logout realizado com sucesso!', 'success')
    return redirect(url_for('login'))

# Rotas Principais
@app.route('/dashboard')
@login_required
def dashboard():
    # Estatísticas para o dashboard
    recursos = Recurso.query.filter_by(user_id=current_user.id).all()
    financas = Financa.query.filter_by(user_id=current_user.id).all()
    locais = Local.query.filter_by(user_id=current_user.id).all()
    alertas = Alerta.query.filter_by(user_id=current_user.id, lido=False).order_by(Alerta.created_at.desc()).limit(5).all()
    
    # Calcular totais
    total_recursos = len(recursos)
    recursos_criticos = len([r for r in recursos if r.quantidade < 10 and r.prioridade == 'Alta'])
    valor_total = sum([f.valor * f.quantidade for f in financas])
    locais_seguros = len([l for l in locais if l.tipo == 'seguro'])
    
    # Próximas atividades
    atividades_hoje = Atividade.query.filter_by(
        user_id=current_user.id, 
        data=datetime.now().date()
    ).all()
    
    # Contar alertas não lidos para o menu
    alertas_nao_lidos = Alerta.query.filter_by(user_id=current_user.id, lido=False).count()
    
    return render_template('dashboard.html',
                         total_recursos=total_recursos,
                         recursos_criticos=recursos_criticos,
                         valor_total=valor_total,
                         locais_seguros=locais_seguros,
                         alertas=alertas,
                         atividades_hoje=atividades_hoje,
                         alertas_nao_lidos=alertas_nao_lidos,
                         datetime=datetime)

@app.route('/recursos')
@login_required
def recursos():
    recursos = Recurso.query.filter_by(user_id=current_user.id).order_by(Recurso.prioridade.desc(), Recurso.quantidade.asc()).all()
    alertas_nao_lidos = Alerta.query.filter_by(user_id=current_user.id, lido=False).count()
    return render_template('recursos.html', 
                         recursos=recursos, 
                         alertas_nao_lidos=alertas_nao_lidos,
                         datetime=datetime)

@app.route('/recursos/adicionar', methods=['POST'])
@login_required
def adicionar_recurso():
    try:
        recurso = Recurso(
            user_id=current_user.id,
            tipo=request.form['tipo'],
            nome=request.form['nome'],
            quantidade=float(request.form['quantidade']),
            unidade=request.form['unidade'],
            qualidade=request.form['qualidade'],
            local_armazenamento=request.form['local_armazenamento'],
            prioridade=request.form['prioridade']
        )
        
        if request.form.get('validade'):
            recurso.validade = datetime.strptime(request.form['validade'], '%Y-%m-%d')
        
        db.session.add(recurso)
        db.session.commit()
        
        # Verificar se precisa de alerta
        if recurso.quantidade < 10 and recurso.prioridade == 'Alta':
            alerta = Alerta(
                user_id=current_user.id,
                tipo='recurso',
                titulo=f'Recurso Crítico: {recurso.nome}',
                mensagem=f'O recurso {recurso.nome} está com estoque baixo ({recurso.quantidade} {recurso.unidade})',
                prioridade='Alta'
            )
            db.session.add(alerta)
            db.session.commit()
        
        flash('Recurso adicionado com sucesso!', 'success')
    except Exception as e:
        flash('Erro ao adicionar recurso!', 'error')
    
    return redirect(url_for('recursos'))

@app.route('/recursos/excluir/<int:id>')
@login_required
def excluir_recurso(id):
    recurso = Recurso.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(recurso)
    db.session.commit()
    flash('Recurso excluído com sucesso!', 'success')
    return redirect(url_for('recursos'))

@app.route('/estoque_recursos')
@login_required
def estoque_recursos():
    recursos = Recurso.query.filter_by(user_id=current_user.id).all()
    alertas_nao_lidos = Alerta.query.filter_by(user_id=current_user.id, lido=False).count()
    
    # Agrupar por tipo
    recursos_por_tipo = {}
    for recurso in recursos:
        if recurso.tipo not in recursos_por_tipo:
            recursos_por_tipo[recurso.tipo] = []
        recursos_por_tipo[recurso.tipo].append(recurso)
    
    return render_template('estoque.html', 
                         recursos_por_tipo=recursos_por_tipo,
                         alertas_nao_lidos=alertas_nao_lidos,
                         datetime=datetime)

@app.route('/financas')
@login_required
def financas():
    financas = Financa.query.filter_by(user_id=current_user.id).order_by(Financa.tipo).all()
    alertas_nao_lidos = Alerta.query.filter_by(user_id=current_user.id, lido=False).count()
    
    # Calcular totais por tipo
    totais = {}
    for fin in financas:
        if fin.tipo not in totais:
            totais[fin.tipo] = 0
        totais[fin.tipo] += fin.valor * fin.quantidade
    
    return render_template('financas.html', 
                         financas=financas, 
                         totais=totais, 
                         alertas_nao_lidos=alertas_nao_lidos,
                         datetime=datetime)

@app.route('/financas/adicionar', methods=['POST'])
@login_required
def adicionar_financa():
    try:
        financa = Financa(
            user_id=current_user.id,
            tipo=request.form['tipo'],
            descricao=request.form['descricao'],
            valor=float(request.form['valor']),
            quantidade=float(request.form['quantidade']),
            local_armazenamento=request.form['local_armazenamento'],
            liquidez=request.form.get('liquidez', 'Media'),
            risco=request.form.get('risco', 'Medio')
        )
        
        db.session.add(financa)
        db.session.commit()
        flash('Recurso financeiro adicionado com sucesso!', 'success')
    except Exception as e:
        flash('Erro ao adicionar recurso financeiro!', 'error')
    
    return redirect(url_for('financas'))

@app.route('/financas/excluir/<int:id>')
@login_required
def excluir_financa(id):
    financa = Financa.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(financa)
    db.session.commit()
    flash('Recurso financeiro excluído com sucesso!', 'success')
    return redirect(url_for('financas'))

@app.route('/locais')
@login_required
def locais():
    locais = Local.query.filter_by(user_id=current_user.id).order_by(Local.tipo, Local.nivel_seguranca.desc()).all()
    alertas_nao_lidos = Alerta.query.filter_by(user_id=current_user.id, lido=False).count()
    return render_template('locais.html', 
                         locais=locais, 
                         alertas_nao_lidos=alertas_nao_lidos,
                         datetime=datetime)

@app.route('/locais/adicionar', methods=['POST'])
@login_required
def adicionar_local():
    try:
        local = Local(
            user_id=current_user.id,
            nome=request.form['nome'],
            tipo=request.form['tipo'],
            endereco=request.form['endereco'],
            coordenadas=request.form.get('coordenadas', ''),
            nivel_seguranca=int(request.form['nivel_seguranca']),
            observacoes=request.form['observacoes']
        )
        
        db.session.add(local)
        db.session.commit()
        flash('Local adicionado com sucesso!', 'success')
    except Exception as e:
        flash('Erro ao adicionar local!', 'error')
    
    return redirect(url_for('locais'))

@app.route('/locais/excluir/<int:id>')
@login_required
def excluir_local(id):
    local = Local.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(local)
    db.session.commit()
    flash('Local excluído com sucesso!', 'success')
    return redirect(url_for('locais'))

@app.route('/atividades')
@login_required
def atividades():
    atividades = Atividade.query.filter_by(user_id=current_user.id).order_by(Atividade.data.desc()).all()
    alertas_nao_lidos = Alerta.query.filter_by(user_id=current_user.id, lido=False).count()
    return render_template('atividades.html', 
                         atividades=atividades, 
                         alertas_nao_lidos=alertas_nao_lidos,
                         datetime=datetime)

@app.route('/atividades/adicionar', methods=['POST'])
@login_required
def adicionar_atividade():
    try:
        atividade = Atividade(
            user_id=current_user.id,
            tipo=request.form['tipo'],
            nome=request.form['nome'],
            duracao=int(request.form['duracao']),
            intensidade=request.form['intensidade'],
            descricao=request.form.get('descricao', ''),
            data=datetime.strptime(request.form['data'], '%Y-%m-%d')
        )
        
        if request.form.get('calorias'):
            atividade.calorias = int(request.form['calorias'])
        
        db.session.add(atividade)
        db.session.commit()
        flash('Atividade adicionada com sucesso!', 'success')
    except Exception as e:
        flash('Erro ao adicionar atividade!', 'error')
    
    return redirect(url_for('atividades'))

@app.route('/atividades/concluir/<int:id>')
@login_required
def concluir_atividade(id):
    atividade = Atividade.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    atividade.completed = not atividade.completed
    db.session.commit()
    
    status = "concluída" if atividade.completed else "pendente"
    flash(f'Atividade marcada como {status}!', 'success')
    return redirect(url_for('atividades'))

@app.route('/atividades/excluir/<int:id>')
@login_required
def excluir_atividade(id):
    atividade = Atividade.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(atividade)
    db.session.commit()
    flash('Atividade excluída com sucesso!', 'success')
    return redirect(url_for('atividades'))

@app.route('/dicas')
@login_required
def dicas():
    dicas = DicaSobrevivencia.query.order_by(DicaSobrevivencia.prioridade.desc()).all()
    alertas_nao_lidos = Alerta.query.filter_by(user_id=current_user.id, lido=False).count()
    return render_template('dicas.html', 
                         dicas=dicas, 
                         alertas_nao_lidos=alertas_nao_lidos,
                         datetime=datetime)

@app.route('/alertas')
@login_required
def alertas():
    alertas = Alerta.query.filter_by(user_id=current_user.id).order_by(Alerta.prioridade.desc(), Alerta.created_at.desc()).all()
    alertas_nao_lidos = Alerta.query.filter_by(user_id=current_user.id, lido=False).count()
    return render_template('alertas.html', 
                         alertas=alertas, 
                         alertas_nao_lidos=alertas_nao_lidos,
                         datetime=datetime)

@app.route('/alertas/marcar_lido/<int:id>')
@login_required
def marcar_alerta_lido(id):
    alerta = Alerta.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    alerta.lido = True
    db.session.commit()
    flash('Alerta marcado como lido!', 'success')
    return redirect(url_for('alertas'))

# API para dicas aleatórias
@app.route('/api/dica_aleatoria')
@login_required
def dica_aleatoria():
    dica = DicaSobrevivencia.query.order_by(db.func.random()).first()
    if dica:
        return jsonify({
            'titulo': dica.titulo,
            'conteudo': dica.conteudo,
            'categoria': dica.categoria
        })
    return jsonify({'error': 'Nenhuma dica disponível'})

# Inicializar banco de dados
def init_db():
    with app.app_context():
        db.create_all()
        
        # Criar usuário admin padrão se não existir
        if User.query.filter_by(username='admin').first() is None:
            admin_user = User(
                username='admin',
                password=generate_password_hash('apocalypse2024')
            )
            db.session.add(admin_user)
            db.session.commit()
            print("✅ Usuário admin criado: admin / apocalypse2024")
        
        # Adicionar dicas de sobrevivência se não existirem
        if DicaSobrevivencia.query.count() == 0:
            for dica_data in DICAS_SOBREVIVENCIA:
                dica = DicaSobrevivencia(**dica_data)
                db.session.add(dica)
            db.session.commit()
            print("✅ Dicas de sobrevivência adicionadas!")
        
        print("✅ Banco de dados inicializado!")

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)