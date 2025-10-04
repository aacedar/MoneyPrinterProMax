from __future__ import annotations

import json
import re
from typing import Any, Dict, List

import requests
from loguru import logger
from openai import AzureOpenAI, OpenAI
from openai.types.chat import ChatCompletion

from .base import LLMProvider


def _require(settings: Dict[str, Any], keys: List[str]):
    for k in keys:
        if not settings.get(k):
            raise ValueError(f"missing required setting: {k}")


class OpenAIProvider(LLMProvider):
    def chat(self, messages: List[Dict[str, str]]) -> str:
        _require(self.settings, ["api_key", "model_name", "base_url"])
        client = OpenAI(api_key=self.settings["api_key"], base_url=self.settings["base_url"])
        resp = client.chat.completions.create(model=self.settings["model_name"], messages=messages)
        if isinstance(resp, ChatCompletion):
            return self._format_output(resp.choices[0].message.content)
        raise RuntimeError("invalid openai response")


class AzureOpenAIProvider(LLMProvider):
    def chat(self, messages: List[Dict[str, str]]) -> str:
        _require(self.settings, ["api_key", "model_name", "base_url", "api_version"])
        client = AzureOpenAI(
            api_key=self.settings["api_key"],
            api_version=self.settings.get("api_version", "2024-02-15-preview"),
            azure_endpoint=self.settings["base_url"],
        )
        resp = client.chat.completions.create(model=self.settings["model_name"], messages=messages)
        if isinstance(resp, ChatCompletion):
            return self._format_output(resp.choices[0].message.content)
        raise RuntimeError("invalid azure response")


class OllamaProvider(LLMProvider):
    def chat(self, messages: List[Dict[str, str]]) -> str:
        base_url = self.settings.get("base_url") or "http://localhost:11434/v1"
        settings = {
            "api_key": self.settings.get("api_key") or "ollama",
            "model_name": self.settings.get("model_name"),
            "base_url": base_url,
        }
        _require(settings, ["model_name"])  # base_url 已有默认
        client = OpenAI(api_key=settings["api_key"], base_url=settings["base_url"])
        resp = client.chat.completions.create(model=settings["model_name"], messages=messages)
        if isinstance(resp, ChatCompletion):
            return self._format_output(resp.choices[0].message.content)
        raise RuntimeError("invalid ollama response")


class MoonshotProvider(LLMProvider):
    def chat(self, messages: List[Dict[str, str]]) -> str:
        _require(self.settings, ["api_key", "model_name"])
        base_url = self.settings.get("base_url") or "https://api.moonshot.cn/v1"
        client = OpenAI(api_key=self.settings["api_key"], base_url=base_url)
        resp = client.chat.completions.create(model=self.settings["model_name"], messages=messages)
        if isinstance(resp, ChatCompletion):
            return self._format_output(resp.choices[0].message.content)
        raise RuntimeError("invalid moonshot response")


class DeepSeekProvider(LLMProvider):
    def chat(self, messages: List[Dict[str, str]]) -> str:
        _require(self.settings, ["api_key", "model_name"])
        base_url = self.settings.get("base_url") or "https://api.deepseek.com"
        client = OpenAI(api_key=self.settings["api_key"], base_url=base_url)
        resp = client.chat.completions.create(model=self.settings["model_name"], messages=messages)
        if isinstance(resp, ChatCompletion):
            return self._format_output(resp.choices[0].message.content)
        raise RuntimeError("invalid deepseek response")


class G4FProvider(LLMProvider):
    def chat(self, messages: List[Dict[str, str]]) -> str:
        import g4f

        model_name = self.settings.get("model_name") or "gpt-3.5-turbo-16k-0613"
        content = g4f.ChatCompletion.create(model=model_name, messages=messages)
        return self._format_output(content)


class PollinationsProvider(LLMProvider):
    def chat(self, messages: List[Dict[str, str]]) -> str:
        base_url = self.settings.get("base_url") or "https://text.pollinations.ai/openai"
        model_name = self.settings.get("model_name") or "openai-fast"
        payload: Dict[str, Any] = {"model": model_name, "messages": messages, "seed": 101}
        if self.settings.get("private"):
            payload["private"] = True
        if self.settings.get("referrer"):
            payload["referrer"] = self.settings.get("referrer")
        resp = requests.post(base_url, headers={"Content-Type": "application/json"}, json=payload)
        resp.raise_for_status()
        data = resp.json()
        if data and "choices" in data and len(data["choices"]) > 0:
            return self._format_output(data["choices"][0]["message"]["content"])
        raise RuntimeError("invalid pollinations response")


class QwenProvider(LLMProvider):
    def chat(self, messages: List[Dict[str, str]]) -> str:
        import dashscope
        from dashscope.api_entities.dashscope_response import GenerationResponse

        _require(self.settings, ["api_key", "model_name"])
        dashscope.api_key = self.settings["api_key"]
        response = dashscope.Generation.call(model=self.settings["model_name"], messages=messages)
        if isinstance(response, GenerationResponse) and response.status_code == 200:
            return self._format_output(response["output"]["text"])
        raise RuntimeError(f"invalid qwen response: {response}")


class GeminiProvider(LLMProvider):
    def chat(self, messages: List[Dict[str, str]]) -> str:
        import google.generativeai as genai

        _require(self.settings, ["api_key", "model_name"])
        genai.configure(api_key=self.settings["api_key"], transport="rest")
        model = genai.GenerativeModel(model_name=self.settings["model_name"], generation_config={"temperature": 0.5, "top_p": 1, "top_k": 1, "max_output_tokens": 2048})
        prompt = "\n\n".join([m.get("content", "") for m in messages if m.get("role") == "user"]) or messages[-1]["content"]
        try:
            resp = model.generate_content(prompt)
            candidates = resp.candidates
            text = candidates[0].content.parts[0].text
            return self._format_output(text)
        except Exception as e:
            logger.error(f"gemini error: {e}")
            raise


class CloudflareProvider(LLMProvider):
    def chat(self, messages: List[Dict[str, str]]) -> str:
        _require(self.settings, ["api_key", "model_name", "account_id"])
        url = f"https://api.cloudflare.com/client/v4/accounts/{self.settings['account_id']}/ai/run/{self.settings['model_name']}"
        resp = requests.post(url, headers={"Authorization": f"Bearer {self.settings['api_key']}"}, json={"messages": messages})
        data = resp.json()
        logger.info(data)
        return self._format_output(data["result"]["response"])


class ErnieProvider(LLMProvider):
    def chat(self, messages: List[Dict[str, str]]) -> str:
        _require(self.settings, ["api_key", "secret_key", "base_url"])
        token_resp = requests.post(
            "https://aip.baidubce.com/oauth/2.0/token",
            params={
                "grant_type": "client_credentials",
                "client_id": self.settings["api_key"],
                "client_secret": self.settings["secret_key"],
            },
        )
        access_token = token_resp.json().get("access_token")
        url = f"{self.settings['base_url']}?access_token={access_token}"
        payload = {
            "messages": messages,
            "temperature": 0.5,
            "top_p": 0.8,
            "penalty_score": 1,
            "disable_search": False,
            "enable_citation": False,
            "response_format": "text",
        }
        data = requests.post(url, headers={"Content-Type": "application/json"}, data=json.dumps(payload)).json()
        return self._format_output(data.get("result"))


