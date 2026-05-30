"""OpenAI vision-based PDF data extraction using structured outputs."""

import openai
import logging
from typing import List, Dict, Optional
from openai.types.chat import ChatCompletion
from openai import OpenAI
from ..models.batch_record import BatchRecord
from ..config.openai_config import OPENAI_CONFIG, VISION_EXTRACTION_PROMPT, ERROR_CONFIG

logger = logging.getLogger(__name__)

class OpenAIVisionExtractor:
    """Extractor class for vision-based PDF data extraction."""

    def __init__(self):
        """Initialize the OpenAI client with API key."""
        self.client = OpenAI(api_key=OPENAI_CONFIG['api_key'])
        logger.info("OpenAI client initialized")

    def extract_from_images(self, images: List[Dict[str, str]]) -> Optional[BatchRecord]:
        """Extract structured data from PDF images using OpenAI vision model.

        Args:
            images: List of dictionaries containing base64 image data

        Returns:
            BatchRecord object with extracted data, or None if extraction fails
        """
        if not images:
            logger.error("No images provided for extraction")
            return None

        # Use the first image (assuming batch data is on first page)
        first_image = images[0]

        try:
            logger.info(f"Extracting data from page {first_image['page_number']}")

            # Prepare the vision request with structured output
            response = self.client.beta.chat.completions.parse(
                model=OPENAI_CONFIG['model'],
                temperature=OPENAI_CONFIG['temperature'],
                max_tokens=OPENAI_CONFIG['max_tokens'],
                messages=[
                    {
                        "role": "system",
                        "content": VISION_EXTRACTION_PROMPT
                    },
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Extract batch record data from this PDF page"
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{first_image['image_data']}"
                                }
                            }
                        ]
                    }
                ],
                response_format=BatchRecord
            )

            # Extract the structured output
            batch_record = response.choices[0].message.parsed
            logger.info("Successfully extracted batch record data")
            return batch_record

        except Exception as e:
            logger.error(f"Error in OpenAI extraction: {str(e)}")
            return self._get_default_batch_record()

    def _get_default_batch_record(self) -> BatchRecord:
        """Get a default batch record with fallback values.

        Returns:
            BatchRecord with default values
        """
        logger.warning("Using default values due to extraction failure")
        return BatchRecord(
            batch_id="UNKNOWN",
            temperature=ERROR_CONFIG['default_values']['temperature'],
            humidity=ERROR_CONFIG['default_values']['humidity'],
            ph_value=ERROR_CONFIG['default_values']['ph_value'],
            light_intensity=ERROR_CONFIG['default_values']['light_intensity'],
            operator_notes="Extraction failed, using default values",
            signature=None
        )

def extract_batch_data(pdf_path: str) -> Optional[BatchRecord]:
    """Convenience function to extract batch data from PDF file.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        BatchRecord object with extracted data, or None if extraction fails
    """
    try:
        from .pdf_to_image import pdf_to_base64_images

        # Convert PDF to images
        images = pdf_to_base64_images(pdf_path)

        if not images:
            logger.error("No images extracted from PDF")
            return None

        # Extract data using OpenAI vision
        extractor = OpenAIVisionExtractor()
        return extractor.extract_from_images(images)

    except Exception as e:
        logger.error(f"Error in batch data extraction: {str(e)}")
        return None