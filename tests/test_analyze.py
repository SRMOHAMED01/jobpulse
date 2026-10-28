import pandas as pd

from src import analyze


def test_top_companies():
    df = pd.DataFrame({
        "company_name": ["Acme", "Acme", "Beta", "Gamma"]
    })
    result = analyze.top_companies(df, n=2)
    assert len(result) == 2
    assert result.iloc[0]["company"] == "Acme"
    assert result.iloc[0]["nb_offres"] == 2


def test_top_skills():
    df = pd.DataFrame({
        "tags": ["python,spark", "python,sql", "spark"]
    })
    result = analyze.top_skills(df, n=2)
    assert result.iloc[0]["skill"] == "python"
    assert result.iloc[0]["nb_offres"] == 2


def test_top_locations():
    df = pd.DataFrame({
        "candidate_required_location": ["Paris", "Paris", "Lyon"]
    })
    result = analyze.top_locations(df, n=2)
    assert result.iloc[0]["location"] == "Paris"
    assert result.iloc[0]["nb_offres"] == 2
