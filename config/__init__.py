"""
自來水公司專業報告製作智能團隊 - 設定模組
Water Company AI Team - Config Module
"""

from .settings import (
    AgentConfig,
    WorkflowConfig,
    ReportConfig,
    SystemConfig,
    DEFAULT_AGENT_CONFIGS,
    DEFAULT_DESIGN_PARAMETERS,
    DEFAULT_COST_PARAMETERS,
    PROJECT_TYPES,
    get_agent_config,
    get_design_parameters,
    get_cost_parameters,
    get_project_type_config
)

from .llm_config import (
    LLMProvider,
    LLMModelConfig,
    AVAILABLE_MODELS,
    DEFAULT_AGENT_MODEL_MAP,
    get_model_config,
    get_agent_model,
    list_available_models,
    validate_api_keys,
)

from .llm_client import LLMClient

from .knowledge_base import (
    KnowledgeBase,
    AGENT_KNOWLEDGE_MAP,
)

__all__ = [
    'AgentConfig',
    'WorkflowConfig',
    'ReportConfig',
    'SystemConfig',
    'DEFAULT_AGENT_CONFIGS',
    'DEFAULT_DESIGN_PARAMETERS',
    'DEFAULT_COST_PARAMETERS',
    'PROJECT_TYPES',
    'get_agent_config',
    'get_design_parameters',
    'get_cost_parameters',
    'get_project_type_config',
    # LLM 整合
    'LLMProvider',
    'LLMModelConfig',
    'AVAILABLE_MODELS',
    'DEFAULT_AGENT_MODEL_MAP',
    'get_model_config',
    'get_agent_model',
    'list_available_models',
    'validate_api_keys',
    'LLMClient',
    # 知識庫
    'KnowledgeBase',
    'AGENT_KNOWLEDGE_MAP',
]
