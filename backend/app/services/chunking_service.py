import re
from dataclasses import dataclass


@dataclass(frozen=True)
class PageText:
    page: int
    text: str


@dataclass(frozen=True)
class TextChunk:
    page: int
    paragraph_index: int
    text: str


class ChunkingService:
    def __init__(self, max_chars: int = 900):
        self.max_chars = max_chars

    def chunk_pages(self, pages: list[PageText]) -> list[TextChunk]:
        chunks: list[TextChunk] = []
        for page in pages:
            paragraphs = [item.strip() for item in re.split(r"\n\s*\n|\n(?=[A-Z][A-Za-z ]+:)", page.text) if item.strip()]
            buffer = ""
            para_index = 0
            for paragraph in paragraphs:
                paragraph = re.sub(r"[ \t]+", " ", paragraph).strip()
                if not buffer:
                    buffer = paragraph
                elif len(buffer) + len(paragraph) + 2 <= self.max_chars:
                    buffer = f"{buffer}\n{paragraph}"
                else:
                    chunks.append(TextChunk(page=page.page, paragraph_index=para_index, text=buffer))
                    para_index += 1
                    buffer = paragraph
            if buffer:
                chunks.append(TextChunk(page=page.page, paragraph_index=para_index, text=buffer))
        return chunks
