import os
import base64
import requests
import datetime
from pathlib import Path
from typing import Optional
from loguru import logger

from langflow.custom import Component
from langflow.io import SecretStrInput, StrInput, Output, MessageTextInput
from langflow.schema import Data


class GoogleGeminiComponent(Component):    
    display_name: str = "Generate Image(Gemini)"
    description: str = "Calls the Gemini API (gemini-2.5-flash-image) for a generation prompt and saves the result as an image."
    icon: str = "image"
    name: str = "GoogleGemini"
    
    # input Definitions
    inputs = [
        MessageTextInput(
            name="prompt",
            display_name="Image Prompt",
            info="The text prompt to generate the image (received as a Message type).",
            required=True,
        ),
        # using SecretStrInput for secure api key Handling
        SecretStrInput(
            name="api_key",
            display_name="Google API Key",
            info="Your Google AI Studio API Key. Leave empty to use GEMINI_API_KEY or LANGFLOW_GOOGLE_API_KEY environment variables.",
            required=False,
            # The 'show' and 'real_time_refresh' parameters you provided are valid!
            show=True, 
            real_time_refresh=True, 
        ),
        StrInput(
            name="output_directory",
            display_name="Output Directory",
            info="The filename to save the image (e.g., 'output.png').",
            value="tmp/ai_media",
            required=True,
        ),
    ]

    # output definitions
    outputs = [
        Output(
            display_name="Generated Image File",
            name="image_file",
            method="generate_and_save_image",
        ),
    ]

    # core Logic Method
    def generate_and_save_image(self) -> Data:
        """
        Calls the Gemini API, extracts the Base64 image data, and saves it to a file.
        """
        
        # 1. api key check                
        if self.api_key:
            api_key = self.api_key

        if not api_key:
            raise ValueError("Google API Key not provided. Set it in the component or as an environment variable.")
        
        # 2. extract inputs
        prompt = self.prompt
        output_directory = self.output_directory
        
        # 3. setup api request
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent"        
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": api_key 
        }        
        payload = {
            "contents": [{
                "parts": [
                    {"text": prompt}
                ]
            }]
        }
        
        self.status = f"calling gemini api with prompt: '{prompt[:40]}...'"
        
        # 4. call api with logging and error checking
        try:            
            logger.info(f"Making POST request to {url} with prompt length {len(prompt)}")
            response = requests.post(url, json=payload, headers=headers, timeout=60)
            
            logger.info(f"API Response Status Code: {response.status_code}")

            # raises an HTTPError for 4xx or 5xx status codes
            response.raise_for_status() 
            
            logger.info("API call successful (Status 2xx). Starting data extraction.")
            
            response_data = response.json()
            
        except requests.exceptions.HTTPError as http_err:
            # this handles 4xx (Client Error) or 5xx (Server Error) responses
            error_details = f"HTTP Error: {http_err}. Response Text: {http_err.response.text[:200]}..."
            self.status = "API Request Failed (HTTP Error)."
            logger.error(error_details)
            raise Exception(f"Image generation failed: {error_details}")
            
        except requests.exceptions.RequestException as req_err:
            # this handles network issues, timeouts, DNS errors, etc.
            error_details = f"Request Error: {req_err}"
            self.status = "API Request Failed (Network/Connection Error)."
            logger.error(error_details)
            raise Exception(f"Image generation failed: {error_details}")
            
        except Exception as e:
            # catch all other exceptions during API call (e.g., JSON decoding issue)
            self.status = f"API Request Failed: {type(e).__name__}."
            logger.error(f"Unexpected error during API call: {e}")
            raise Exception(f"Image generation failed: {e}")
        
        # 5. extract base64 image data
        try:
            # check for candidates being empty (often indicates a safety block on the prompt)
            if not response_data.get('candidates'):
                # extract prompt feedback for detailed safety reasons
                feedback = response_data.get('promptFeedback', {}).get('blockReason', 'UNKNOWN_BLOCK_REASON')
                self.status = f"Prompt blocked by safety filter. Reason: {feedback}"
                logger.warning(self.status)
                # we can't proceed without an image, so raise an error
                raise ValueError(f"Image generation failed: Prompt blocked by safety filters. Feedback: {feedback}")
                
            # if candidates exist, try to find the image part
            parts = response_data['candidates'][0]['content']['parts']
            
            # find the part containing the image data ('inlineData')
            image_part = next((part for part in parts if part.get('inlineData')), None)

            if not image_part:
                # this often happens if the output itself was blocked (response filter)
                returned_text = parts[0].get('text', 'No image or text part found.')
                self.status = "API succeeded but did not return image data (Output blocked?)."
                logger.warning(f"Response: {returned_text[:100]}...")
                raise ValueError("Model did not return image data. Check prompt for output safety block.")
            
            image_base64 = image_part['inlineData']['data']
            logger.debug("Successfully extracted Base64 image data.") 

        except (KeyError, IndexError, ValueError) as e:
            self.status = "**Failed to parse image from API response.**"
            logger.error(f"Error during data extraction: {e}")
            raise Exception(f"Image generation failed during data extraction: {e}")
        
        # 6. decode image data and save to file
        try:
            # decode image data
            image_binary_data = base64.b64decode(image_base64)
            
            # generate file name with timestamp(est)
            now = datetime.datetime.now()
            timestamp_str = now.strftime("%Y%m%d%H%M%S") # example: 20251101173302            
            output_filename = f"daily_news_digest_tech_article_{timestamp_str}.png" # example: daily_news_digest_tech_article_20251101173302.png
            
            # build the final path object
            final_path = Path(output_directory) / output_filename
            
            # ensure the directory exists
            final_path.parent.mkdir(parents=True, exist_ok=True) 
            
            # write image data to file
            with open(final_path, 'wb') as f:
                f.write(image_binary_data)
            
            absolute_path = str(final_path.resolve())
            self.status = f"Image successfully saved to: {absolute_path}"
            logger.success(f"Image saved to {absolute_path}")

            # 7. return the file path in a langflow data object
            return Data(data={"file_path": absolute_path})
            
        except Exception as e:
            self.status = "**Error saving the image file.**"
            logger.error(f"Failed to decode or save image file: {e}")
            raise Exception(f"Image generation failed during file saving: {e}")