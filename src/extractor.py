import os
import PyPDF2

def extract_text_from_txt(filepath: str) -> str:
    """Read a simple text or markdown file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return ""

def extract_text_from_pdf(filepath: str, max_pages: int = 5) -> str:
    """
    Read up to `max_pages` of a PDF file. 
    This directly handles our "Big PDF" edge case!
    """
    text = ""
    try:
        with open(filepath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            
            # 1. Grab metadata first
            if reader.metadata:
                title = reader.metadata.get('/Title', os.path.basename(filepath))
                text += f"Document Title: {title}\n"
                
            # 2. Extract limited pages
            num_pages = len(reader.pages)
            pages_to_read = min(num_pages, max_pages)
            
            for i in range(pages_to_read):
                page = reader.pages[i]
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
                    
    except Exception as e:
        print(f"Error reading PDF {filepath}: {e}")
    
    return text.strip()

def get_file_content(filepath: str) -> str:
    """Router function to extract text based on file extension."""
    
    # Simple size threshold (e.g., skip files > 20MB completely)
    if os.path.getsize(filepath) > 20 * 1024 * 1024:
        print(f"Skipping {filepath}: File too large.")
        return ""

    ext = os.path.splitext(filepath)[1].lower()
    if ext in ['.txt', '.md', '.csv', '.json']:
        return extract_text_from_txt(filepath)
    elif ext == '.pdf':
        return extract_text_from_pdf(filepath)
    else:
        # Ignore unsupported binaries (images, videos, etc)
        return ""
