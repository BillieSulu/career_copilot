import os
import uuid

from fastapi import HTTPException, UploadFile

from app.core.config import MAX_FILE_SIZE_MB
from app.services.pdf_service import PDFService


class DocumentService:

    def __init__(self):
        self.pdf_service = PDFService()

    async def process_pdf(self, file: UploadFile) -> tuple[str, str]:

        if file.content_type != "application/pdf":
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are supported."
            )

        file_data = await file.read()

        if not file_data:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty."
            )

        max_file_size = MAX_FILE_SIZE_MB * 1024 * 1024

        if len(file_data) > max_file_size:
            raise HTTPException(
                status_code=400,
                detail="File size must not exceed 5 MB."
            )

        os.makedirs("uploads", exist_ok=True)

        safe_filename = f"{uuid.uuid4()}.pdf"

        file_path = os.path.join(
            "uploads",
            safe_filename
        )

        try:
            with open(file_path, "wb") as buffer:
                buffer.write(file_data)

            text = self.pdf_service.extract_text(
                file_path
            )

            if not text.strip():
                raise HTTPException(
                    status_code=400,
                    detail="Could not extract text from the PDF."
                )

            return safe_filename, text

        finally:
            if os.path.exists(file_path):
                os.remove(file_path)