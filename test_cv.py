from app.services.pdf_service import PDFService
from app.services.cv_service import CVService


pdf_service = PDFService()
cv_service = CVService()


cv_text = pdf_service.extract_text(
    "uploads/sample_cv.pdf"
)

analysis = cv_service.analyze_cv(cv_text)

print(analysis)