# 🚀 Guide de démarrage rapide - Navigateur RAG

## Installation en 5 minutes

### 1. Prérequis

- Python 3.10+
- [uv](https://github.com/astral-sh/uv) (installateur de paquets ultra-rapide)

### 2. Installation de uv

```bash
# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 3. Setup du projet

```bash
# Se placer dans le projet
cd rag-browser

# Créer l'environnement virtuel
uv venv

# Activer l'environnement
source .venv/bin/activate  # Linux/macOS
# OU
.venv\Scripts\activate     # Windows

# Installer les dépendances
uv pip install -e ".[dev]"
```

### 4. Configuration (optionnel)

Si vous voulez utiliser OpenAI ou Anthropic :

```bash
# Copier le fichier d'exemple
cp .env.example .env

# Éditer .env et ajouter vos clés
nano .env  # ou votre éditeur préféré
```

Contenu du `.env` :
```bash
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
```

### 5. Installer les pre-commit hooks

```bash
pre-commit install
```

## ✅ Vérification de l'installation

```bash
# Vérifier que tout est en ordre
python check_setup.py

# Lancer les tests
pytest

# Avec coverage
pytest --cov=src
```

Résultat attendu :
```
============================================================
✅ Toutes les vérifications sont passées!
============================================================
```

## 🎮 Lancer l'application

```bash
python -m src.main
```

**Note** : Pour l'instant, seule la Phase A est terminée (configuration et structure).
L'UI sera implémentée dans les prochaines phases.

## 📁 Structure du projet

```
rag-browser/
├── src/               # Code source
│   ├── ui/           # Interface (à venir)
│   ├── search/       # Recherche DuckDuckGo (à venir)
│   ├── rag/          # Pipeline RAG (à venir)
│   └── config.py     # ✅ Configuration
├── config/           # Fichiers de config
├── tests/            # ✅ Tests unitaires
└── pyproject.toml    # ✅ Dépendances
```

## 🧪 Développement

### Lancer les tests

```bash
# Tous les tests
pytest

# Un fichier spécifique
pytest tests/test_config.py

# Avec mode verbose
pytest -v

# Avec coverage HTML
pytest --cov=src --cov-report=html
# Ouvrir htmlcov/index.html
```

### Formater le code

```bash
# Format automatique
black src/ tests/

# Lint et fix
ruff check src/ tests/ --fix
```

### Pre-commit

Les hooks s'exécutent automatiquement avant chaque commit.

Pour lancer manuellement :
```bash
pre-commit run --all-files
```

## ⚙️ Configuration

### Fichiers de configuration

1. **Default** : `config/default_config.yaml`
   - Configuration par défaut du projet
   - Versionnée dans git

2. **User** : `~/.rag-browser/user_config.yaml`
   - Configuration personnelle
   - Créée automatiquement au premier lancement
   - Override les valeurs de default

### Modifier la configuration

**Via code** :
```python
from src.config import get_config

config = get_config()
config.set("llm.provider", "openai")
config.save_user_config()
```

**Via fichier** :
```bash
# Éditer la config utilisateur
nano ~/.rag-browser/user_config.yaml
```

### Configuration LLM

Providers supportés :
- **Ollama** (local, gratuit) - par défaut
- **OpenAI** (nécessite API key)
- **Anthropic** (nécessite API key)

**Exemple de config Ollama** :
```yaml
llm:
  provider: "ollama"
  temperature: 0.7
  max_tokens: 2000
  ollama:
    base_url: "http://localhost:11434"
    model: "llama3.2"
```

## 🐛 Dépannage

### Erreur "uv: command not found"

```bash
# Relancer l'installation de uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Puis recharger le shell
source ~/.bashrc  # ou ~/.zshrc
```

### Erreur lors de l'installation des dépendances

```bash
# Vérifier la version de Python
python --version  # Doit être 3.10+

# Recréer l'environnement
rm -rf .venv
uv venv
source .venv/bin/activate
uv pip install -e ".[dev]"
```

### Tests qui échouent

```bash
# S'assurer d'être dans le bon répertoire
cd rag-browser

# Vérifier que l'environnement est activé
which python  # Doit pointer vers .venv/bin/python

# Réinstaller les dépendances de test
uv pip install pytest pytest-cov pyyaml python-dotenv
```

## 📚 Ressources

- **LangChain** : https://python.langchain.com/
- **LangGraph** : https://langchain-ai.github.io/langgraph/
- **PySide6** : https://doc.qt.io/qtforpython/
- **FAISS** : https://github.com/facebookresearch/faiss
- **uv** : https://github.com/astral-sh/uv

## 🤝 Contribuer

1. Fork le projet
2. Créer une branche (`git checkout -b feature/ma-feature`)
3. Commit les changements (`git commit -m 'Ajout de ma feature'`)
4. Push vers la branche (`git push origin feature/ma-feature`)
5. Ouvrir une Pull Request

Les pre-commit hooks garantiront la qualité du code !

## 📝 Prochaines étapes

- [ ] Phase B : Interface de recherche DuckDuckGo
- [ ] Phase C : Scraping et extraction de contenu
- [ ] Phase D : Indexation et embeddings
- [ ] Phase E : Pipeline RAG avec LangGraph
- [ ] Phase F : Interface de chat
- [ ] Phase G : Settings et polish

---

**Bon développement ! 🎉**
