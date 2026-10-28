from unittest.mock import MagicMock, patch

from src import load


def test_get_client():
    with patch("src.load.boto3.client") as mock_client:
        load.get_client()
        mock_client.assert_called_once()


def test_ensure_bucket_exists():
    mock_client = MagicMock()
    mock_client.head_bucket.return_value = {}
    
    load.ensure_bucket(mock_client)
    mock_client.head_bucket.assert_called_once()
    mock_client.create_bucket.assert_not_called()


def test_ensure_bucket_creates():
    from botocore.exceptions import ClientError
    mock_client = MagicMock()
    error_response = {'Error': {'Code': '404', 'Message': 'Not Found'}}
    mock_client.head_bucket.side_effect = ClientError(error_response, "head_bucket")
    
    load.ensure_bucket(mock_client)
    mock_client.head_bucket.assert_called_once()
    mock_client.create_bucket.assert_called_once()
