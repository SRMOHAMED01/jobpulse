from src.transform import clean


def fake_jobs():
    return [
        {"id": 1, "title": " Data Engineer ", "company_name": "Acme", "category": "data",
         "candidate_required_location": "Worldwide", "salary": "", "publication_date": "2026-10-01T10:00:00",
         "url": "http://x/1", "tags": ["python", "spark"]},
        {"id": 1, "title": "Data Engineer", "company_name": "Acme", "category": "data",
         "candidate_required_location": "Worldwide", "salary": "", "publication_date": "2026-10-01T10:00:00",
         "url": "http://x/1", "tags": ["python", "spark"]},   # doublon
        {"id": 2, "title": None, "company_name": "Beta", "category": "data",
         "candidate_required_location": "France", "salary": "50k", "publication_date": "2026-10-02T10:00:00",
         "url": "http://x/2", "tags": []},                    # titre manquant
    ]


def test_doublons_supprimes():
    assert len(clean(fake_jobs())) == 1


def test_titre_nettoye():
    assert clean(fake_jobs()).loc[0, "title"] == "Data Engineer"


def test_salaire_vide_remplace():
    assert clean(fake_jobs()).loc[0, "salary"] == "non précisé"


def test_tags_en_texte():
    assert clean(fake_jobs()).loc[0, "tags"] == "python,spark"
