import json
import logging
import re
from typing import List

from loguru import logger

from app.config import config
from app.services.llm_providers import ProviderFactory

_max_retries = 5


def _build_provider_settings() -> dict:
    provider = config.app.get("llm_provider", "openai")
    settings_map = {
        "openai": {
            "api_key": config.app.get("openai_api_key"),
            "model_name": config.app.get("openai_model_name"),
            "base_url": config.app.get("openai_base_url", "https://api.openai.com/v1"),
        },
        "azure": {
            "api_key": config.app.get("azure_api_key"),
            "model_name": config.app.get("azure_model_name"),
            "base_url": config.app.get("azure_base_url"),
            "api_version": config.app.get("azure_api_version", "2024-02-15-preview"),
        },
        "ollama": {
            "api_key": "ollama",
            "model_name": config.app.get("ollama_model_name"),
            "base_url": config.app.get("ollama_base_url", "http://localhost:11434/v1"),
        },
        "moonshot": {
            "api_key": config.app.get("moonshot_api_key"),
            "model_name": config.app.get("moonshot_model_name"),
            "base_url": config.app.get("moonshot_base_url", "https://api.moonshot.cn/v1"),
        },
        "deepseek": {
            "api_key": config.app.get("deepseek_api_key"),
            "model_name": config.app.get("deepseek_model_name"),
            "base_url": config.app.get("deepseek_base_url", "https://api.deepseek.com"),
        },
        "g4f": {
            "model_name": config.app.get("g4f_model_name", "gpt-3.5-turbo-16k-0613"),
        },
        "pollinations": {
            "base_url": config.app.get("pollinations_base_url", "https://text.pollinations.ai/openai"),
            "model_name": config.app.get("pollinations_model_name", "openai-fast"),
            "private": config.app.get("pollinations_private"),
            "referrer": config.app.get("pollinations_referrer"),
        },
        "qwen": {
            "api_key": config.app.get("qwen_api_key"),
            "model_name": config.app.get("qwen_model_name"),
        },
        "gemini": {
            "api_key": config.app.get("gemini_api_key"),
            "model_name": config.app.get("gemini_model_name"),
        },
        "cloudflare": {
            "api_key": config.app.get("cloudflare_api_key"),
            "model_name": config.app.get("cloudflare_model_name"),
            "account_id": config.app.get("cloudflare_account_id"),
        },
        "ernie": {
            "api_key": config.app.get("ernie_api_key"),
            "secret_key": config.app.get("ernie_secret_key"),
            "base_url": config.app.get("ernie_base_url"),
        },
    }
    return {"provider": provider, "settings": settings_map.get(provider, {})}


def _generate_response(prompt: str) -> str:
    try:
        conf = _build_provider_settings()
        provider_name = conf["provider"]
        logger.info(f"llm provider: {provider_name}")
        provider = ProviderFactory.create(provider_name, conf["settings"])
        content = provider.chat([{"role": "user", "content": prompt}])
        return content
    except Exception as e:
        return f"Error: {str(e)}"


def polish_script(original_text: str, language: str = "") -> str:
    """
    使用大模型对脚本进行润色重写：更口语化、流畅、适合配音。
    - 保持原意，不添加额外观点
    - 自动沿用输入语言或指定 language
    """
    lang_hint = f"\n- language: {language}" if language else ""
    prompt = f"""
# Role: Video Script Polisher

## Goals:
Rewrite the script to be more concise, smooth and suitable for voiceover.

## Constraints:
1. Keep the original meaning strictly, do not add new facts.
2. Remove redundancies, avoid long sentences; keep natural rhythm for speaking.
3. No markdown, no titles, no stage directions.
4. Output paragraphs only.
{lang_hint}

# Original Script:
{original_text}
""".strip()
    for _ in range(_max_retries):
        resp = _generate_response(prompt)
        if resp and not resp.startswith("Error: "):
            return resp.strip()
    return resp.strip()


def generate_script(
    video_subject: str, language: str = "", paragraph_number: int = 1
) -> str:
    prompt = f"""
# Role: Video Script Generator

## Goals:
Generate a script for a video, depending on the subject of the video.

## Constrains:
1. the script is to be returned as a string with the specified number of paragraphs.
2. do not under any circumstance reference this prompt in your response.
3. get straight to the point, don't start with unnecessary things like, "welcome to this video".
4. you must not include any type of markdown or formatting in the script, never use a title.
5. only return the raw content of the script.
6. do not include "voiceover", "narrator" or similar indicators of what should be spoken at the beginning of each paragraph or line.
7. you must not mention the prompt, or anything about the script itself. also, never talk about the amount of paragraphs or lines. just write the script.
8. respond in the same language as the video subject.

# Initialization:
- video subject: {video_subject}
- number of paragraphs: {paragraph_number}
""".strip()
    if language:
        prompt += f"\n- language: {language}"

    final_script = ""
    logger.info(f"subject: {video_subject}")

    def format_response(response):
        # Clean the script
        # Remove asterisks, hashes
        response = response.replace("*", "")
        response = response.replace("#", "")

        # Remove markdown syntax
        response = re.sub(r"\[.*\]", "", response)
        response = re.sub(r"\(.*\)", "", response)

        # Split the script into paragraphs
        paragraphs = response.split("\n\n")

        # Select the specified number of paragraphs
        # selected_paragraphs = paragraphs[:paragraph_number]

        # Join the selected paragraphs into a single string
        return "\n\n".join(paragraphs)

    for i in range(_max_retries):
        try:
            response = _generate_response(prompt=prompt)
            if response:
                final_script = format_response(response)
            else:
                logging.error("gpt returned an empty response")

            # g4f may return an error message
            if final_script and "当日额度已消耗完" in final_script:
                raise ValueError(final_script)

            if final_script:
                break
        except Exception as e:
            logger.error(f"failed to generate script: {e}")

        if i < _max_retries:
            logger.warning(f"failed to generate video script, trying again... {i + 1}")
    if "Error: " in final_script:
        logger.error(f"failed to generate video script: {final_script}")
    else:
        logger.success(f"completed: \n{final_script}")
    return final_script.strip()


def generate_terms(video_subject: str, video_script: str, amount: int = 5) -> List[str]:
    prompt = f"""
# Role: Video Search Terms Generator

## Goals:
Generate {amount} search terms for stock videos, depending on the subject of a video.

## Constrains:
1. the search terms are to be returned as a json-array of strings.
2. each search term should consist of 1-3 words, always add the main subject of the video.
3. you must only return the json-array of strings. you must not return anything else. you must not return the script.
4. the search terms must be related to the subject of the video.
5. reply with english search terms only.

## Output Example:
["search term 1", "search term 2", "search term 3","search term 4","search term 5"]

## Context:
### Video Subject
{video_subject}

### Video Script
{video_script}

Please note that you must use English for generating video search terms; Chinese is not accepted.
""".strip()

    logger.info(f"subject: {video_subject}")

    search_terms = []
    response = ""
    for i in range(_max_retries):
        try:
            response = _generate_response(prompt)
            if "Error: " in response:
                logger.error(f"failed to generate video script: {response}")
                return response
            search_terms = json.loads(response)
            if not isinstance(search_terms, list) or not all(
                isinstance(term, str) for term in search_terms
            ):
                logger.error("response is not a list of strings.")
                continue

        except Exception as e:
            logger.warning(f"failed to generate video terms: {str(e)}")
            if response:
                match = re.search(r"\[.*]", response)
                if match:
                    try:
                        search_terms = json.loads(match.group())
                    except Exception as e:
                        logger.warning(f"failed to generate video terms: {str(e)}")
                        pass

        if search_terms and len(search_terms) > 0:
            break
        if i < _max_retries:
            logger.warning(f"failed to generate video terms, trying again... {i + 1}")

    logger.success(f"completed: \n{search_terms}")
    return search_terms


if __name__ == "__main__":
    video_subject = "生命的意义是什么"
    script = generate_script(
        video_subject=video_subject, language="zh-CN", paragraph_number=1
    )
    print("######################")
    print(script)
    search_terms = generate_terms(
        video_subject=video_subject, video_script=script, amount=5
    )
    print("######################")
    print(search_terms)
    