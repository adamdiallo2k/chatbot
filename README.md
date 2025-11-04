# Chatbot Actual - RAG System

Un chatbot intelligent basé sur RAG (Retrieval-Augmented Generation) pour la plateforme Actual.

## 🎯 Caractéristiques

- **Architecture RAG** : LlamaParse + FAISS + GPT-4o
- **Authentification JWT** : Sécurité robuste avec bcrypt
- **Interface moderne** : React 18 + TypeScript + Tailwind CSS
- **Base de données** : PostgreSQL avec gestion complète des conversations
- **Rate Limiting** : Protection contre les abus
- **Docker** : Déploiement containerisé
- **CI/CD** : Pipeline automatisé avec GitHub Actions

## 🏗️ Architecture

```
chatbot-actual/
├── backend/              # API Flask Python
│   ├── app.py           # Point d'entrée
│   ├── auth.py          # Blueprint authentification
│   ├── chat.py          # Blueprint chat/RAG
│   ├── database.py      # Gestion PostgreSQL
│   ├── rag_pipeline.py  # Pipeline RAG
│   ├── models/          # Modèles Pydantic
│   └── requirements.txt
├── frontend/            # Application React
│   ├── src/
│   │   ├── components/  # Composants React
│   │   ├── services/    # Services API
│   │   └── types/       # Types TypeScript
│   └── package.json
├── docker-compose.yml   # Configuration Docker
└── init_db.sql         # Script d'initialisation DB
```

## 🚀 Installation

### Prérequis

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Docker & Docker Compose (optionnel)

### Configuration Backend

1. **Créer l'environnement virtuel Python**

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

2. **Installer les dépendances**

```bash
pip install -r requirements.txt
```

3. **Configurer les variables d'environnement**

Copier `.env.example` vers `.env` et remplir les valeurs :

```bash
cp .env.example .env
```

```env
DB_HOST=localhost
DB_NAME=actual_chatbot
DB_USER=postgres
DB_PASS=votre_mot_de_passe
DB_PORT=5432

OPENAI_API_KEY=sk-votre-clé-openai
LLAMA_CLOUD_API_KEY=llx-votre-clé-llama
JWT_SECRET=votre-secret-jwt

FLASK_ENV=development
FLASK_DEBUG=True
```

4. **Initialiser la base de données**

```bash
# Option 1 : Avec psql
psql -U postgres -f ../init_db.sql

# Option 2 : Avec Python
python database.py
```

5. **Ajouter des documents (optionnel)**

Placer vos documents PDF/DOCX dans `backend/documents/` pour l'indexation RAG.

6. **Lancer le backend**

```bash
python app.py
```

Le serveur démarre sur `http://localhost:5000`

### Configuration Frontend

1. **Installer les dépendances**

```bash
cd frontend
npm install
```

2. **Configurer l'environnement**

```bash
cp .env.example .env
```

```env
VITE_API_URL=http://localhost:5000/api
```

3. **Lancer le frontend**

```bash
npm run dev
```

L'application démarre sur `http://localhost:5173`

## 🐳 Installation avec Docker

**Option la plus simple !**

```bash
# Créer le fichier .env dans backend/
cp backend/.env.example backend/.env
# Éditer backend/.env avec vos clés API

# Lancer tous les services
docker-compose up -d

# Vérifier les logs
docker-compose logs -f

# Arrêter les services
docker-compose down
```

Services disponibles :
- Backend API : `http://localhost:5000`
- PostgreSQL : `localhost:5432`
- Frontend : à builder séparément ou utiliser nginx

## 📚 API Endpoints

### Authentification

#### POST `/api/register`
Créer un nouveau compte utilisateur.

**Body :**
```json
{
  "email": "user@example.com",
  "password": "motdepasse123",
  "display_name": "John Doe"
}
```

**Response (201) :**
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "display_name": "John Doe",
    "created_at": "2024-01-01T12:00:00Z"
  },
  "token": "eyJhbGc..."
}
```

#### POST `/api/login`
Se connecter avec un compte existant.

**Body :**
```json
{
  "email": "user@example.com",
  "password": "motdepasse123"
}
```

**Response (200) :**
```json
{
  "user": { ... },
  "token": "eyJhbGc..."
}
```

### Chat (Authentification requise)

**Headers requis :**
```
Authorization: Bearer <token>
```

#### POST `/api/ask`
Poser une question au chatbot.

**Body :**
```json
{
  "question": "Qu'est-ce qu'Actual ?",
  "conversation_id": 1  // Optionnel, créé automatiquement si absent
}
```

**Response (200) :**
```json
{
  "answer": "Actual est une plateforme...",
  "conversation_id": 1,
  "message_id": 42
}
```

#### GET `/api/history/:conversation_id`
Récupérer l'historique d'une conversation.

**Response (200) :**
```json
{
  "conversation_id": 1,
  "messages": [
    {
      "id": 1,
      "conversation_id": 1,
      "sender": "user",
      "content": "Qu'est-ce qu'Actual ?",
      "created_at": "2024-01-01T12:00:00Z"
    },
    {
      "id": 2,
      "conversation_id": 1,
      "sender": "bot",
      "content": "Actual est une plateforme...",
      "created_at": "2024-01-01T12:00:05Z"
    }
  ]
}
```

#### GET `/api/conversations`
Lister toutes les conversations de l'utilisateur.

**Response (200) :**
```json
{
  "conversations": [
    {
      "id": 1,
      "created_at": "2024-01-01T12:00:00Z",
      "last_message": "Merci pour l'information"
    }
  ]
}
```

## 🎨 Palette de Couleurs

Le design utilise la charte graphique Actual :

| Couleur | Hex | Usage |
|---------|-----|-------|
| Primaire | `#E10600` | Boutons principaux, titres |
| Secondaire | `#FFFFFF` | Arrière-plans, cartes |
| Accent | `#FFC300` | Éléments d'emphase |
| Fond | `#F9FAFB` | Background général |
| Texte principal | `#1F2937` | Corps de texte |
| Texte secondaire | `#6B7280` | Labels, descriptions |

## 🧪 Tests

### Backend

```bash
cd backend
pytest --cov=. --cov-report=html
```

### Linting

```bash
# Python
flake8 .
isort . --check-only

# TypeScript
cd frontend
npm run lint
```

## 📊 Base de Données

### Schéma ER

```
users
├── id (PK)
├── email (UNIQUE)
├── password_hash
├── display_name
└── created_at

conversations
├── id (PK)
├── user_id (FK → users.id)
└── created_at

messages
├── id (PK)
├── conversation_id (FK → conversations.id)
├── sender (user|bot)
├── content
└── created_at
```

## 🔐 Sécurité

- **Passwords** : Hashés avec bcrypt (salt rounds: 12)
- **JWT** : Tokens expirables (24h par défaut)
- **CORS** : Configuré pour les origines autorisées
- **Rate Limiting** : 200 requêtes/jour, 50/heure par IP
- **SQL Injection** : Paramètres préparés avec psycopg2
- **XSS** : Validation des entrées côté serveur

## 📈 Performance

- **Indexation vectorielle** : FAISS pour recherche rapide
- **Chunking** : Documents divisés en chunks de 512 tokens
- **Caching** : Index persisté sur disque
- **Pagination** : Limitée à top-5 résultats similaires
- **Connexions DB** : Pool de connexions avec context managers

## 🚢 Déploiement

### Variables d'environnement Production

```env
FLASK_ENV=production
FLASK_DEBUG=False
JWT_SECRET=<secret-fort-aléatoire>
```

### Docker Production

```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Nginx (optionnel)

Configuration pour reverse proxy :

```nginx
server {
    listen 80;
    server_name api.actual-chatbot.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 🛠️ Développement

### Ajouter des documents RAG

1. Placer les fichiers dans `backend/documents/`
2. Redémarrer le backend pour réindexation
3. Ou appeler manuellement :

```python
from rag_pipeline import initialize_rag_pipeline
initialize_rag_pipeline(force_rebuild=True)
```

### Hot Reload

- **Backend** : `FLASK_DEBUG=True` dans `.env`
- **Frontend** : Automatique avec Vite

## 📝 TODO / Améliorations

- [ ] Tests unitaires complets
- [ ] Documentation Swagger/OpenAPI
- [ ] WebSocket pour chat en temps réel
- [ ] Gestion des fichiers uploadés par users
- [ ] Métriques et monitoring (Prometheus)
- [ ] Export des conversations (PDF, CSV)
- [ ] Multi-langue (i18n)
- [ ] Mode sombre
- [ ] PWA support

## 🤝 Contribution

1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📄 Licence

Ce projet est sous licence MIT.

## 👥 Support

Pour toute question ou problème :
- 📧 Email : support@actual.com
- 💬 Slack : #chatbot-actual
- 🐛 Issues : GitHub Issues

## 🙏 Remerciements

- LlamaIndex pour le framework RAG
- OpenAI pour GPT-4o
- Anthropic pour les conseils d'architecture
- L'équipe Actual

---

**Construit avec ❤️ pour Actual**
