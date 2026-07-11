"""
Base64 Image Test for Leaf Disease Detection
===========================================

This script demonstrates how to send base64 image data directly to the detector.
"""

import json
import sys,os
import base64
import io
from pathlib import Path
from PIL import Image

# Add the Leaf Disease directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "Leaf Disease"))

try:
    from main import LeafDiseaseDetector
except ImportError as e:
    print(f'{{"error": "Could not import LeafDiseaseDetector: {str(e)}"}}')
    sys.exit(1)


# Global cached detector instance to optimize initialization overhead
_detector_instance = None

def get_detector() -> LeafDiseaseDetector:
    """
    Retrieve or initialize a global cached instance of LeafDiseaseDetector.
    This avoids re-loading the environment variables and creating a new Groq client
    for every incoming request.
    """
    global _detector_instance
    if _detector_instance is None:
        _detector_instance = LeafDiseaseDetector()
    return _detector_instance


def preprocess_and_resize_image(image_bytes: bytes, max_size: int = 1024) -> bytes:
    """
    Preprocess and resize image in-memory to optimize request latency and token usage.
    
    - Scales down the image if its dimensions exceed max_size, maintaining aspect ratio.
    - Standardizes image format to RGB.
    - Compresses the image bytes using JPEG with a quality factor of 80.
    """
    try:
        if not image_bytes:
            return image_bytes
            
        img = Image.open(io.BytesIO(image_bytes))
        
        # Convert RGBA/P to standard RGB (required for JPEG encoding)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
            
        # Get current dimensions
        width, height = img.size
        
        # Resize if image exceeds limits
        if max(width, height) > max_size:
            if width > height:
                new_width = max_size
                new_height = int(height * (max_size / width))
            else:
                new_height = max_size
                new_width = int(width * (max_size / height))
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
        # Compress and save back to bytes
        output_bytes = io.BytesIO()
        img.save(output_bytes, format="JPEG", quality=80)
        return output_bytes.getvalue()
        
    except Exception as e:
        print(f"Warning: In-memory image optimization failed: {e}. Using original bytes.")
        return image_bytes


def test_with_base64_data(base64_image_string: str):
    """
    Test disease detection with base64 image data

    Args:
        base64_image_string (str): Base64 encoded image data
    """
    try:
        detector = get_detector()
        result = detector.analyze_leaf_image_base64(base64_image_string)
        print(json.dumps(result, indent=2))
        return result
    except Exception as e:
        print(f'{{"error": "{str(e)}"}}')
        return None


def convert_image_to_base64_and_test(image_bytes: bytes):
    """
    Convert image bytes to base64 and test it

    Args:
        image_bytes (bytes): Image data in bytes
    """
    try:
        if not image_bytes:
            print('{"error": "No image bytes provided"}')
            return None

        # Optimize the image in-memory before encoding to base64
        optimized_bytes = preprocess_and_resize_image(image_bytes)

        base64_string = base64.b64encode(optimized_bytes).decode('utf-8')
        print(f"Converted image to base64 ({len(base64_string)} characters)")
        return test_with_base64_data(base64_string)
    except Exception as e:
        print(f'{{"error": "{str(e)}"}}')
        return None


def main():
    """Test with base64 conversion"""
    image_path = Path("Media/brown-spot-4 (1).jpg")
    if not image_path.exists():
        print(f"Error: Test image not found at {image_path}")
        return

    with open(image_path, "rb") as f:
        image_bytes = f.read()
    convert_image_to_base64_and_test(image_bytes)


if __name__ == "__main__":
    main()
