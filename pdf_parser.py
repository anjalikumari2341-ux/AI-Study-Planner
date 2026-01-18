"""PDF Parser utility for extracting text from syllabus documents."""

import PyPDF2
import io


def extract_text_from_pdf(pdf_file) -> str:
    """
    Extract text content from a PDF file.
    
    Args:
        pdf_file: File-like object or uploaded file from Streamlit
        
    Returns:
        Extracted text as string
    """
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text_content = []
        
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_content.append(page_text)
        
        return "\n".join(text_content)
    
    except Exception as e:
        raise ValueError(f"Error reading PDF: {str(e)}")


def extract_text_from_txt(txt_file) -> str:
    """
    Extract text content from a text file.
    
    Args:
        txt_file: File-like object or uploaded file from Streamlit
        
    Returns:
        Text content as string
    """
    try:
        content = txt_file.read()
        if isinstance(content, bytes):
            content = content.decode('utf-8')
        return content
    
    except Exception as e:
        raise ValueError(f"Error reading text file: {str(e)}")


def parse_uploaded_file(uploaded_file) -> str:
    """
    Parse uploaded file and extract text based on file type.
    
    Args:
        uploaded_file: Streamlit uploaded file object
        
    Returns:
        Extracted text content
    """
    filename = uploaded_file.name.lower()
    
    if filename.endswith('.pdf'):
        return extract_text_from_pdf(uploaded_file)
    elif filename.endswith('.txt'):
        return extract_text_from_txt(uploaded_file)
    else:
        raise ValueError("Unsupported file type. Please upload a PDF or TXT file.")
