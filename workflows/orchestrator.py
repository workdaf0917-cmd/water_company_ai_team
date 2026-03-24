"""
自來水公司專業報告製作智能團隊 - 協調器
Water Company AI Team - Orchestrator
"""

import asyncio
import os
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import json

from agents.agent_definitions import (
    BaseAgent, AgentRole, AgentOutput, AgentMessage, create_agent
)
from config.llm_config import (
    LLMModelConfig, LLMProvider, AVAILABLE_MODELS,
    DEFAULT_AGENT_MODEL_MAP, get_model_config, get_agent_model
)
from config.llm_client import LLMClient
from config.knowledge_base import KnowledgeBase

logger = logging.getLogger(__name__)


class SharedMemory:
    """共享記憶體 - 用於Agent間資訊共享"""
    
    def __init__(self):
        self.project_context = {}
        self.agent_outputs = {}
        self.discussion_history = []
        self.decisions = {}
        self.versions = []
        self.messages = []
        
    def store_agent_output(self, agent_id: str, output: AgentOutput):
        """儲存Agent輸出"""
        self.agent_outputs[agent_id] = {
            'content': output.content,
            'timestamp': output.timestamp,
            'confidence': output.confidence,
            'version': len(self.versions) + 1
        }
        
    def get_agent_output(self, agent_id: str) -> Optional[Dict]:
        """獲取Agent輸出"""
        return self.agent_outputs.get(agent_id)
    
    def get_all_outputs(self) -> Dict:
        """獲取所有Agent輸出"""
        return self.agent_outputs
    
    def add_discussion(self, agent_id: str, message: str, message_type: str = "general"):
        """添加討論記錄"""
        self.discussion_history.append({
            'agent': agent_id,
            'message': message,
            'type': message_type,
            'timestamp': datetime.now()
        })
        
    def store_decision(self, decision_id: str, decision: Dict):
        """儲存決策記錄"""
        self.decisions[decision_id] = {
            **decision,
            'timestamp': datetime.now()
        }
        
    def set_project_context(self, key: str, value: Any):
        """設定專案上下文"""
        self.project_context[key] = value
        
    def get_project_context(self, key: str) -> Optional[Any]:
        """獲取專案上下文"""
        return self.project_context.get(key)
    
    def add_message(self, message: AgentMessage):
        """添加消息"""
        self.messages.append({
            'message_id': message.message_id,
            'sender': message.sender,
            'receiver': message.receiver,
            'type': message.message_type,
            'content': message.content,
            'timestamp': message.timestamp,
            'priority': message.priority
        })


class TaskRouter:
    """任務路由器 - 負責任務分配與Agent選擇"""
    
    def __init__(self):
        self.agent_capabilities = {
            AgentRole.SOURCE_EXPERT: [
                '水源調查', '水量評估', '水源方案', '取水設施'
            ],
            AgentRole.PIPELINE_ENGINEER: [
                '管線規劃', '水力計算', '管材選型', '施工計畫'
            ],
            AgentRole.WATER_QUALITY_ANALYST: [
                '水質檢測', '標準符合性', '淨化需求', '監測計畫'
            ],
            AgentRole.TREATMENT_PLANT_PLANNER: [
                '淨水場規劃', '處理流程', '設備選型', '操作維護'
            ],
            AgentRole.CHIEF_ENGINEER: [
                '方案整合', '技術協調', '可行性評估', '風險管理'
            ],
            AgentRole.FINANCIAL_ANALYST: [
                '成本估算', '財務分析', '水價評估', '資金規劃'
            ],
            AgentRole.REPORT_WRITER: [
                '報告撰寫', '內容編輯', '格式標準化', '品質檢查'
            ]
        }
        
    def identify_required_agents(self, requirements: Dict) -> List[AgentRole]:
        """根據需求識別需要的Agent"""
        required_agents = []
        
        # 預設所有專業Agent都需要
        required_agents = [
            AgentRole.SOURCE_EXPERT,
            AgentRole.PIPELINE_ENGINEER,
            AgentRole.WATER_QUALITY_ANALYST,
            AgentRole.TREATMENT_PLANT_PLANNER,
            AgentRole.CHIEF_ENGINEER,
            AgentRole.FINANCIAL_ANALYST,
            AgentRole.REPORT_WRITER
        ]
        
        # 根據特定需求調整
        project_type = requirements.get('project_type', 'full')
        
        if project_type == 'source_only':
            required_agents = [AgentRole.SOURCE_EXPERT, AgentRole.REPORT_WRITER]
        elif project_type == 'pipeline_only':
            required_agents = [AgentRole.PIPELINE_ENGINEER, AgentRole.REPORT_WRITER]
        elif project_type == 'water_quality_only':
            required_agents = [AgentRole.WATER_QUALITY_ANALYST, AgentRole.REPORT_WRITER]
        elif project_type == 'treatment_only':
            required_agents = [AgentRole.TREATMENT_PLANT_PLANNER, AgentRole.REPORT_WRITER]
        
        return required_agents
    
    def create_workflow_plan(self, required_agents: List[AgentRole]) -> Dict:
        """創建工作流程計畫"""
        workflow = {
            'phases': []
        }
        
        # Phase 1: 需求分析（由Orchestrator執行）
        workflow['phases'].append({
            'phase_id': 'phase_1',
            'name': '需求分析',
            'agents': ['orchestrator'],
            'type': 'sequential',
            'dependencies': []
        })
        
        # Phase 2: 並行專業分析
        parallel_agents = [agent for agent in required_agents 
                          if agent in [AgentRole.SOURCE_EXPERT, AgentRole.PIPELINE_ENGINEER,
                                      AgentRole.WATER_QUALITY_ANALYST, AgentRole.TREATMENT_PLANT_PLANNER]]
        
        if parallel_agents:
            workflow['phases'].append({
                'phase_id': 'phase_2',
                'name': '並行專業分析',
                'agents': [agent.value for agent in parallel_agents],
                'type': 'parallel',
                'dependencies': ['phase_1']
            })
        
        # Phase 3: 整合與優化
        if AgentRole.CHIEF_ENGINEER in required_agents:
            workflow['phases'].append({
                'phase_id': 'phase_3',
                'name': '整合與優化',
                'agents': [AgentRole.CHIEF_ENGINEER.value],
                'type': 'sequential',
                'dependencies': ['phase_2']
            })
        
        # Phase 4: 財務分析
        if AgentRole.FINANCIAL_ANALYST in required_agents:
            workflow['phases'].append({
                'phase_id': 'phase_4',
                'name': '財務分析',
                'agents': [AgentRole.FINANCIAL_ANALYST.value],
                'type': 'sequential',
                'dependencies': ['phase_3']
            })
        
        # Phase 5: 報告生成
        if AgentRole.REPORT_WRITER in required_agents:
            workflow['phases'].append({
                'phase_id': 'phase_5',
                'name': '報告生成',
                'agents': [AgentRole.REPORT_WRITER.value],
                'type': 'sequential',
                'dependencies': ['phase_4']
            })
        
        return workflow


class Orchestrator:
    """協調器 - 負責整體工作流程協調
    
    支援：
    - 從 YAML 配置檔載入每個 Agent 的 LLM 模型設定
    - 知識庫自動注入
    - 使用者可透過 agent_model_map 覆寫模型配置
    """
    
    def __init__(self, config_path: str = None, agent_model_map: Dict[str, str] = None):
        """
        初始化協調器
        
        Args:
            config_path: YAML 配置檔路徑（預設為 config/agent_model_config.yaml）
            agent_model_map: 程式碼層級的模型覆寫映射，如 {"agent_001": "gpt-4o", "agent_003": "kimi-k2.5"}
        """
        self.agents = {}
        self.shared_memory = SharedMemory()
        self.task_router = TaskRouter()
        self.workflow_status = {}
        
        # LLM 模型映射（優先順序：agent_model_map > YAML > DEFAULT）
        self._agent_model_map: Dict[str, str] = dict(DEFAULT_AGENT_MODEL_MAP)
        self._config_path = config_path
        self._knowledge_base: Optional[KnowledgeBase] = None
        
        # 載入配置
        self._load_config(config_path)
        
        # 程式碼層級覆寫
        if agent_model_map:
            self._agent_model_map.update(agent_model_map)

    def _load_config(self, config_path: str = None):
        """從 YAML 配置檔載入設定"""
        if config_path is None:
            # 嘗試預設路徑
            project_root = os.path.dirname(os.path.dirname(__file__))
            config_path = os.path.join(project_root, "config", "agent_model_config.yaml")
        
        if os.path.isfile(config_path):
            try:
                import yaml
                with open(config_path, 'r', encoding='utf-8') as f:
                    cfg = yaml.safe_load(f)
                
                # 載入 .env 檔案（如果有指定）
                env_file = cfg.get('env_file', '.env')
                project_root = os.path.dirname(os.path.dirname(__file__))
                env_path = os.path.join(project_root, env_file)
                if os.path.isfile(env_path):
                    self._load_env_file(env_path)
                
                # 解析全域預設模型
                default_model = cfg.get('default_model', 'local')
                
                # 解析各 Agent 配置
                agents_cfg = cfg.get('agents', {})
                for agent_id, agent_cfg in agents_cfg.items():
                    if isinstance(agent_cfg, dict):
                        model = agent_cfg.get('model', default_model)
                        self._agent_model_map[agent_id] = model
                    elif isinstance(agent_cfg, str):
                        self._agent_model_map[agent_id] = agent_cfg
                
                # 知識庫設定
                kb_cfg = cfg.get('knowledge_base', {})
                if kb_cfg.get('enabled', True):
                    custom_kb_dir = kb_cfg.get('custom_kb_dir', '')
                    if custom_kb_dir:
                        custom_kb_dir = os.path.join(project_root, custom_kb_dir)
                    self._knowledge_base = KnowledgeBase(custom_kb_dir=custom_kb_dir)
                
                logger.info(f"[Orchestrator] 已載入配置: {config_path}")
            except ImportError:
                logger.warning("[Orchestrator] 未安裝 pyyaml，使用預設配置")
                self._knowledge_base = KnowledgeBase()
            except Exception as e:
                logger.warning(f"[Orchestrator] 載入配置失敗: {e}，使用預設配置")
                self._knowledge_base = KnowledgeBase()
        else:
            # 無配置檔，使用預設知識庫
            self._knowledge_base = KnowledgeBase()

    def _load_env_file(self, env_path: str):
        """載入 .env 檔案中的環境變數"""
        try:
            with open(env_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, _, value = line.partition('=')
                        key = key.strip()
                        value = value.strip().strip('"').strip("'")
                        if key and value:
                            os.environ.setdefault(key, value)
        except Exception as e:
            logger.warning(f"[Orchestrator] 載入 .env 失敗: {e}")

    def _create_llm_client(self, agent_id: str) -> LLMClient:
        """為指定 Agent 建立 LLM 客戶端"""
        model_config = get_agent_model(agent_id, self._agent_model_map)
        return LLMClient(model_config)

    def register_agent(self, agent: BaseAgent):
        """註冊Agent（自動注入 LLM 客戶端與知識庫）"""
        # 注入 LLM 客戶端
        llm_client = self._create_llm_client(agent.agent_id)
        agent.set_llm_client(llm_client)
        
        # 注入知識庫
        if self._knowledge_base:
            agent.set_knowledge_base(self._knowledge_base)
        
        self.agents[agent.agent_id] = agent
        model_info = agent.get_model_info()
        print(f"[Orchestrator] Agent已註冊: {agent.agent_name} ({agent.agent_id}) "
              f"[{model_info['provider']}/{model_info['model']}]")
        
    def initialize_all_agents(self):
        """初始化所有Agent"""
        for role in AgentRole:
            agent = create_agent(role)
            self.register_agent(agent)

    def get_agents_config_summary(self) -> Dict[str, Dict]:
        """取得所有 Agent 的模型配置摘要"""
        summary = {}
        for agent_id, agent in self.agents.items():
            summary[agent_id] = {
                "name": agent.agent_name,
                **agent.get_model_info(),
                "knowledge_chars": len(agent.knowledge_text),
            }
        return summary

    def set_agent_model(self, agent_id: str, model_key: str):
        """動態切換指定 Agent 的模型"""
        if agent_id not in self.agents:
            print(f"[WARNING] Agent {agent_id} 不存在")
            return
        self._agent_model_map[agent_id] = model_key
        model_config = get_agent_model(agent_id, self._agent_model_map)
        self.agents[agent_id].set_llm_client(LLMClient(model_config))
        info = self.agents[agent_id].get_model_info()
        print(f"[Orchestrator] {self.agents[agent_id].agent_name} 模型已切換: "
              f"{info['provider']}/{info['model']}")
            
    def parse_requirements(self, user_input: Dict) -> Dict:
        """解析用戶需求"""
        print("\n[Phase 1] 需求分析與規劃")
        print("=" * 60)
        
        requirements = {
            'project_name': user_input.get('project_name', '未命名專案'),
            'project_description': user_input.get('project_description', ''),
            'population': user_input.get('population', 0),
            'water_demand_per_capita': user_input.get('water_demand_per_capita', 300),
            'source_type': user_input.get('source_type', 'river'),
            'location': user_input.get('location', {}),
            'budget': user_input.get('budget', 0),
            'timeline': user_input.get('timeline', '3年'),
            'special_requirements': user_input.get('special_requirements', []),
            'project_type': user_input.get('project_type', 'full')
        }
        
        # 儲存到共享記憶體
        self.shared_memory.set_project_context('requirements', requirements)
        
        print(f"專案名稱: {requirements['project_name']}")
        print(f"服務人口: {requirements['population']:,} 人")
        print(f"用水需求: {requirements['water_demand_per_capita']} 公升/人/日")
        print(f"水源類型: {requirements['source_type']}")
        print(f"預算: {requirements['budget']:,} 元")
        print(f"時程: {requirements['timeline']}")
        
        return requirements
    
    def execute_parallel_analysis(self, requirements: Dict) -> Dict:
        """執行並行專業分析"""
        print("\n[Phase 2] 並行專業分析")
        print("=" * 60)
        
        # 準備輸入數據
        flow_rate = requirements['population'] * requirements['water_demand_per_capita'] / 1000
        
        parallel_tasks = {
            'agent_001': {
                'agent': self.agents['agent_001'],
                'input': requirements
            },
            'agent_002': {
                'agent': self.agents['agent_002'],
                'input': {
                    'flow_rate': flow_rate,
                    'distance': requirements.get('distance', 5),
                    'elevation_diff': requirements.get('elevation_diff', 10)
                }
            },
            'agent_003': {
                'agent': self.agents['agent_003'],
                'input': {
                    'source_type': requirements['source_type']
                }
            },
            'agent_004': {
                'agent': self.agents['agent_004'],
                'input': {
                    'design_flow': flow_rate,
                    'site_area': requirements.get('site_area', 20000),
                    'expansion_factor': requirements.get('expansion_factor', 2.0)
                }
            }
        }
        
        results = {}
        
        # 使用線程池並行執行
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = {}
            
            for agent_id, task in parallel_tasks.items():
                print(f"啟動 {task['agent'].agent_name} 分析...")
                future = executor.submit(task['agent'].analyze, task['input'], None)
                futures[agent_id] = future
            
            # 收集結果
            for agent_id, future in futures.items():
                try:
                    result = future.result()
                    results[agent_id] = result
                    self.shared_memory.store_agent_output(agent_id, result)
                    print(f"✓ {self.agents[agent_id].agent_name} 分析完成 (信心度: {result.confidence:.2%})")
                except Exception as e:
                    print(f"✗ {self.agents[agent_id].agent_name} 分析失敗: {str(e)}")
                    
        return results
    
    def execute_integration(self, parallel_results: Dict) -> AgentOutput:
        """執行整合分析"""
        print("\n[Phase 3] 整合與優化")
        print("=" * 60)
        
        agent = self.agents['agent_005']
        
        context = {
            'agent_outputs': self.shared_memory.get_all_outputs()
        }
        
        print(f"啟動 {agent.agent_name} 分析...")
        result = agent.analyze({}, context)
        self.shared_memory.store_agent_output('agent_005', result)
        
        print(f"✓ {agent.agent_name} 分析完成 (信心度: {result.confidence:.2%})")
        
        # 檢查衝突
        conflicts = result.content.get('conflicts_identified', [])
        if conflicts:
            print(f"\n發現 {len(conflicts)} 個衝突:")
            for conflict in conflicts:
                print(f"  - [{conflict['severity'].upper()}] {conflict['description']}")
                print(f"    解決方案: {conflict['resolution']}")
        else:
            print("\n✓ 未發現專業間衝突")
            
        return result
    
    def execute_financial_analysis(self, integrated_result: AgentOutput) -> AgentOutput:
        """執行財務分析"""
        print("\n[Phase 4] 財務分析")
        print("=" * 60)
        
        agent = self.agents['agent_006']
        requirements = self.shared_memory.get_project_context('requirements')
        
        context = {
            'agent_outputs': self.shared_memory.get_all_outputs()
        }
        
        print(f"啟動 {agent.agent_name} 分析...")
        result = agent.analyze(requirements, context)
        self.shared_memory.store_agent_output('agent_006', result)
        
        print(f"✓ {agent.agent_name} 分析完成 (信心度: {result.confidence:.2%})")
        
        # 顯示財務摘要
        financial = result.content
        print(f"\n財務摘要:")
        print(f"  總工程成本: {financial['cost_estimation']['total_construction_cost']:,.0f} 元")
        print(f"  年營運成本: {financial['cost_estimation']['total_annual_operation']:,.0f} 元")
        print(f"  NPV: {financial['financial_indicators']['npv_ntd']:,.0f} 元")
        print(f"  IRR: {financial['financial_indicators']['irr_percent']:.2f}%")
        print(f"  投資回收期: {financial['financial_indicators']['payback_period_years']:.1f} 年")
        print(f"  評估結果: {financial['financial_indicators']['assessment']}")
        
        return result
    
    def generate_report(self, financial_result: AgentOutput) -> AgentOutput:
        """生成報告"""
        print("\n[Phase 5] 報告生成")
        print("=" * 60)
        
        agent = self.agents['agent_007']
        requirements = self.shared_memory.get_project_context('requirements')
        
        context = {
            'agent_outputs': self.shared_memory.get_all_outputs()
        }
        
        print(f"啟動 {agent.agent_name}...")
        result = agent.analyze(requirements, context)
        self.shared_memory.store_agent_output('agent_007', result)
        
        print(f"✓ {agent.agent_name} 完成 (信心度: {result.confidence:.2%})")
        
        # 顯示報告資訊
        report = result.content
        print(f"\n報告資訊:")
        print(f"  報告標題: {report['report_structure']['title']}")
        print(f"  章節數: {len(report['report_structure']['chapters'])}")
        print(f"  圖表數: {len(report['figures_and_tables']['figures'])} 圖, {len(report['figures_and_tables']['tables'])} 表")
        print(f"  品質檢查: {report['quality_check']['completeness']}")
        
        return result
    
    def execute_workflow(self, user_input: Dict) -> Dict:
        """執行完整工作流程"""
        print("\n" + "=" * 60)
        print("自來水公司專業報告製作智能團隊")
        print("=" * 60)
        print(f"開始時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 初始化所有Agent
        if not self.agents:
            self.initialize_all_agents()
        
        # Phase 1: 需求分析
        requirements = self.parse_requirements(user_input)
        
        # Phase 2: 並行分析
        parallel_results = self.execute_parallel_analysis(requirements)
        
        # Phase 3: 整合優化
        integrated_result = self.execute_integration(parallel_results)
        
        # Phase 4: 財務分析
        financial_result = self.execute_financial_analysis(integrated_result)
        
        # Phase 5: 報告生成
        report_result = self.generate_report(financial_result)
        
        # 彙整結果
        final_result = {
            'project_name': requirements['project_name'],
            'execution_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'phases_completed': 5,
            'agent_outputs': self.shared_memory.get_all_outputs(),
            'executive_summary': report_result.content.get('executive_summary', {}),
            'report_structure': report_result.content.get('report_structure', {}),
            'quality_check': report_result.content.get('quality_check', {}),
            'deliverables': report_result.content.get('deliverables', [])
        }
        
        print("\n" + "=" * 60)
        print("工作流程完成")
        print("=" * 60)
        print(f"結束時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"\n交付物:")
        for deliverable in final_result['deliverables']:
            print(f"  - {deliverable}")
        
        return final_result
    
    def export_results(self, output_path: str = "output/report_result.json"):
        """匯出結果到檔案"""
        results = {
            'project_context': self.shared_memory.project_context,
            'agent_outputs': self.shared_memory.agent_outputs,
            'discussion_history': self.shared_memory.discussion_history,
            'decisions': self.shared_memory.decisions
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2, default=str)
            
        print(f"\n結果已匯出至: {output_path}")

    def export_markdown(self, output_path: str = "output/report.md"):
        """匯出 Markdown 格式報告（含思維鏈論述）"""
        requirements = self.shared_memory.get_project_context('requirements') or {}
        outputs = self.shared_memory.get_all_outputs()
        
        lines = []
        
        def render_reasoning(agent_content, step_filter=None):
            """渲染思維鏈論述段落"""
            chain = agent_content.get('reasoning_chain', [])
            result = []
            for item in chain:
                if step_filter and item.get('step') not in step_filter:
                    continue
                result.append(f"**【{item['step']}】**")
                result.append("")
                result.append(item['reasoning'])
                result.append("")
            return result
        
        def render_all_reasoning(agent_content):
            """渲染全部思維鏈論述"""
            return render_reasoning(agent_content)
        
        # ══════════════════════════════════════════════════
        # 封面
        # ══════════════════════════════════════════════════
        project_name = requirements.get('project_name', '未命名專案')
        lines.append(f"# {project_name}")
        lines.append("")
        lines.append(f"**自來水系統評估報告**")
        lines.append("")
        lines.append(f"- **報告日期**: {datetime.now().strftime('%Y 年 %m 月 %d 日')}")
        lines.append(f"- **服務人口**: {requirements.get('population', 0):,} 人")
        lines.append(f"- **水源類型**: {requirements.get('source_type', 'N/A')}")
        lines.append(f"- **預算**: {requirements.get('budget', 0):,} 元")
        lines.append(f"- **時程**: {requirements.get('timeline', 'N/A')}")
        lines.append("")
        lines.append("---")
        lines.append("")

        # ══════════════════════════════════════════════════
        # 執行摘要
        # ══════════════════════════════════════════════════
        report_data = outputs.get('agent_007', {}).get('content', {})
        exec_summary = report_data.get('executive_summary', {})
        
        lines.append("## 執行摘要")
        lines.append("")
        
        # 報告綜合論述（來自 Agent 7 的思維鏈）
        report_reasoning = render_reasoning(report_data, ['整體評估結論論述'])
        if report_reasoning:
            lines.extend(report_reasoning)
        
        if exec_summary.get('project_background'):
            lines.append(f"{exec_summary['project_background']}")
            lines.append("")
        
        findings = exec_summary.get('key_findings', [])
        if findings:
            lines.append("### 主要發現")
            lines.append("")
            for f in findings:
                lines.append(f"- {f}")
            lines.append("")
        
        recs = exec_summary.get('recommendations', [])
        if recs:
            lines.append("### 建議事項")
            lines.append("")
            # 先輸出建議論述
            rec_reasoning = render_reasoning(report_data, ['核心建議論述'])
            if rec_reasoning:
                lines.extend(rec_reasoning)
            for r in recs:
                lines.append(f"- {r}")
            lines.append("")
        
        fin_summary = exec_summary.get('financial_summary', {})
        if fin_summary:
            lines.append("### 財務摘要")
            lines.append("")
            lines.append(f"| 項目 | 金額 |")
            lines.append(f"|------|------|")
            lines.append(f"| 總投資額 | {fin_summary.get('total_investment', 0):,.0f} 元 |")
            lines.append(f"| 年營運成本 | {fin_summary.get('annual_operation_cost', 0):,.0f} 元 |")
            lines.append(f"| 財務可行性 | {fin_summary.get('financial_viability', 'N/A')} |")
            lines.append("")
        
        lines.append("---")
        lines.append("")

        # ══════════════════════════════════════════════════
        # 第一章：水源開發評估
        # ══════════════════════════════════════════════════
        source = outputs.get('agent_001', {}).get('content', {})
        if source:
            lines.append("## 第一章 水源開發評估")
            lines.append("")
            
            # 1.1 需求分析 —— 先論述再表格
            lines.append("### 1.1 用水需求分析")
            lines.append("")
            lines.extend(render_reasoning(source, ['需求量推估']))
            
            demand = source.get('water_demand_analysis', {})
            if demand:
                lines.append(f"| 項目 | 數值 |")
                lines.append(f"|------|------|")
                lines.append(f"| 服務人口 | {demand.get('population', 0):,} 人 |")
                lines.append(f"| 每人每日用水量 | {demand.get('per_capita_demand', 0)} 公升 |")
                lines.append(f"| 設計日需水量 | {demand.get('total_demand_cmd', 0):,.0f} CMD |")
                lines.append(f"| 尖峰日需水量 | {demand.get('peak_demand_cmd', 0):,.0f} CMD |")
                lines.append(f"| 尖峰係數 | {demand.get('peak_factor', 0)} |")
                lines.append("")
            
            # 1.2 水源評估 —— 論述
            lines.append("### 1.2 水源類型評估")
            lines.append("")
            lines.extend(render_reasoning(source, ['水源類型評估']))
            
            investigation = source.get('source_investigation', {})
            if investigation:
                lines.append(f"- **水源類型**: {investigation.get('source_type', 'N/A')}")
                lines.append(f"- **調查項目**: {', '.join(investigation.get('investigation_items', []))}")
                lines.append("")
            
            # 1.3 方案比選 —— 先論述再表格
            options = source.get('source_options', [])
            if options:
                lines.append("### 1.3 水源方案比選")
                lines.append("")
                lines.extend(render_reasoning(source, ['方案比選分析']))
                
                lines.append(f"| 方案 | 說明 | 優點 | 缺點 | 建議 |")
                lines.append(f"|------|------|------|------|------|")
                for opt in options:
                    adv = '、'.join(opt.get('advantages', []))
                    disadv = '、'.join(opt.get('disadvantages', []))
                    lines.append(f"| {opt.get('name', '')} | {opt.get('description', '')} | {adv} | {disadv} | {opt.get('recommendation', '')} |")
                lines.append("")
            
            # 1.4 風險 —— 先論述再表格
            risk = source.get('risk_assessment', {})
            if risk:
                lines.append("### 1.4 風險評估")
                lines.append("")
                lines.extend(render_reasoning(source, ['風險綜合研判']))
                
                lines.append(f"| 風險類型 | 等級 | 說明 | 緩解措施 |")
                lines.append(f"|---------|------|------|---------|")
                for rtype, rdata in risk.items():
                    if isinstance(rdata, dict):
                        lines.append(f"| {rtype} | {rdata.get('level', '')} | {rdata.get('description', '')} | {rdata.get('mitigation', '')} |")
                lines.append("")
            
            recommendations = source.get('recommendations', [])
            if recommendations:
                lines.append("### 1.5 建議")
                lines.append("")
                for rec in recommendations:
                    lines.append(f"- {rec}")
                lines.append("")
            
            lines.append("---")
            lines.append("")

        # ══════════════════════════════════════════════════
        # 第二章：輸水系統規劃
        # ══════════════════════════════════════════════════
        pipeline = outputs.get('agent_002', {}).get('content', {})
        if pipeline:
            lines.append("## 第二章 輸水系統規劃")
            lines.append("")
            
            route = pipeline.get('pipeline_route', {})
            if route:
                lines.append("### 2.1 管線路線")
                lines.append("")
                lines.append(f"- **起點**: {route.get('start_point', '')}")
                lines.append(f"- **終點**: {route.get('end_point', '')}")
                lines.append(f"- **距離**: {route.get('distance_km', 0)} 公里")
                lines.append(f"- **高程差**: {route.get('elevation_difference_m', 0)} 公尺")
                lines.append("")
            
            # 2.2 水力分析 —— 先論述再表格
            hydraulic = pipeline.get('hydraulic_analysis', {})
            if hydraulic:
                lines.append("### 2.2 水力分析")
                lines.append("")
                lines.extend(render_reasoning(pipeline, ['管徑計算推導', '水力損失分析']))
                
                lines.append(f"| 項目 | 數值 |")
                lines.append(f"|------|------|")
                lines.append(f"| 設計流量 | {hydraulic.get('design_flow_cmd', 0):,.0f} CMD |")
                lines.append(f"| 設計管徑 | {hydraulic.get('selected_diameter_mm', 0)} mm |")
                lines.append(f"| 設計流速 | {hydraulic.get('design_velocity_ms', 0):.2f} m/s |")
                lines.append(f"| 總水頭損失 | {hydraulic.get('total_head_loss_m', 0):.1f} m |")
                lines.append(f"| 所需壓力 | {hydraulic.get('required_pressure_m', 0):.1f} m |")
                lines.append("")
            
            # 2.3 管材比選 —— 先論述再表格
            materials = pipeline.get('pipe_material_comparison', [])
            if materials:
                lines.append("### 2.3 管材比選")
                lines.append("")
                lines.extend(render_reasoning(pipeline, ['管材選型論述']))
                
                lines.append(f"| 管材 | 單價 | 優點 | 缺點 | 壽命 | 建議 |")
                lines.append(f"|------|------|------|------|------|------|")
                for mat in materials:
                    adv = '、'.join(mat.get('advantages', []))
                    disadv = '、'.join(mat.get('disadvantages', []))
                    lines.append(f"| {mat.get('material', '')} | {mat.get('unit_cost', '')} | {adv} | {disadv} | {mat.get('lifespan', '')} | {mat.get('recommendation', '')} |")
                lines.append("")
            
            # 2.4 工程數量 —— 先論述再表格
            qty = pipeline.get('quantity_estimate', {})
            if qty:
                lines.append("### 2.4 工程數量估算")
                lines.append("")
                lines.extend(render_reasoning(pipeline, ['施工可行性評估']))
                
                lines.append(f"| 項目 | 數量 |")
                lines.append(f"|------|------|")
                lines.append(f"| 管線長度 | {qty.get('pipeline_length_m', 0):,} m |")
                lines.append(f"| 開挖土方 | {qty.get('excavation_volume_m3', 0):,} m³ |")
                lines.append(f"| 人孔數量 | {qty.get('manhole_count', 0):.0f} 座 |")
                lines.append(f"| 閥門數量 | {qty.get('valve_count', 0):.0f} 個 |")
                lines.append(f"| 估算總費用 | {qty.get('estimated_total_cost', 0):,.0f} 元 |")
                lines.append("")
            
            lines.append("---")
            lines.append("")

        # ══════════════════════════════════════════════════
        # 第三章：水質評估
        # ══════════════════════════════════════════════════
        wq = outputs.get('agent_003', {}).get('content', {})
        if wq:
            lines.append("## 第三章 水質評估")
            lines.append("")
            
            # 3.1 水質檢測結果 —— 先論述再表格
            wq_data = wq.get('water_quality_data', {})
            physical = wq_data.get('physical_indicators', {})
            chemical = wq_data.get('chemical_indicators', {})
            
            if physical or chemical:
                lines.append("### 3.1 水質檢測結果")
                lines.append("")
                lines.extend(render_reasoning(wq, ['原水水質研判']))
                
                lines.append(f"| 指標 | 檢測值 |")
                lines.append(f"|------|--------|")
                if physical:
                    lines.append(f"| 濁度 | {physical.get('turbidity_ntu', '')} NTU |")
                    lines.append(f"| 色度 | {physical.get('color_tc', '')} 度 |")
                    lines.append(f"| pH | {physical.get('ph', '')} |")
                    lines.append(f"| 水溫 | {physical.get('temperature_c', '')} °C |")
                if chemical:
                    lines.append(f"| 總硬度 | {chemical.get('total_hardness_mg_l', '')} mg/L |")
                    lines.append(f"| 鐵 | {chemical.get('iron_mg_l', '')} mg/L |")
                    lines.append(f"| 錳 | {chemical.get('manganese_mg_l', '')} mg/L |")
                    lines.append(f"| 氨氮 | {chemical.get('ammonia_nitrogen_mg_l', '')} mg/L |")
                lines.append("")
            
            # 3.2 標準符合性 —— 先論述再表格
            standards = wq.get('standards_compliance', {})
            if standards:
                lines.append("### 3.2 標準符合性")
                lines.append("")
                lines.extend(render_reasoning(wq, ['標準符合性分析']))
                
                lines.append(f"| 項目 | 限值 | 判定 |")
                lines.append(f"|------|------|------|")
                for item, val in standards.items():
                    if isinstance(val, dict):
                        limit = val.get('limit', val.get('max', ''))
                        lines.append(f"| {item} | {limit} | {val.get('status', '')} |")
                lines.append("")
            
            # 3.3 處理流程 —— 先論述再流程圖
            treat_rec = wq.get('treatment_process_recommendation', {})
            if treat_rec:
                flow = treat_rec.get('process_flow', [])
                if flow:
                    lines.append("### 3.3 建議處理流程")
                    lines.append("")
                    lines.extend(render_reasoning(wq, ['處理流程設計邏輯']))
                    
                    lines.append(f"```")
                    lines.append(f"{' → '.join(flow)}")
                    lines.append(f"```")
                    lines.append("")
            
            # 3.4 監測計畫論述
            monitoring_reasoning = render_reasoning(wq, ['監測策略規劃'])
            if monitoring_reasoning:
                lines.append("### 3.4 監測計畫")
                lines.append("")
                lines.extend(monitoring_reasoning)
            
            lines.append("---")
            lines.append("")

        # ══════════════════════════════════════════════════
        # 第四章：淨水場規劃
        # ══════════════════════════════════════════════════
        tp = outputs.get('agent_004', {}).get('content', {})
        if tp:
            lines.append("## 第四章 淨水場規劃")
            lines.append("")
            
            # 4.1 廠址評估 —— 先論述
            site = tp.get('site_evaluation', {})
            if site:
                lines.append("### 4.1 廠址評估")
                lines.append("")
                lines.extend(render_reasoning(tp, ['廠址條件評估']))
                
                lines.append(f"- **用地面積**: {site.get('site_area_m2', 0):,} m²")
                lines.append(f"- **充足性**: {site.get('sufficiency', '')}")
                lines.append(f"- **優點**: {', '.join(site.get('advantages', []))}")
                lines.append("")
            
            # 4.2 處理流程 —— 先論述再表格
            process = tp.get('treatment_process_design', {})
            if process:
                lines.append("### 4.2 處理流程設計")
                lines.append("")
                lines.extend(render_reasoning(tp, ['處理流程設計推導']))
                
                lines.append(f"- **設計處理量**: {process.get('design_capacity_cmd', 0):,.0f} CMD")
                lines.append(f"- **尖峰處理量**: {process.get('peak_capacity_cmd', 0):,.0f} CMD")
                lines.append("")
                flow_steps = process.get('process_flow', [])
                if flow_steps:
                    lines.append(f"| 步驟 | 單元 | 功能 |")
                    lines.append(f"|------|------|------|")
                    for step in flow_steps:
                        lines.append(f"| {step.get('step', '')} | {step.get('unit', '')} | {step.get('function', '')} |")
                    lines.append("")
            
            # 4.3 單元設計 —— 先論述再表格
            unit = tp.get('unit_design', {})
            if unit:
                lines.append("### 4.3 單元設計參數")
                lines.append("")
                lines.extend(render_reasoning(tp, ['各單元尺寸計算']))
                
                lines.append(f"| 單元 | 關鍵參數 |")
                lines.append(f"|------|---------|")
                rm = unit.get('rapid_mixing', {})
                if rm:
                    lines.append(f"| 快混池 | 容積 {rm.get('volume_m3', 0):.1f} m³，停留 {rm.get('retention_time_sec', 0)} 秒 |")
                fl = unit.get('flocculation', {})
                if fl:
                    lines.append(f"| 慢混池 | 容積 {fl.get('volume_m3', 0):.1f} m³，停留 {fl.get('retention_time_min', 0)} 分鐘 |")
                sd = unit.get('sedimentation', {})
                if sd:
                    lines.append(f"| 沉澱池 | 面積 {sd.get('area_m2', 0):.1f} m²，深度 {sd.get('depth_m', 0)} m |")
                ft = unit.get('filtration', {})
                if ft:
                    lines.append(f"| 過濾池 | 面積 {ft.get('area_m2', 0):.1f} m²，濾速 {ft.get('filtration_rate_m_hr', 0)} m/hr |")
                cw = unit.get('clearwell', {})
                if cw:
                    lines.append(f"| 清水池 | 容積 {cw.get('volume_m3', 0):,.0f} m³，停留 {cw.get('retention_time_hr', 0)} 小時 |")
                lines.append("")
            
            # 4.4 擴充規劃 —— 先論述再表格
            expansion = tp.get('expansion_planning', {})
            if expansion:
                phases = expansion.get('phased_implementation', [])
                if phases:
                    lines.append("### 4.4 擴充規劃")
                    lines.append("")
                    lines.extend(render_reasoning(tp, ['擴充策略規劃']))
                    
                    lines.append(f"| 期程 | 處理量 (CMD) | 時程 |")
                    lines.append(f"|------|-------------|------|")
                    for p in phases:
                        lines.append(f"| 第 {p.get('phase', '')} 期 | {p.get('capacity', 0):,.0f} | {p.get('timeline', '')} |")
                    lines.append("")
            
            lines.append("---")
            lines.append("")

        # ══════════════════════════════════════════════════
        # 第五章：整體規劃
        # ══════════════════════════════════════════════════
        integration = outputs.get('agent_005', {}).get('content', {})
        if integration:
            lines.append("## 第五章 整體規劃")
            lines.append("")
            
            summary_data = integration.get('integration_summary', {})
            if summary_data:
                lines.append(f"- **專案範圍**: {summary_data.get('project_scope', '')}")
                lines.append(f"- **涉及專業**: {', '.join(summary_data.get('involved_disciplines', []))}")
                lines.append(f"- **整體可行性**: {summary_data.get('overall_feasibility', '')}")
                lines.append("")
            
            # 5.1 系統容量匹配 + 衝突識別
            lines.append("### 5.1 系統整合分析")
            lines.append("")
            lines.extend(render_reasoning(integration, ['系統容量匹配分析', '專業間衝突識別']))
            
            opt_recs = integration.get('optimization_recommendations', [])
            if opt_recs:
                lines.append("### 5.2 優化建議")
                lines.append("")
                for rec in opt_recs:
                    lines.append(f"- {rec}")
                lines.append("")
            
            # 5.3 實施策略 —— 先論述再表格
            impl = integration.get('implementation_strategy', {})
            if impl:
                lines.append("### 5.3 實施策略")
                lines.append("")
                lines.extend(render_reasoning(integration, ['實施策略論述']))
                
                lines.append(f"| 階段 | 名稱 | 工期 | 主要工作 |")
                lines.append(f"|------|------|------|---------|")
                for phase_key in sorted(impl.keys()):
                    phase = impl[phase_key]
                    activities = '、'.join(phase.get('key_activities', []))
                    lines.append(f"| {phase_key} | {phase.get('name', '')} | {phase.get('duration', '')} | {activities} |")
                lines.append("")
            
            # 5.4 風險管理 —— 先論述再表格
            risk_plan = integration.get('risk_management_plan', {})
            if risk_plan:
                lines.append("### 5.4 風險管理")
                lines.append("")
                lines.extend(render_reasoning(integration, ['風險整合評估']))
                
                lines.append(f"| 風險 | 機率 | 影響 | 緩解措施 |")
                lines.append(f"|------|------|------|---------|")
                for category, risks in risk_plan.items():
                    if isinstance(risks, list):
                        for r in risks:
                            lines.append(f"| {r.get('risk', '')} | {r.get('probability', '')} | {r.get('impact', '')} | {r.get('mitigation', '')} |")
                lines.append("")
            
            lines.append("---")
            lines.append("")

        # ══════════════════════════════════════════════════
        # 第六章：財務分析
        # ══════════════════════════════════════════════════
        financial = outputs.get('agent_006', {}).get('content', {})
        if financial:
            lines.append("## 第六章 財務分析")
            lines.append("")
            
            # 6.1 工程成本 —— 先論述再表格
            cost = financial.get('cost_estimation', {})
            if cost:
                lines.append("### 6.1 工程成本估算")
                lines.append("")
                lines.extend(render_reasoning(financial, ['工程成本估算邏輯']))
                
                cc = cost.get('construction_costs', {})
                lines.append(f"| 項目 | 金額 (元) |")
                lines.append(f"|------|----------|")
                for item_name, item_data in cc.items():
                    if isinstance(item_data, dict):
                        lines.append(f"| {item_name} | {item_data.get('subtotal', 0):,.0f} |")
                lines.append(f"| **總工程成本** | **{cost.get('total_construction_cost', 0):,.0f}** |")
                lines.append("")
                
                # 6.2 營運成本 —— 先論述再表格
                op = cost.get('annual_operation_costs', {})
                if op:
                    lines.append("### 6.2 年營運成本")
                    lines.append("")
                    lines.extend(render_reasoning(financial, ['營運成本分析']))
                    
                    lines.append(f"| 項目 | 金額 (元/年) |")
                    lines.append(f"|------|-------------|")
                    for k, v in op.items():
                        lines.append(f"| {k} | {v:,.0f} |")
                    lines.append(f"| **合計** | **{cost.get('total_annual_operation', 0):,.0f}** |")
                    lines.append("")
            
            # 6.3 財務指標 —— 先論述再表格
            indicators = financial.get('financial_indicators', {})
            if indicators:
                lines.append("### 6.3 財務指標")
                lines.append("")
                lines.extend(render_reasoning(financial, ['財務可行性論證']))
                
                lines.append(f"| 指標 | 數值 |")
                lines.append(f"|------|------|")
                lines.append(f"| NPV | {indicators.get('npv_ntd', 0):,.0f} 元 |")
                lines.append(f"| IRR | {indicators.get('irr_percent', 0):.2f}% |")
                lines.append(f"| 投資回收期 | {indicators.get('payback_period_years', 0):.1f} 年 |")
                lines.append(f"| B/C 比 | {indicators.get('bc_ratio', 0):.2f} |")
                lines.append(f"| **評估結果** | **{indicators.get('assessment', '')}** |")
                lines.append("")
            
            # 6.4 資金籌措與敏感性分析
            sensitivity_reasoning = render_reasoning(financial, ['資金籌措與敏感性分析'])
            if sensitivity_reasoning:
                lines.append("### 6.4 資金籌措與敏感性分析")
                lines.append("")
                lines.extend(sensitivity_reasoning)
            
            lines.append("---")
            lines.append("")

        # ══════════════════════════════════════════════════
        # 第七章：結論與建議
        # ══════════════════════════════════════════════════
        lines.append("## 第七章 結論與建議")
        lines.append("")
        
        # 報告架構設計思路
        arch_reasoning = render_reasoning(report_data, ['報告架構設計思路'])
        if arch_reasoning:
            lines.extend(arch_reasoning)
        
        quality = report_data.get('quality_check', {})
        if quality:
            lines.append("### 品質檢查結果")
            lines.append("")
            lines.append(f"| 項目 | 結果 |")
            lines.append(f"|------|------|")
            for k, v in quality.items():
                lines.append(f"| {k} | {v} |")
            lines.append("")
        
        deliverables = report_data.get('deliverables', [])
        if deliverables:
            lines.append("### 交付物清單")
            lines.append("")
            for d in deliverables:
                lines.append(f"- {d}")
            lines.append("")
        
        # ── 圖表清單 ──
        figs_tables = report_data.get('figures_and_tables', {})
        if figs_tables:
            figs = figs_tables.get('figures', [])
            tables = figs_tables.get('tables', [])
            if figs or tables:
                lines.append("---")
                lines.append("")
                lines.append("## 附錄：圖表清單")
                lines.append("")
            if figs:
                lines.append("### 圖目錄")
                lines.append("")
                for fig in figs:
                    lines.append(f"- **{fig.get('id', '')}** {fig.get('title', '')}")
                lines.append("")
            if tables:
                lines.append("### 表目錄")
                lines.append("")
                for tbl in tables:
                    lines.append(f"- **{tbl.get('id', '')}** {tbl.get('title', '')}")
                lines.append("")
        
        lines.append("---")
        lines.append("")
        lines.append(f"*本報告由自來水公司專業報告製作智能團隊自動生成 — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        lines.append("")
        
        # 寫入檔案
        md_content = '\n'.join(lines)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        print(f"\nMarkdown 報告已匯出至: {output_path}")
        return md_content


# 使用範例
if __name__ == "__main__":
    # 創建協調器
    orchestrator = Orchestrator()
    
    # 用戶輸入範例
    user_input = {
        'project_name': '北區新市鎮供水系統評估',
        'project_description': '為北區新市鎮開發提供供水系統評估與規劃',
        'population': 50000,
        'water_demand_per_capita': 300,
        'source_type': 'river',
        'location': {
            'city': '台北市',
            'district': '北投區'
        },
        'distance': 5,
        'elevation_diff': 15,
        'site_area': 20000,
        'expansion_factor': 2.0,
        'budget': 1000000000,
        'timeline': '3年',
        'special_requirements': [
            '需考慮氣候變遷影響',
            '需預留擴充空間',
            '需符合最新飲用水標準'
        ]
    }
    
    # 執行工作流程
    result = orchestrator.execute_workflow(user_input)
    
    # 匯出結果
    orchestrator.export_results()
