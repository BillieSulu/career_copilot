from app.services.document_service import DocumentService


def test_document_service_exists():
    service = DocumentService()

    assert service is not None