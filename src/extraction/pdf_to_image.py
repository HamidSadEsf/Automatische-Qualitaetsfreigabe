"""PDF to image converter for vision-based processing."""

import base64
import fitz  # PyMuPDF
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

def pdf_to_base64_images(pdf_path: str, max_pages: int = 10) -> List[Dict[str, str]]:
    """Convert PDF pages to base64 encoded images.

    Args:
        pdf_path: Path to the PDF file
        max_pages: Maximum number of pages to process

    Returns:
        List of dictionaries containing page number and base64 image data

    Raises:
        ValueError: If PDF cannot be opened or processed
    """
    try:
        # Open the PDF file
        doc = fitz.open(pdf_path)
        logger.info(f"Opened PDF with {doc.page_count} pages")

        images = []

        # Process each page up to max_pages
        for page_num in range(min(doc.page_count, max_pages)):
            page = doc.load_page(page_num)

            # Render page to image (PNG format)
            pix = page.get_pixmap(dpi=300)  # High resolution for OCR

            # Convert to base64
            img_bytes = pix.tobytes(output="png")
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')

            images.append({
                'page_number': page_num + 1,
                'image_data': img_base64,
                'width': pix.width,
                'height': pix.height,
                'dpi': 300
            })

            logger.debug(f"Processed page {page_num + 1}: {pix.width}x{pix.height} at {pix.width/100} DPI")

        doc.close()
        logger.info(f"Successfully converted {len(images)} pages to base64 images")
        return images

    except Exception as e:
        logger.error(f"Error processing PDF: {str(e)}")
        raise ValueError(f"PDF processing failed: {str(e)}")

def get_pdf_info(pdf_path: str) -> Dict:
    """Get basic information about the PDF file.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        Dictionary containing PDF metadata
    """
    try:
        doc = fitz.open(pdf_path)
        info = {
            'page_count': doc.page_count,
            'title': doc.metadata.get('title', ''),
            'author': doc.metadata.get('author', ''),
            'creator': doc.metadata.get('creator', ''),
            'subject': doc.metadata.get('subject', ''),
        }
        doc.close()
        return info
    except Exception as e:
        logger.error(f"Error getting PDF info: {str(e)}")
        return {'error': str(e)}