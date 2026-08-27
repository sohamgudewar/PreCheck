from dataclasses import dataclass

from app.domain.models import ExtractedDocument


@dataclass(frozen=True)
class DocumentExtraction:
    document: ExtractedDocument
    extractor_name: str


class DocumentExtractor:
    def extract(self, document: ExtractedDocument) -> DocumentExtraction:
        raise NotImplementedError


class DocumentExtractionError(Exception):
    pass


class MockDocumentExtractor(DocumentExtractor):
    """Deterministic extractor for synthetic fixture documents."""

    def extract(self, document: ExtractedDocument) -> DocumentExtraction:
        if document.processing_status == "extraction_failed":
            raise DocumentExtractionError("Synthetic extraction failed")
        return DocumentExtraction(document=document, extractor_name="mock-fixture-extractor")
