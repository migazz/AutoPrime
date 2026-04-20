# 🚗 AutoPrime — Gestão e Catálogo de Seminovos Premium

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0+-000000?style=for-the-badge&logo=flask&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-000000?style=for-the-badge&logo=mysql&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)

**AutoPrime** é uma plataforma web completa para concessionárias e revendas de veículos, focada em altíssima conversão e experiência de usuário premium. O sistema combina um catálogo público elegante com um painel administrativo robusto e ágil para gestão de inventário.

---

## 🌟 Recursos Principais

### 🖥️ Vitrine Digital (Frontend)
- **Filtros Dinâmicos Inteligentes:** Pesquisa em tempo real por marca, modelo, ano, preço e opcionais.
- **Galeria Otimizada:** Sistema de carregamento de fotos com thumbnails automáticos para performance.
- **Integração com WhatsApp:** Botões de ação direta para conversão imediata de leads.
- **Design Responsivo:** Experiência impecável em desktops, tablets e smartphones.

### 🔐 Gestão Administrativa (Backend)
- **Dashboard de Métricas:** Visão rápida do estoque e status dos veículos.
- **Gestão de Inventário:** Cadastro detalhado com mais de 30 opcionais categorizados.
- **Drag & Drop de Imagens:** Reordenação intuitiva das fotos dos veículos (a primeira foto é a capa).
- **Segurança Avançada:** Proteção contra SQL Injection, CSRF, Rate Limiting e senhas criptografadas com Werkzeug.

---

## 🛠️ Tecnologias Utilizadas

- **Linguagem:** [Python](https://www.python.org/)
- **Framework Web:** [Flask](https://flask.palletsprojects.com/)
- **ORM (Banco de Dados):** [SQLAlchemy](https://www.sqlalchemy.org/)
- **Segurança:** Flask-Login, Flask-WTF, Flask-Limiter.
- **Processamento de Imagem:** [Pillow](https://python-pillow.org/) (thumbnailing automático).
- **Interface:** HTML5 semântico, CSS3 (Variáveis nativas), JavaScript Vanilla.

---

## 📦 Como Instalar e Rodar Localmente

### 1. Clonar o Repositório
```bash
git clone https://github.com/SEU_USUARIO/AutoPrime.git
cd AutoPrime
```

### 2. Configurar Ambiente Virtual
```bash
python -m venv venv
source venv/bin/scripts/activate  # No Windows use: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configuração do `.env`
Crie um arquivo `.env` na raiz do projeto:
```env
SECRET_KEY=sua_chave_secreta_aqui
DB_USER=root
DB_PASS=sua_senha
DB_HOST=localhost
DB_NAME=projeto_automoveis
DEBUG=True
```

### 4. Banco de Dados
Importe o arquivo `banco.sql` no seu servidor MySQL/MariaDB (via HeidiSQL, phpMyAdmin ou linha de comando).

### 5. Executar
```bash
python app.py
```
Acesse: `http://localhost:5000`

---

## 👤 Acesso Administrativo (Demo)

- **URL:** `http://localhost:5000/admin`
- **Usuário:** `admin@autoprime.com`
- **Senha:** `admin123`

---

## 📂 Estrutura do Projeto

```text
├── app.py                # Ponto de entrada (Configuração da App)
├── routes/               # Rotas separadas (Public e Admin)
├── models/               # Modelos do Banco de Dados (Veículos, Usuários)
├── static/               # Assets (CSS, JS, Imagens, Uploads)
├── templates/            # Views em Jinja2 (HTML modularizado)
├── extensions.py         # Inicialização de extensões (Login, DB, Limiter)
└── config.py             # Variáveis de ambiente e caminhos
```

---

## 💡 Por que este projeto é relevante?

Este projeto demonstra domínio em:
1. **Arquitetura Modular:** Separação de responsabilidades (MVC parcial).
2. **Segurança Web:** Implementação de boas práticas de proteção de dados e rate limiting.
3. **UX/UI Design:** Criação de interfaces intuitivas e de alta performance.
4. **Manipulação de Mídia:** Tratamento automático de imagens no servidor para economia de banda.

---

**Desenvolvido por [Miguel Santana]**
*Este projeto faz parte do meu portfólio pessoal.*
