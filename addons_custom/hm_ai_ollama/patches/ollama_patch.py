import json
import os
import re
from ast import literal_eval
import copy

import requests

from odoo import _
from odoo.exceptions import UserError

from odoo.addons.ai.models import ai_agent as ai_agent_module
from odoo.addons.ai.models import ai_embedding as ai_embedding_module
from odoo.addons.ai.utils.ai_logging import get_ai_logging_session
from odoo.addons.ai.utils import llm_providers
from odoo.addons.ai.utils.llm_api_service import LLMApiService


OLLAMA_PROVIDER_NAME = "ollama"
OLLAMA_EMBEDDING_MODEL = "embeddinggemma"
OLLAMA_DEFAULT_MODELS = [
    ("llama3.2", "llama3.2"),
    ("qwen3", "qwen3"),
    ("gemma4", "gemma4"),
    ("mistral", "mistral"),
    ("deepseek-r1", "deepseek-r1"),
]
OLLAMA_EMBEDDING_CONFIG = {
    "max_batch_size": 64,
    "max_tokens_per_request": 20000,
}

JSON_DOMAIN_PARAMETER_NAMES = {"domain", "having", "custom_domain"}
JSON_DOMAIN_HINT = (
    " Must be a JSON string that uses square brackets [] only, never parentheses ()."
    ' Example: "[[\\"name\\", \\"=\\", \\"Mitchell Admin\\"]]"'
)
OPEN_MENU_PIVOT_TOOL_NAMES = {"open_menu_pivot", "_ai_tool_open_menu_pivot"}
OPEN_MENU_PIVOT_DEFAULT_ARRAYS = {"row_groupbys", "col_groupbys"}
OPEN_MENU_PIVOT_ARRAY_HINT = " If you cannot infer a value, use an empty array []."
SAFE_EMPTY_ARRAY_PARAMETER_NAMES = {
    "selected_filters",
    "selected_groupbys",
    "row_groupbys",
    "col_groupbys",
    "search",
    "remove_facets",
    "toggle_filters",
    "toggle_groupbys",
    "apply_searches",
}


def _get_ollama_base_url(env):
    return (
        env["ir.config_parameter"].sudo().get_param("hm_ai_ollama.base_url")
        or os.getenv("ODOO_AI_OLLAMA_BASE_URL")
        or "http://localhost:11434/v1"
    ).rstrip("/")


def _get_ollama_api_key(env):
    return (
        env["ir.config_parameter"].sudo().get_param("hm_ai_ollama.api_key")
        or os.getenv("ODOO_AI_OLLAMA_TOKEN")
        or ""
    )


def _get_ollama_models(env):
    headers = {}
    if api_key := _get_ollama_api_key(env):
        headers["Authorization"] = f"Bearer {api_key}"
    models = []
    base_url = _get_ollama_base_url(env)
    raw_base_url = base_url.removesuffix("/v1")

    try:
        response = requests.get(
            f"{base_url}/models",
            headers=headers,
            timeout=2,
        )
        response.raise_for_status()
        for model in response.json().get("data", ()):
            if model_id := model.get("id"):
                models.append((model_id, model_id))
    except requests.exceptions.RequestException:
        pass

    try:
        response = requests.get(
            f"{raw_base_url}/api/tags",
            headers=headers,
            timeout=2,
        )
        response.raise_for_status()
        for model in response.json().get("models", ()):
            model_id = model.get("model") or model.get("name")
            family = model.get("details", {}).get("family")
            if not model_id:
                continue
            label = model_id if not family else f"{model_id} ({family})"
            models.append((model_id, label))
    except requests.exceptions.RequestException:
        pass

    if models:
        source_models = models
    else:
        source_models = OLLAMA_DEFAULT_MODELS

    unique_models = []
    seen = set()
    for model_id, label in source_models:
        if model_id in seen:
            continue
        seen.add(model_id)
        unique_models.append((model_id, label))
    return unique_models


def _resolve_ollama_model(env, llm_model):
    ollama_models = _get_ollama_models(env)
    available_ids = [model_id for model_id, _label in ollama_models]
    if llm_model in available_ids:
        return llm_model

    prefix_matches = [model_id for model_id in available_ids if model_id.startswith(f"{llm_model}:")]
    if prefix_matches:
        return prefix_matches[0]

    family_matches = []
    headers = {}
    if api_key := _get_ollama_api_key(env):
        headers["Authorization"] = f"Bearer {api_key}"
    try:
        response = requests.get(
            f"{_get_ollama_base_url(env).removesuffix('/v1')}/api/tags",
            headers=headers,
            timeout=2,
        )
        response.raise_for_status()
        for model in response.json().get("models", ()):
            model_id = model.get("model") or model.get("name")
            family = model.get("details", {}).get("family")
            if family == llm_model and model_id:
                family_matches.append(model_id)
    except requests.exceptions.RequestException:
        pass

    if family_matches:
        return family_matches[0]
    return llm_model


def _patched_get_provider(env, llm_model):
    for provider in llm_providers.PROVIDERS:
        if provider.name == OLLAMA_PROVIDER_NAME:
            resolved_model = _resolve_ollama_model(env, llm_model)
            if resolved_model in dict(_get_ollama_models(env)):
                return OLLAMA_PROVIDER_NAME
            continue
        if llm_model in [model[0] for model in provider.llms]:
            return provider.name
    raise UserError(env._("No provider found for the selected model"))


def _patched_get_llm_model_selection(self):
    selection = []
    for provider in llm_providers.PROVIDERS:
        if provider.name == OLLAMA_PROVIDER_NAME:
            selection.extend(_get_ollama_models(self.env))
        else:
            selection.extend(provider.llms)
    return selection


def _patched_get_provider_for_embedding_model(env, embedding_model):
    if embedding_model == OLLAMA_EMBEDDING_MODEL:
        return OLLAMA_PROVIDER_NAME
    return _ORIGINAL_GET_PROVIDER_FOR_EMBEDDING_MODEL(env, embedding_model)


def _patched_service_init(self, env, provider="openai"):
    if provider != OLLAMA_PROVIDER_NAME:
        return _ORIGINAL_SERVICE_INIT(self, env, provider)
    self.provider = provider
    self.base_url = _get_ollama_base_url(env)
    self.env = env


def _patched_get_base_headers(self):
    if self.provider != OLLAMA_PROVIDER_NAME:
        return _ORIGINAL_GET_BASE_HEADERS(self)
    headers = {"Content-Type": "application/json"}
    if api_key := _get_ollama_api_key(self.env):
        headers["Authorization"] = f"Bearer {api_key}"
    return headers


def _patched_get_api_token(self):
    if self.provider != OLLAMA_PROVIDER_NAME:
        return _ORIGINAL_GET_API_TOKEN(self)
    return _get_ollama_api_key(self.env) or "ollama"


def _strip_ollama_thinking(text):
    if not text:
        return text
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)
    return text.strip()


def _tuple_to_list(value):
    if isinstance(value, tuple):
        return [_tuple_to_list(item) for item in value]
    if isinstance(value, list):
        return [_tuple_to_list(item) for item in value]
    if isinstance(value, dict):
        return {key: _tuple_to_list(item) for key, item in value.items()}
    return value


def _normalize_json_domain_string(value):
    if value in (None, ""):
        return "[]"
    if not isinstance(value, str):
        return value

    stripped = value.strip()
    if not stripped:
        return "[]"

    try:
        parsed = json.loads(stripped)
    except json.JSONDecodeError:
        try:
            parsed = literal_eval(stripped)
        except (ValueError, SyntaxError):
            return value
    return json.dumps(_tuple_to_list(parsed), ensure_ascii=False)


def _normalize_array_argument(value):
    if value in (None, ""):
        return []
    if isinstance(value, list):
        return value
    if isinstance(value, tuple):
        return list(value)
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return []
        try:
            parsed = json.loads(stripped)
        except json.JSONDecodeError:
            try:
                parsed = literal_eval(stripped)
            except (ValueError, SyntaxError):
                return []
        parsed = _tuple_to_list(parsed)
        return parsed if isinstance(parsed, list) else []
    return []


def _get_schema_types(parameter_schema):
    parameter_type = parameter_schema.get("type")
    if isinstance(parameter_type, list):
        return set(parameter_type)
    if parameter_type:
        return {parameter_type}
    return set()


def _apply_required_argument_defaults(arguments, tool_schema):
    normalized = dict(arguments or {})
    properties = tool_schema.get("properties", {})

    for parameter_name in tool_schema.get("required", []):
        if parameter_name == "__end_message":
            continue
        parameter_schema = properties.get(parameter_name, {})
        parameter_types = _get_schema_types(parameter_schema)

        if parameter_name not in normalized or normalized.get(parameter_name) is None:
            if parameter_name in SAFE_EMPTY_ARRAY_PARAMETER_NAMES and "array" in parameter_types:
                normalized[parameter_name] = []
            elif parameter_name in JSON_DOMAIN_PARAMETER_NAMES and "string" in parameter_types:
                normalized[parameter_name] = "[]"

    return normalized


def _find_missing_required_parameters(arguments, tool_schema):
    missing = []
    properties = tool_schema.get("properties", {})

    for parameter_name in tool_schema.get("required", []):
        if parameter_name == "__end_message":
            continue

        parameter_schema = properties.get(parameter_name, {})
        parameter_types = _get_schema_types(parameter_schema)
        value = arguments.get(parameter_name)

        if value is None:
            missing.append(parameter_name)
            continue

        if "string" in parameter_types and isinstance(value, str) and not value.strip():
            missing.append(parameter_name)
            continue

        if ("number" in parameter_types or "integer" in parameter_types) and value == "":
            missing.append(parameter_name)
            continue

        if "object" in parameter_types and not isinstance(value, dict):
            missing.append(parameter_name)
            continue

        if "array" in parameter_types and not isinstance(value, list):
            missing.append(parameter_name)
            continue

    return missing


def _normalize_tool_arguments(tool_name, arguments):
    if not isinstance(arguments, dict):
        return arguments

    normalized = dict(arguments)
    for parameter_name in JSON_DOMAIN_PARAMETER_NAMES:
        if parameter_name in normalized:
            normalized[parameter_name] = _normalize_json_domain_string(normalized[parameter_name])
    if tool_name in OPEN_MENU_PIVOT_TOOL_NAMES:
        for parameter_name in OPEN_MENU_PIVOT_DEFAULT_ARRAYS:
            normalized[parameter_name] = _normalize_array_argument(normalized.get(parameter_name))
    return normalized


def _patched_request_llm_silent(
    self, llm_model, system_prompts, user_prompts, tools=None,
    files=None, schema=None, temperature=0.2, inputs=None, web_grounding=False,
):
    if self.provider != OLLAMA_PROVIDER_NAME:
        return _ORIGINAL_REQUEST_LLM_SILENT(
            self, llm_model, system_prompts, user_prompts, tools, files, schema,
            temperature, inputs, web_grounding,
        )

    AI_MAX_SUCCESSIVE_CALLS = int(self.env["ir.config_parameter"].sudo()
        .get_param("ai.max_successive_calls", "20"))
    AI_MAX_TOOL_CALLS_PER_CALL = int(self.env["ir.config_parameter"].sudo()
        .get_param("ai.max_tool_calls_per_call", "20"))

    if tools:
        tools = copy.deepcopy(tools)
        for __, allow_end_message, __, tool_parameter_schema in tools.values():
            if allow_end_message and "__end_message" not in tool_parameter_schema["properties"]:
                tool_parameter_schema["properties"]["__end_message"] = {
                    "type": "string",
                    "description": "If you are not waiting a result and you are done, write here your last message (it must follow the instructions). If you will do an action after this one, leave it empty.",
                }
            if "__end_message" in tool_parameter_schema["properties"] and "__end_message" not in tool_parameter_schema["required"]:
                tool_parameter_schema["required"].append("__end_message")

    inputs = inputs or []
    all_responses = []

    for api_call in range(AI_MAX_SUCCESSIVE_CALLS):
        responses, next_actions, inputs = self._request_llm(
            llm_model,
            system_prompts,
            user_prompts,
            files=files,
            inputs=inputs,
            schema=schema,
            tools=tools,
            temperature=temperature,
            web_grounding=web_grounding,
        )
        all_responses.extend(responses)

        if not next_actions:
            break

        done = False
        session = get_ai_logging_session()
        if session:
            session["tool_calls"] += min(len(next_actions), AI_MAX_TOOL_CALLS_PER_CALL)

        for i, (tool_name, call_id, arguments) in enumerate(next_actions):
            if i >= AI_MAX_TOOL_CALLS_PER_CALL:
                inputs.append(self._build_tool_call_response(call_id, "Error: This tool call isn't processed because of tool call limit, try again"))
                continue

            if tool_name not in tools:
                inputs.append(self._build_tool_call_response(call_id, f"Error: unknown tool '{tool_name}'. Try again with the correct tool name."))
                continue

            tool_schema = tools[tool_name][3]
            arguments = _apply_required_argument_defaults(arguments, tool_schema)
            missing_required = _find_missing_required_parameters(arguments, tool_schema)
            if missing_required:
                missing_csv = ", ".join(sorted(missing_required))
                inputs.append(self._build_tool_call_response(
                    call_id,
                    f"Error: missing required tool parameters: {missing_csv}. Do not call this tool until every required parameter has a concrete value. Use [] only for array parameters when no values apply.",
                ))
                continue

            has_end_message = "__end_message" in arguments
            end_message = arguments.pop("__end_message", None)
            result, error = tools[tool_name][2](arguments=arguments)
            inputs.append(self._build_tool_call_response(call_id, result))

            if has_end_message and error is None:
                done = True
                if end_response := end_message and end_message.strip():
                    all_responses.append(end_response)

        if done:
            break

    if not all_responses:
        error_msg = "Processing loop ended with no response."
        if api_call + 1 >= AI_MAX_SUCCESSIVE_CALLS:
            error_msg = "Number of successive API calls exceeded, please try again with a more precise request."
        raise ValueError(error_msg)

    return all_responses


def _patched_request_llm_openai_helper(self, body, tools=None, inputs=()):
    if self.provider != OLLAMA_PROVIDER_NAME:
        return _ORIGINAL_REQUEST_LLM_OPENAI_HELPER(self, body, tools, inputs)

    llm_response = self._request(
        method="post",
        endpoint="/responses",
        headers=self._get_base_headers(),
        body=body,
    )

    to_call = []
    response = []
    next_inputs = list(inputs or ())
    request_token_usage = {}

    output_lines = llm_response.get("output") or []
    has_tool_calls = any(line.get("type") == "function_call" for line in output_lines)

    for line in output_lines:
        line_type = line.get("type")
        if line_type == "reasoning":
            continue

        if line_type == "function_call":
            tool_name = line.get("name", "")
            try:
                arguments = json.loads(line.get("arguments") or "")
            except json.decoder.JSONDecodeError:
                continue
            arguments = _normalize_tool_arguments(tool_name, arguments)
            to_call.append((tool_name, line.get("call_id"), arguments))
            next_inputs.append({
                **line,
                "arguments": json.dumps(arguments, ensure_ascii=False),
            })
            continue

        if has_tool_calls:
            continue

        if line_type == "message":
            for content in line.get("content", ()):
                content_type = content.get("type")
                if content_type in ("output_text", "text"):
                    text = _strip_ollama_thinking(content.get("text"))
                    if text:
                        response.append(text)
            continue

        if line_type == "text":
            text = _strip_ollama_thinking(line.get("text"))
            if text:
                response.append(text)

    if usage := llm_response.get("usage"):
        request_token_usage["input_tokens"] = usage.get("input_tokens", 0)
        request_token_usage["cached_tokens"] = usage.get("input_tokens_details", {}).get("cached_tokens", 0)
        request_token_usage["output_tokens"] = usage.get("output_tokens", 0)

    return response, to_call, next_inputs, request_token_usage


def _patched_request_llm(self, *args, **kwargs):
    if self.provider == OLLAMA_PROVIDER_NAME:
        if args:
            args = list(args)
            args[0] = _resolve_ollama_model(self.env, args[0])
            args = tuple(args)
        elif kwargs.get("llm_model"):
            kwargs["llm_model"] = _resolve_ollama_model(self.env, kwargs["llm_model"])
        return self._request_llm_openai(*args, **kwargs)
    return _ORIGINAL_REQUEST_LLM(self, *args, **kwargs)


def _patched_to_open_ai_tool_schema(self, schema):
    if self.provider == OLLAMA_PROVIDER_NAME:
        for tool in schema:
            for parameter_name in JSON_DOMAIN_PARAMETER_NAMES:
                properties = tool["parameters"].get("properties", {})
                if parameter_name in properties:
                    description = properties[parameter_name].get("description") or ""
                    if JSON_DOMAIN_HINT not in description:
                        properties[parameter_name]["description"] = f"{description}{JSON_DOMAIN_HINT}".strip()
            if tool.get("name") in OPEN_MENU_PIVOT_TOOL_NAMES:
                properties = tool["parameters"].get("properties", {})
                for parameter_name in OPEN_MENU_PIVOT_DEFAULT_ARRAYS:
                    if parameter_name in properties:
                        description = properties[parameter_name].get("description") or ""
                        if OPEN_MENU_PIVOT_ARRAY_HINT not in description:
                            properties[parameter_name]["description"] = f"{description}{OPEN_MENU_PIVOT_ARRAY_HINT}".strip()
            required = tool["parameters"]["required"]
            non_required = set(tool["parameters"]["properties"]) - set(required)
            for name in non_required:
                original_type = tool["parameters"]["properties"][name]["type"]
                tool["parameters"]["properties"][name]["type"] = [original_type, "null"]
            tool["parameters"]["required"].extend(non_required)
            tool["parameters"]["additionalProperties"] = False
        return schema
    return _ORIGINAL_TO_OPENAI_TOOL_SCHEMA(self, schema)


def _patched_build_tool_call_response(self, tool_call_id, return_value):
    if self.provider == OLLAMA_PROVIDER_NAME:
        return {
            "type": "function_call_output",
            "call_id": tool_call_id,
            "output": str(return_value),
        }
    return _ORIGINAL_BUILD_TOOL_CALL_RESPONSE(self, tool_call_id, return_value)


if not any(provider.name == OLLAMA_PROVIDER_NAME for provider in llm_providers.PROVIDERS):
    llm_providers.PROVIDERS.append(
        llm_providers.Provider(
            OLLAMA_PROVIDER_NAME,
            "Ollama",
            OLLAMA_EMBEDDING_MODEL,
            OLLAMA_EMBEDDING_CONFIG,
            OLLAMA_DEFAULT_MODELS,
        )
    )

if (OLLAMA_EMBEDDING_MODEL, "Ollama") not in llm_providers.EMBEDDING_MODELS_SELECTION:
    llm_providers.EMBEDDING_MODELS_SELECTION.append((OLLAMA_EMBEDDING_MODEL, "Ollama"))

_ORIGINAL_GET_PROVIDER_FOR_EMBEDDING_MODEL = llm_providers.get_provider_for_embedding_model
llm_providers.get_provider = _patched_get_provider
llm_providers.get_provider_for_embedding_model = _patched_get_provider_for_embedding_model
ai_agent_module.get_provider = _patched_get_provider
ai_embedding_module.get_provider_for_embedding_model = _patched_get_provider_for_embedding_model
ai_agent_module.AIAgent._get_llm_model_selection = _patched_get_llm_model_selection

_ORIGINAL_SERVICE_INIT = LLMApiService.__init__
_ORIGINAL_GET_BASE_HEADERS = LLMApiService._get_base_headers
_ORIGINAL_GET_API_TOKEN = LLMApiService._get_api_token
_ORIGINAL_REQUEST_LLM_OPENAI_HELPER = LLMApiService._request_llm_openai_helper
_ORIGINAL_REQUEST_LLM = LLMApiService._request_llm
_ORIGINAL_REQUEST_LLM_SILENT = LLMApiService._request_llm_silent
_ORIGINAL_TO_OPENAI_TOOL_SCHEMA = LLMApiService._to_open_ai_tool_schema
_ORIGINAL_BUILD_TOOL_CALL_RESPONSE = LLMApiService._build_tool_call_response

LLMApiService.__init__ = _patched_service_init
LLMApiService._get_base_headers = _patched_get_base_headers
LLMApiService._get_api_token = _patched_get_api_token
LLMApiService._request_llm_openai_helper = _patched_request_llm_openai_helper
LLMApiService._request_llm = _patched_request_llm
LLMApiService._request_llm_silent = _patched_request_llm_silent
LLMApiService._to_open_ai_tool_schema = _patched_to_open_ai_tool_schema
LLMApiService._build_tool_call_response = _patched_build_tool_call_response
