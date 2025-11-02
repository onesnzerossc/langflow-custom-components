import os
import base64

from loguru import logger

from langflow.custom import Component
from langflow.io import Output, MessageTextInput
from langflow.schema import Data

class ImageToBase64ConverterComponent(Component):
    """
    Reads a local image file and converts it into both a Base64 encoded Data URI 
    (e.g., data:image/png;base64,...) and a raw Base64 string.
    """
    
    display_name: str = "Local Image to Base64"
    description: str = "Reads an image file and outputs its full Base64 Data URI and the raw Base64 string."
    icon = "image"
    
    inputs = [
        MessageTextInput(
            name="image_path",
            display_name="Local Image Path",
            info="The local file system path to the image (e.g., /home/user/image.png).",
            required=True,
        ),
    ]

    # output definitions
    outputs = [
        Output(
            display_name="Raw Base64 String",
            name="base64_string", # This name MUST match a key in the returned dict
            method="convert_image",
        ),
        Output(
            display_name="Base64 Data URI",
            name="data_uri", # This name MUST match a key in the returned dict
            method="convert_image",
        ),
    ]
    
    def convert_image(self) -> Data:
        """
        Converts a local image file to both a full Base64 Data URI
        and a raw Base64 string.
        """
        
        if not self.image_path:
            raise ValueError("Image path cannot be empty.")
            
        if not os.path.exists(self.image_path):
            raise FileNotFoundError(f"Image file not found at path: {self.image_path}")
            
        try:
            # determine the MIME type from the file extension
            ext = os.path.splitext(self.image_path)[1].lower().lstrip('.')
            
            # common image MIME types
            mime_types = {
                'png': 'image/png',
                'jpg': 'image/jpeg',
                'jpeg': 'image/jpeg',
                'gif': 'image/gif',
                'webp': 'image/webp',
                'bmp': 'image/bmp',
                'svg': 'image/svg+xml'
            }
            
            # fallback to a common type if extension is unknown
            mime_type = mime_types.get(ext, 'image/octet-stream')
            
            # read the image file in binary mode
            with open(self.image_path, "rb") as image_file:
                binary_data = image_file.read()
                
            # encode the binary data to a base64 string
            base64_encoded_data = base64.b64encode(binary_data).decode("utf-8")

            # construct the full Data URI
            data_uri = f"data:{mime_type};base64,{base64_encoded_data}"

            logger.info(f"Successfully converted image at {self.image_path} to Base64.")
            
            # return a dictionary mapping output names to their values
            return Data(data={
                "data_uri": data_uri,
                "base64_string": base64_encoded_data
            })
            
        except Exception as e:
            raise RuntimeError(f"An error occurred during Base64 conversion: {e}")