# 🏗️ Architecture du Navigateur RAG

## Vue d'ensemble du système

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        NAVIGATEUR RAG v0.1.0                            │
│                                                                          │
│  Recherche DuckDuckGo + ChatBot RAG pour interroger le web             │
└─────────────────────────────────────────────────────────────────────────┘

                                    │
                                    ▼

┌─────────────────────────────────────────────────────────────────────────┐
│                          INTERFACE UTILISATEUR                          │
│                               (PySide6)                                  │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌──────────────────────┐         ┌───────────────────────┐           │
│  │   Vue 1: RECHERCHE   │  ◄──►   │   Vue 2: CHATBOT     │           │
│  │                      │         │                       │           │
│  │  ┌──────────────┐   │         │  ┌────────────────┐  │           │
│  │  │ Champ search │   │         │  │ Messages chat  │  │           │
│  │  └──────────────┘   │         │  └────────────────┘  │           │
│  │                      │         │                       │           │
│  │  ┌──────────────┐   │         │  ┌────────────────┐  │           │
│  │  │ Résultats    │   │         │  │ Champ input    │  │           │
│  │  │ avec ☐       │   │         │  └────────────────┘  │           │
│  │  └──────────────┘   │         │                       │           │
│  │                      │         │                       │           │
│  │  [Continuer →]       │         │  [← Retour]           │           │
│  └──────────────────────┘         └───────────────────────┘           │
│                                                                          │
│  ┌──────────────────────────────────────────────────┐                  │
│  │          ⚙️  Settings Dialog                      │                  │
│  │  • Choix LLM (Ollama/OpenAI/Anthropic)          │                  │
│  │  • Configuration (URL, API key, modèle)         │                  │
│  │  • Paramètres (température, max_tokens)         │                  │
│  └──────────────────────────────────────────────────┘                  │
└─────────────────────────────────────────────────────────────────────────┘

                        │                         │
                        ▼                         ▼

┌────────────────────────────┐    ┌──────────────────────────────────────┐
│     MODULE RECHERCHE       │    │         MODULE RAG                   │
├────────────────────────────┤    ├──────────────────────────────────────┤
│                            │    │                                      │
│  ┌──────────────────────┐ │    │  ┌────────────────────────────────┐ │
│  │ DuckDuckGo Client    │ │    │  │      LangGraph Pipeline        │ │
│  │                      │ │    │  │                                │ │
│  │  • search_web()      │ │    │  │  Query                         │ │
│  │  • get_results()     │ │    │  │    │                           │ │
│  └──────────────────────┘ │    │  │    ▼                           │ │
│                            │    │  │  ┌──────────────┐             │ │
│  ┌──────────────────────┐ │    │  │  │  Retriever   │             │ │
│  │ Web Scraper          │ │    │  │  └──────┬───────┘             │ │
│  │                      │ │    │  │         │                      │ │
│  │  • Trafilatura       │ │    │  │         ▼                      │ │
│  │  • BeautifulSoup     │ │    │  │  ┌──────────────┐             │ │
│  │  • extract_content() │ │    │  │  │  Reranker    │             │ │
│  └──────────────────────┘ │    │  │  └──────┬───────┘             │ │
│                            │    │  │         │                      │ │
└────────────────────────────┘    │  │         ▼                      │ │
                                  │  │  ┌──────────────┐             │ │
                                  │  │  │   Grader     │             │ │
                                  │  │  └──────┬───────┘             │ │
                                  │  │         │                      │ │
                                  │  │         ▼                      │ │
                                  │  │  ┌──────────────┐             │ │
                                  │  │  │  Generator   │             │ │
                                  │  │  └──────────────┘             │ │
                                  │  │         │                      │ │
                                  │  │         ▼                      │ │
                                  │  │     Answer                     │ │
                                  │  └────────────────────────────────┘ │
                                  └──────────────────────────────────────┘

                        │                         │
                        ▼                         ▼

┌────────────────────────────┐    ┌──────────────────────────────────────┐
│    MODULE INDEXATION       │    │        MODULE SERVICES               │
├────────────────────────────┤    ├──────────────────────────────────────┤
│                            │    │                                      │
│  ┌──────────────────────┐ │    │  ┌────────────────────────────────┐ │
│  │ Document Processor   │ │    │  │      Vector Store              │ │
│  │                      │ │    │  │                                │ │
│  │  • Cleaning          │ │    │  │  ┌──────────────────────────┐ │ │
│  │  • Chunking          │ │    │  │  │  FAISS (default)         │ │ │
│  │    - Size: 1000      │ │    │  │  │                          │ │ │
│  │    - Overlap: 200    │ │    │  │  │  • add_documents()       │ │ │
│  └──────────────────────┘ │    │  │  │  • search()              │ │ │
│                            │    │  │  │  • clear()               │ │ │
│  ┌──────────────────────┐ │    │  │  └──────────────────────────┘ │ │
│  │ Indexer              │ │    │  │                                │ │
│  │                      │ │    │  │  [Interface abstraite pour     │ │
│  │  • Orchestration     │◄┼────┼──┤   changer de vector store]     │ │
│  │  • Pipeline          │ │    │  └────────────────────────────────┘ │
│  └──────────────────────┘ │    │                                      │
│                            │    │  ┌────────────────────────────────┐ │
└────────────────────────────┘    │  │      Embeddings                │ │
                                  │  │                                │ │
                                  │  │  ┌──────────────────────────┐ │ │
                                  │  │  │ Sentence Transformers    │ │ │
                                  │  │  │ (all-MiniLM-L6-v2)       │ │ │
                                  │  │  │                          │ │ │
                                  │  │  │  • encode()              │ │ │
                                  │  │  │  • batch processing      │ │ │
                                  │  │  └──────────────────────────┘ │ │
                                  │  │                                │ │
                                  │  │  [Interface abstraite]         │ │
                                  │  └────────────────────────────────┘ │
                                  │                                      │
                                  │  ┌────────────────────────────────┐ │
                                  │  │      LLM Clients               │ │
                                  │  │                                │ │
                                  │  │  ┌──────────────────────────┐ │ │
                                  │  │  │ Ollama (local)           │ │ │
                                  │  │  └──────────────────────────┘ │ │
                                  │  │  ┌──────────────────────────┐ │ │
                                  │  │  │ OpenAI                   │ │ │
                                  │  │  └──────────────────────────┘ │ │
                                  │  │  ┌──────────────────────────┐ │ │
                                  │  │  │ Anthropic                │ │ │
                                  │  │  └──────────────────────────┘ │ │
                                  │  │                                │ │
                                  │  │  [Interface abstraite]         │ │
                                  │  └────────────────────────────────┘ │
                                  └──────────────────────────────────────┘

                                            │
                                            ▼

┌─────────────────────────────────────────────────────────────────────────┐
│                         CONFIGURATION & UTILS                           │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌──────────────────────┐  ┌──────────────┐  ┌──────────────────────┐ │
│  │ Config Manager       │  │   Logger     │  │   Exceptions         │ │
│  │                      │  │              │  │                      │ │
│  │  • YAML loading      │  │  • Console   │  │  • SearchError       │ │
│  │  • Default + User    │  │  • File      │  │  • ScrapingError     │ │
│  │  • Env vars          │  │  • Levels    │  │  • LLMError          │ │
│  │  • get/set values    │  │              │  │  • VectorStoreError  │ │
│  └──────────────────────┘  └──────────────┘  └──────────────────────┘ │
│                                                                          │
│  Config file locations:                                                 │
│  • Default: config/default_config.yaml                                  │
│  • User:    ~/.rag-browser/user_config.yaml                         │
│  • Env:     .env (API keys)                                             │
└─────────────────────────────────────────────────────────────────────────┘
```

## Flux de données

### 1. Recherche → Indexation

```
User Input
    │
    ▼
DuckDuckGo Search
    │
    ▼
[Résultats 1..20]
    │
    ▼
User Selection (max 5)
    │
    ▼
Web Scraping (parallèle)
    │
    ├─► trafilatura (extraction)
    │
    ▼
Raw HTML → Clean Text
    │
    ▼
Document Processor
    │
    ├─► Cleaning
    ├─► Chunking (1000 tokens, overlap 200)
    │
    ▼
[Chunks 1..N]
    │
    ▼
Sentence Transformer
    │
    ├─► Embeddings (vectors)
    │
    ▼
FAISS Index
    │
    ▼
Ready for RAG!
```

### 2. Question → Réponse (RAG Pipeline)

```
User Question
    │
    ▼
Embedding (query)
    │
    ▼
FAISS Search (top-k=10)
    │
    ▼
[Retrieved Chunks]
    │
    ▼
Reranker (by score)
    │
    ▼
[Top 5 chunks]
    │
    ▼
Grader (threshold > 0.7)
    │
    ├─► Relevant? YES ──┐
    │                   │
    └─► Relevant? NO ───┼─► Fallback Response
                        │
                        ▼
                   [Context]
                        │
                        ▼
                  LLM Generator
                  (+ System Prompt)
                        │
                        ▼
                    Answer
                        │
                        ▼
                   User Display
```

## Technologies par couche

```
┌─────────────────────────────────────────────────┐
│ UI Layer          │ PySide6 (Qt for Python)     │
├─────────────────────────────────────────────────┤
│ Search Layer      │ duckduckgo-search           │
│                   │ trafilatura, BeautifulSoup  │
│                   │ requests                    │
├─────────────────────────────────────────────────┤
│ RAG Layer         │ LangChain, LangGraph        │
├─────────────────────────────────────────────────┤
│ Indexing Layer    │ Custom Document Processor   │
├─────────────────────────────────────────────────┤
│ Services Layer    │ FAISS (vector store)        │
│                   │ Sentence Transformers       │
│                   │ OpenAI SDK                  │
│                   │ Anthropic SDK               │
│                   │ requests (Ollama)           │
├─────────────────────────────────────────────────┤
│ Config Layer      │ PyYAML, python-dotenv       │
│ Utils Layer       │ logging, custom exceptions  │
├─────────────────────────────────────────────────┤
│ Dev Tools         │ pytest, black, ruff, uv     │
└─────────────────────────────────────────────────┘
```

## Principe de conception

### Modularité
- Chaque module a une responsabilité unique
- Interfaces abstraites pour flexibilité
- Couplage faible entre modules

### Extensibilité
- Facile d'ajouter un nouveau vector store
- Facile d'ajouter un nouveau LLM provider
- Facile d'ajouter un nouveau type de source

### Testabilité
- Tests unitaires pour chaque module
- Fixtures pytest réutilisables
- Mocking facile grâce aux interfaces

### Maintenabilité
- Code formaté automatiquement
- Lint avec ruff
- Documentation inline
- Type hints

---

**Légende:**
- `┌─┐` : Composant / Module
- `│▼│` : Flux de données
- `◄─►` : Communication bidirectionnelle
- `├──►` : Branchement conditionnel
