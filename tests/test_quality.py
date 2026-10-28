import hashlib
from src import quality


def test_compute_hash_consistent():
    job = {"title": "Data Engineer", "company_name": "Acme", "url": "http://x/1", "candidate_required_location": "Paris"}
    h1 = quality.compute_hash(job)
    h2 = quality.compute_hash(job)
    assert h1 == h2
    assert len(h1) == 64


def test_compute_hash_case_insensitive():
    job1 = {"title": "Data Engineer", "company_name": "ACME", "url": "http://x/1", "candidate_required_location": "Paris"}
    job2 = {"title": "data engineer", "company_name": "acme", "url": "http://x/1", "candidate_required_location": "paris"}
    assert quality.compute_hash(job1) == quality.compute_hash(job2)


def test_validate_job_valid():
    job = {"title": "Data Engineer", "company_name": "Acme", "id": 1, "url": "http://x/1"}
    is_valid, reasons = quality.validate_job(job)
    assert is_valid is True
    assert reasons == []


def test_validate_job_invalid():
    job = {"title": None, "company_name": "", "id": None, "url": ""}
    is_valid, reasons = quality.validate_job(job)
    assert is_valid is False
    assert "missing_title" in reasons
    assert "missing_company_name" in reasons
    assert "missing_id" in reasons
    assert "missing_url" in reasons
