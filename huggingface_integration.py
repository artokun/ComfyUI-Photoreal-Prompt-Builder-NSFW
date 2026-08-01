"""Hugging Face API helpers for prompt builder and image generation.

This module provides a lightweight wrapper around the Hugging Face Inference API
so prompt builders such as ComfyUI can send generated prompt text directly to
Hugging Face text or image models.

Example usage:
    from huggingface_integration import HuggingFaceClient

    client = HuggingFaceClient()
    image_path = client.generate_image(
        "a photorealistic portrait of a woman in a studio lighting setup",
        output_path="output.png",
    )
"""

import json
import os
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Union


class HuggingFaceAPIError(RuntimeError):
    """Raised when the Hugging Face Inference API returns an error."""


class HuggingFaceClient:
    """Lightweight Hugging Face inference client.

    The client uses the Hugging Face Inference API. Set your token with the
    HF_API_TOKEN environment variable or pass it explicitly as api_token.
    """

    DEFAULT_MODEL = "stabilityai/stable-diffusion-2"
    DEFAULT_TIMEOUT = 300

    def __init__(
        self,
        api_token: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        api_url: Optional[str] = None,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        self.api_token = api_token or os.environ.get("HF_API_TOKEN")
        if not self.api_token:
            raise ValueError(
                "Hugging Face API token not found. Set HF_API_TOKEN or pass api_token."
            )
        self.model = model
        self.api_url = api_url or f"https://api-inference.huggingface.co/models/{model}"
        self.timeout = timeout

    def _request(
        self,
        payload: Dict[str, Any],
        model_override: Optional[str] = None,
    ) -> Union[bytes, Dict[str, Any], List[Any]]:
        url = self.api_url
        if model_override is not None:
            url = f"https://api-inference.huggingface.co/models/{model_override}"

        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json",
        }
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(url, data=data, headers=headers, method="POST")

        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                content_type = response.getheader("content-type", "")
                body = response.read()
        except urllib.error.HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="replace")
            raise HuggingFaceAPIError(
                f"Hugging Face API error {exc.code}: {error_body}"
            ) from exc
        except urllib.error.URLError as exc:
            raise HuggingFaceAPIError(f"Hugging Face connection error: {exc.reason}") from exc

        if "application/json" in content_type:
            try:
                payload = json.loads(body.decode("utf-8"))
            except json.JSONDecodeError as exc:
                raise HuggingFaceAPIError(
                    "Unable to decode JSON response from Hugging Face API"
                ) from exc

            if isinstance(payload, dict) and payload.get("error"):
                raise HuggingFaceAPIError(payload["error"])
            return payload

        return body

    def generate_image(
        self,
        prompt: str,
        output_path: Optional[str] = "output.png",
        negative_prompt: Optional[str] = None,
        num_inference_steps: int = 28,
        guidance_scale: float = 7.5,
        height: int = 512,
        width: int = 512,
        model_override: Optional[str] = None,
    ) -> str:
        """Generate an image from prompt text and save it to disk.

        Returns the output_path of the saved image.
        """
        parameters: Dict[str, Any] = {
            "num_inference_steps": num_inference_steps,
            "guidance_scale": guidance_scale,
            "height": height,
            "width": width,
        }
        if negative_prompt is not None:
            parameters["negative_prompt"] = negative_prompt

        response = self._request(
            {"inputs": prompt, "parameters": parameters},
            model_override=model_override,
        )

        if not isinstance(response, (bytes, bytearray)):
            raise HuggingFaceAPIError(
                "Expected binary image response from Hugging Face image model"
            )

        if output_path is None:
            raise ValueError("output_path is required to save generated image")

        with open(output_path, "wb") as fp:
            fp.write(response)

        return output_path

    def generate_text(
        self,
        prompt: str,
        max_new_tokens: int = 128,
        temperature: float = 1.0,
        top_p: float = 0.9,
        model_override: Optional[str] = None,
    ) -> str:
        """Generate text from a prompt using a Hugging Face text model."""
        parameters = {
            "max_new_tokens": max_new_tokens,
            "temperature": temperature,
            "top_p": top_p,
        }

        response = self._request(
            {"inputs": prompt, "parameters": parameters},
            model_override=model_override,
        )

        if isinstance(response, list) and response:
            first = response[0]
            if isinstance(first, dict) and "generated_text" in first:
                return first["generated_text"]

        if isinstance(response, dict) and "generated_text" in response:
            return response["generated_text"]

        raise HuggingFaceAPIError(
            "Unexpected text response format from Hugging Face text model"
        )
