from app.services.pdf_service import PDFService


def test_pdf_service_exists():
    service = PDFService()

    assert service is not None