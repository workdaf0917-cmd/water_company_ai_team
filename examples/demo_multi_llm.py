"""
自來水公司專業報告製作智能團隊 - 多模型 LLM 整合 Demo
Water Company AI Team - Multi-LLM Integration Demo

此腳本展示：
1. 知識庫系統載入與查詢
2. LLM 模型配置與切換
3. 多模型 Agent 系統運作
4. API Key 驗證
5. 完整工作流程（local 模式）
"""

import sys
import os

# 確保專案根目錄在 sys.path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from config.llm_config import (
    LLMProvider, AVAILABLE_MODELS, DEFAULT_AGENT_MODEL_MAP,
    list_available_models, validate_api_keys, get_agent_model
)
from config.llm_client import LLMClient
from config.knowledge_base import KnowledgeBase, AGENT_KNOWLEDGE_MAP
from workflows.orchestrator import Orchestrator


def demo_1_available_models():
    """展示所有可用模型"""
    print("\n" + "=" * 70)
    print("【Demo 1】可用 LLM 模型列表")
    print("=" * 70)
    
    models = list_available_models()
    
    # 依 provider 分組
    providers = {}
    for key, info in models.items():
        prov = info['provider']
        if prov not in providers:
            providers[prov] = []
        providers[prov].append((key, info))
    
    for provider, model_list in providers.items():
        print(f"\n  ── {provider.upper()} ──")
        for key, info in model_list:
            base_url = info.get('base_url', 'N/A')
            env_key = info.get('api_key_env', 'N/A')
            print(f"    {key:<30} model={info['model_name']}")
            if base_url:
                print(f"      {'':30} base_url={base_url}")
            if env_key:
                print(f"      {'':30} api_key_env={env_key}")


def demo_2_api_key_validation():
    """驗證 API Key 設定狀態"""
    print("\n" + "=" * 70)
    print("【Demo 2】API Key 驗證狀態")
    print("=" * 70)
    
    results = validate_api_keys()
    
    for key, is_set in results.items():
        status = "✓ 已設定" if is_set else "✗ 未設定"
        cfg = AVAILABLE_MODELS.get(key)
        env_name = cfg.api_key_env if cfg else "N/A"
        print(f"  {key:<30} {status}  ({env_name})")


def demo_3_knowledge_base():
    """展示知識庫系統"""
    print("\n" + "=" * 70)
    print("【Demo 3】知識庫系統")
    print("=" * 70)
    
    kb = KnowledgeBase()
    summary = kb.get_summary()
    
    print("\n  Agent 知識庫概要:")
    for agent_id, info in summary.items():
        print(f"    {agent_id}: 內建={info['has_builtin']}, "
              f"自訂={info['has_custom']}, "
              f"外部文件={info['external_docs_count']}, "
              f"總字數={info['total_chars']:,}")
    
    # 展示某個 Agent 的知識庫片段
    print("\n  ── agent_001 (水源開發專家) 知識庫前 200 字 ──")
    text = kb.get_knowledge("agent_001")
    print(f"    {text[:200].strip()}...")
    
    # 動態新增知識
    kb.add_knowledge("agent_001", "【新增：2024年台灣水資源白皮書重點摘要】\n台灣年降雨量呈兩極化趨勢...")
    print("\n  ✓ 動態新增知識成功")
    updated = kb.get_summary()
    print(f"    agent_001 更新後字數: {updated['agent_001']['total_chars']:,}")


def demo_4_agent_model_config():
    """展示 Agent 模型配置"""
    print("\n" + "=" * 70)
    print("【Demo 4】Agent 模型配置")
    print("=" * 70)
    
    print("\n  ── 預設配置（local 模式）──")
    for agent_id, model_key in DEFAULT_AGENT_MODEL_MAP.items():
        cfg = get_agent_model(agent_id)
        print(f"    {agent_id}: model={cfg.model_name}, provider={cfg.provider.value}")
    
    # 展示自訂覆寫
    custom_map = {
        "agent_001": "gpt-5.4",
        "agent_003": "kimi-k2.5",
        "agent_005": "claude-sonnet-4-6",
        "agent_007": "gemini-2.5-flash",
    }
    
    print("\n  ── 自訂覆寫範例 ──")
    for agent_id, model_key in custom_map.items():
        cfg = get_agent_model(agent_id, custom_map)
        print(f"    {agent_id}: model={cfg.model_name}, provider={cfg.provider.value}")


def demo_5_orchestrator_init():
    """展示 Orchestrator 初始化與 Agent 配置注入"""
    print("\n" + "=" * 70)
    print("【Demo 5】Orchestrator 初始化（local 模式）")
    print("=" * 70)
    
    orchestrator = Orchestrator()
    orchestrator.initialize_all_agents()
    
    print("\n  ── Agent 配置摘要 ──")
    summary = orchestrator.get_agents_config_summary()
    for agent_id, info in summary.items():
        print(f"    {agent_id} ({info['name']}): "
              f"provider={info['provider']}, model={info['model']}, "
              f"知識庫={info['knowledge_chars']:,}字")


def demo_6_dynamic_model_switch():
    """展示動態模型切換"""
    print("\n" + "=" * 70)
    print("【Demo 6】動態模型切換")
    print("=" * 70)
    
    orchestrator = Orchestrator()
    orchestrator.initialize_all_agents()
    
    print("\n  切換前:")
    info_before = orchestrator.agents['agent_001'].get_model_info()
    print(f"    agent_001: {info_before}")
    
    orchestrator.set_agent_model("agent_001", "gpt-5.4")
    
    print("\n  切換後:")
    info_after = orchestrator.agents['agent_001'].get_model_info()
    print(f"    agent_001: {info_after}")
    
    # 切回 local
    orchestrator.set_agent_model("agent_001", "local")
    print("\n  切回 local:")
    info_local = orchestrator.agents['agent_001'].get_model_info()
    print(f"    agent_001: {info_local}")


def demo_7_full_workflow_local():
    """完整工作流程測試（local 模式）"""
    print("\n" + "=" * 70)
    print("【Demo 7】完整工作流程（local 模式，不呼叫外部 API）")
    print("=" * 70)
    
    orchestrator = Orchestrator()
    
    test_input = {
        'project_name': '多模型整合測試 - 某市供水系統改善工程',
        'project_description': '針對某市既有供水系統進行全面評估與改善規劃',
        'population': 50000,
        'water_demand_per_capita': 300,
        'source_type': 'river',
        'location': {'city': '新竹市', 'district': '東區'},
        'budget': 500000000,
        'timeline': '3年',
        'project_type': 'full',
    }
    
    result = orchestrator.execute_workflow(test_input)
    
    # 匯出報告
    orchestrator.export_markdown("output/report.md")
    
    print("\n  ── Agent 模型使用資訊 ──")
    for agent_id, agent in orchestrator.agents.items():
        info = agent.get_model_info()
        print(f"    {agent_id} ({agent.agent_name}): {info['provider']}/{info['model']}")
    
    print(f"\n  ✓ 報告已匯出至 output/report.md")
    print(f"  ✓ 工作流程完成，共 {result['phases_completed']} 個階段")


def demo_8_custom_model_workflow():
    """展示自訂多模型組合（僅配置，不實際呼叫外部 API）"""
    print("\n" + "=" * 70)
    print("【Demo 8】自訂多模型組合範例")
    print("=" * 70)
    
    # 情境：使用者想讓不同 Agent 使用不同模型
    custom_config = {
        "agent_001": "gpt-5.4",            # 水源專家 → OpenAI GPT-5.4
        "agent_002": "claude-sonnet-4-6",  # 管線工程師 → Anthropic Claude Sonnet 4.6
        "agent_003": "kimi-k2.5",          # 水質分析 → Kimi
        "agent_004": "gemini-3-flash",     # 淨水場規劃 → Gemini 3 Flash
        "agent_005": "o3",                 # 總工程師 → OpenAI o3
        "agent_006": "MiniMax-M2.7",       # 財務分析 → MiniMax
        "agent_007": "claude-opus-4-6",    # 報告撰寫 → Anthropic Claude Opus 4.6
    }
    
    orchestrator = Orchestrator(agent_model_map=custom_config)
    orchestrator.initialize_all_agents()
    
    print("\n  ── 多模型 Agent 配置 ──")
    summary = orchestrator.get_agents_config_summary()
    for agent_id, info in summary.items():
        print(f"    {agent_id} ({info['name']}):")
        print(f"      Provider: {info['provider']}")
        print(f"      Model:    {info['model']}")
        print(f"      知識庫:   {info['knowledge_chars']:,} 字")
    
    print("\n  ⚠ 注意：實際呼叫外部 API 需在 .env 中設定對應的 API Key")
    print("  ⚠ 未設定 API Key 時，系統會自動回退至 local 模式")


if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║  自來水公司專業報告製作智能團隊 - 多模型 LLM 整合 Demo          ║")
    print("║  Water Company AI Team - Multi-LLM Integration Demo            ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    
    demo_1_available_models()
    demo_2_api_key_validation()
    demo_3_knowledge_base()
    demo_4_agent_model_config()
    demo_5_orchestrator_init()
    demo_6_dynamic_model_switch()
    demo_7_full_workflow_local()
    demo_8_custom_model_workflow()
    
    print("\n" + "=" * 70)
    print("所有 Demo 執行完成！")
    print("=" * 70)
