def split_text(text: str, chunk_size: int = 700, overlap: int = 100) -> list[str]:
    if not text:
        return []

    clean_text = text.strip()
    if not clean_text:
        return []

    chunks = []
    start = 0
    text_length = len(clean_text)

    while start < text_length:
        end = start + chunk_size
        chunk = clean_text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        start = end - overlap

    return chunks
