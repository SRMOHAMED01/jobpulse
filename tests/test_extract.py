from unittest.mock import MagicMock, patch

from src import extract


def test_fetch_jobs_success():
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"jobs": [{"id": 1, "title": "Data Engineer"}]}
    
    with patch("src.extract.requests.get", return_value=mock_response) as mock_get:
        data = extract.fetch_jobs()
        assert data == {"jobs": [{"id": 1, "title": "Data Engineer"}]}
        mock_get.assert_called_once()
        mock_response.raise_for_status.assert_called_once()


def test_save_raw_creates_file(tmp_path, monkeypatch):
    from src import config
    monkeypatch.setattr(config, "BRONZE_DIR", tmp_path)
    
    data = {"jobs": [{"id": 1, "title": "Test"}]}
    path = extract.save_raw(data)
    
    assert path.exists()
    assert path.suffix == ".json"
    assert path.parent == tmp_path
