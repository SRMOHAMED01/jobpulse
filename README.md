# JobPulse – Job Market Data Pipeline

Pipeline ETL qui récupère des offres d'emploi (API publique), les nettoie, les stocke et sort des indicateurs sur le marché.

```
API (Remotive) → extract.py → transform.py → load.py → analyze.py
                     │             │            │           │
                  Bronze         Silver     MinIO (S3)     Gold
                (JSON brut)   (CSV propre)  (data lake)  (KPI CSV)
                         ▲ orchestré par Airflow ▲
```

## Structure

```
jobpulse/
├── src/
│   ├── config.py        # chemins et paramètres (un seul endroit)
│   ├── extract.py       # 1. API -> data/bronze/*.json
│   ├── transform.py     # 2. Bronze -> data/silver/jobs_clean.csv
│   ├── load.py          # 3. Silver -> MinIO / S3
│   ├── analyze.py       # 4. Silver -> data/gold/*.csv (KPI)
│   └── pipeline.py      # lance les 4 étapes dans l'ordre
├── dags/
│   └── jobpulse_dag.py  # DAG Airflow (extract >> transform >> load >> analyze)
├── tests/
│   └── test_transform.py
├── data/
│   ├── bronze/          # données brutes, jamais modifiées
│   ├── silver/          # données nettoyées
│   └── gold/            # tables d'analyse / KPI
├── infrastructure/
│   └── docker-compose.yml   # MinIO (S3 local)
├── docs/
│   └── architecture.md
├── .env.example
├── .gitignore
└── requirements.txt
```

## Démarrage

Python 3.11 est requis pour les dépendances Spark et Delta Lake.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
pip install -e ".[dev]"
Copy-Item .env.example .env

# lancer MinIO (stockage S3 local) - optionnel au début
docker compose -f infrastructure/docker-compose.yml up -d

# lancer tout le pipeline
python -m src.pipeline

# lancer les tests
pytest
```

Installer les fonctionnalités optionnelles uniquement lorsque nécessaires :

```powershell
pip install -e ".[api]"
pip install -e ".[postgres]"
pip install -e ".[dbt]"
pip install -e ".[kafka]"
pip install -e ".[scrapy]"
pip install -e ".[spark]"
```

## Pourquoi Bronze / Silver / Gold ?

- **Bronze** : données brutes, telles que reçues. Si on fait une erreur plus tard, on peut tout refaire.
- **Silver** : données nettoyées (types corrects, doublons supprimés).
- **Gold** : résultats prêts à lire (top compétences, top entreprises...).

## Roadmap

1. Version simple (ce dépôt) : Requests + Pandas + MinIO
2. Ajouter Airflow (DAG déjà prêt dans `dags/`)
3. Ajouter tests qualité + détection des doublons
4. Ajouter dbt + PostgreSQL pour la couche Gold
5. Ajouter Scrapy (2e source), puis Azure/Spark seulement si nécessaire
