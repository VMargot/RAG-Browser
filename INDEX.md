# 📚 Navigateur RAG - Documentation

## 🎯 Démarrage rapide

👉 **[QUICKSTART.md](./doc/QUICKSTART.md)** - Guide d'installation et démarrage en 5 minutes

## 📊 Phase A - Résumé

👉 **[PHASE_A_COMPLETE.md](./doc/PHASE_A_COMPLETE.md)** - Rapport détaillé de la Phase A
👉 **[EXECUTIVE_SUMMARY.md](./doc/EXECUTIVE_SUMMARY.md)** - Résumé exécutif et métriques

## 📁 Code source

👉 **[rag-browser/](./rag-browser/)** - Projet complet avec tout le code

### Structure du projet

```
rag-browser/
├── README.md                    # Documentation principale du projet
├── pyproject.toml              # Configuration uv et dépendances
├── .pre-commit-config.yaml     # Hooks de qualité de code
├── check_setup.py              # Script de vérification
│
├── src/                        # Code source
│   ├── main.py                # Point d'entrée
│   ├── config.py              # ✅ Gestion de configuration
│   ├── ui/                    # Interface utilisateur (à venir)
│   ├── search/                # Recherche DuckDuckGo (à venir)
│   ├── services/              # Services (vector store, embeddings, LLM)
│   ├── indexer/               # Traitement et indexation
│   ├── rag/                   # Pipeline RAG avec LangGraph
│   └── utils/                 # Utilitaires (logger, exceptions)
│
├── config/                     # Fichiers de configuration
│   └── default_config.yaml    # Configuration par défaut
│
└── tests/                      # Tests unitaires
    ├── conftest.py            # Fixtures pytest
    └── test_config.py         # ✅ Tests configuration (11/11 passés)
```

## 🚀 Installation rapide

```bash
cd rag-browser
uv venv
source .venv/bin/activate
uv pip install -e ".[dev]"
pre-commit install
python check_setup.py
pytest
```

## 📖 Documentation détaillée

### Dans le projet

- **README.md** : Documentation complète du projet
- **config/default_config.yaml** : Toutes les options de configuration
- **Code source** : Docstrings complètes sur toutes les fonctions

### Documentation externe

- [LangChain](https://python.langchain.com/)
- [LangGraph](https://langchain-ai.github.io/langgraph/)
- [PySide6](https://doc.qt.io/qtforpython/)
- [FAISS](https://github.com/facebookresearch/faiss)

## ✅ Ce qui est fait (Phase A)

- [x] Structure complète du projet
- [x] Configuration YAML avec fusion default/user
- [x] Module config avec 96% de coverage
- [x] Logger et exceptions personnalisées
- [x] Tests unitaires (11/11 ✅)
- [x] Pre-commit hooks
- [x] Documentation complète

## 🔄 Prochaines phases

### Phase B - Interface de recherche
- [ ] Main window avec navigation
- [ ] Vue de recherche DuckDuckGo
- [ ] Widgets de résultats
- [ ] Gestion de sélection

### Phase C - Scraping
- [ ] Web scraper (trafilatura)
- [ ] Progress dialog
- [ ] Threading

### Phase D - Indexation
- [ ] Document processor
- [ ] Embeddings locaux
- [ ] FAISS store

### Phase E - RAG
- [ ] Clients LLM (Ollama, OpenAI, Anthropic)
- [ ] Pipeline LangGraph

### Phase F - Chat UI
- [ ] Interface de chat
- [ ] Message bubbles

### Phase G - Polish
- [ ] Dialog settings
- [ ] UX improvements

## 🎓 Pour les développeurs

### Commandes utiles

```bash
# Tests
pytest                              # Tous les tests
pytest tests/test_config.py        # Test spécifique
pytest --cov=src                   # Avec coverage

# Formatage
black src/ tests/                  # Formatter
ruff check src/ tests/ --fix      # Linter

# Pre-commit
pre-commit run --all-files         # Vérifier tout

# Vérification
python check_setup.py              # Vérifier installation
```

### Contribuer

1. Fork le projet
2. Créer une branche feature
3. Coder avec les pre-commit hooks actifs
4. Ajouter des tests
5. Pull request

## 📧 Support

Pour toute question :
- Ouvrir une issue sur GitHub
- Consulter la documentation dans README.md
- Vérifier les fichiers de config YAML

---

**Version** : 0.1.0
**Phase actuelle** : A (Terminée ✅)
**Prochaine phase** : B (Interface de recherche)
**Date** : 16 novembre 2025
