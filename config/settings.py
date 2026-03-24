"""
自來水公司專業報告製作智能團隊 - 設定檔
Water Company AI Team - Settings
"""

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class AgentConfig:
    """Agent設定"""
    agent_id: str
    agent_name: str
    role: str
    enabled: bool = True
    timeout_seconds: int = 300
    max_retries: int = 3


@dataclass
class WorkflowConfig:
    """工作流程設定"""
    parallel_execution: bool = True
    max_parallel_agents: int = 4
    enable_conflict_detection: bool = True
    enable_quality_check: bool = True
    save_intermediate_results: bool = True


@dataclass
class ReportConfig:
    """報告設定"""
    default_language: str = 'zh-TW'
    include_executive_summary: bool = True
    include_detailed_analysis: bool = True
    include_financial_analysis: bool = True
    include_risk_assessment: bool = True
    output_formats: List[str] = None
    
    def __post_init__(self):
        if self.output_formats is None:
            self.output_formats = ['json', 'pdf', 'docx']


@dataclass
class SystemConfig:
    """系統設定"""
    debug_mode: bool = False
    log_level: str = 'INFO'
    output_directory: str = 'output'
    temp_directory: str = 'temp'
    max_file_size_mb: int = 100


# 預設Agent設定
DEFAULT_AGENT_CONFIGS = {
    'agent_001': AgentConfig(
        agent_id='agent_001',
        agent_name='水源開發專家',
        role='source_expert'
    ),
    'agent_002': AgentConfig(
        agent_id='agent_002',
        agent_name='導送水管工程師',
        role='pipeline_engineer'
    ),
    'agent_003': AgentConfig(
        agent_id='agent_003',
        agent_name='水質分析師',
        role='water_quality_analyst'
    ),
    'agent_004': AgentConfig(
        agent_id='agent_004',
        agent_name='淨水場規劃師',
        role='treatment_plant_planner'
    ),
    'agent_005': AgentConfig(
        agent_id='agent_005',
        agent_name='方案總工程師',
        role='chief_engineer'
    ),
    'agent_006': AgentConfig(
        agent_id='agent_006',
        agent_name='財務分析師',
        role='financial_analyst'
    ),
    'agent_007': AgentConfig(
        agent_id='agent_007',
        agent_name='評估報告撰寫員',
        role='report_writer'
    )
}

# 設計參數預設值
DEFAULT_DESIGN_PARAMETERS = {
    # 水源設計參數
    'source': {
        'design_guarantee_rate': 0.95,  # 設計保證率
        'peak_factor': 1.5,             # 尖峰係數
        'fire_demand_duration_hours': 2,  # 消防用水持續時間
    },
    
    # 管線設計參數
    'pipeline': {
        'min_velocity_ms': 0.6,         # 最小流速 (m/s)
        'max_velocity_ms': 3.0,         # 最大流速 (m/s)
        'hazen_williams_c': 100,        # 管壁粗糙係數
        'min_pressure_m': 15,           # 最小服務水頭 (m)
        'max_pressure_m': 80,           # 最大服務水頭 (m)
    },
    
    # 淨水場設計參數
    'treatment': {
        'rapid_mix_retention_sec': 60,      # 快混停留時間 (秒)
        'flocculation_retention_min': 20,   # 膠凝停留時間 (分鐘)
        'sedimentation_rate_m_day': 30,     # 沉澱池表面負荷 (m/day)
        'filtration_rate_m_hr': 5,          # 過濾速率 (m/hr)
        'clearwell_retention_hr': 12,       # 清水池停留時間 (小時)
        'chlorine_contact_time_min': 30,    # 氯接觸時間 (分鐘)
    },
    
    # 水質標準
    'water_quality': {
        'turbidity_ntu_max': 2,         # 濁度上限
        'ph_min': 6.0,                  # pH下限
        'ph_max': 8.5,                  # pH上限
        'free_chlorine_min_mg_l': 0.2,  # 自由餘氯下限
        'free_chlorine_max_mg_l': 4.0,  # 自由餘氯上限
    }
}

# 成本估算參數
DEFAULT_COST_PARAMETERS = {
    # 管材單價 (元/公尺，依管徑)
    'pipe_unit_cost': {
        300: 4500,
        400: 6000,
        500: 7500,
        600: 9000,
        700: 10500,
        800: 12000,
        900: 13500,
        1000: 15000,
        1200: 18000,
    },
    
    # 淨水場單位成本 (元/m³/day)
    'treatment_plant_unit_cost': {
        'civil': 10000,         # 土建
        'mechanical': 5000,     # 機械
        'electrical': 2500,     # 電氣
        'instrumentation': 2000,  # 儀控
    },
    
    # 營運成本參數
    'operation_cost': {
        'electricity_cost_per_kwh': 3.0,    # 電價 (元/度)
        'chemical_cost_per_cmd': 200,        # 藥劑成本 (元/CMD/年)
        'personnel_cost_per_person': 1000000,  # 人事成本 (元/人/年)
        'maintenance_rate': 0.02,            # 維護費率 (佔工程成本比例)
    }
}

# 專案類型設定
PROJECT_TYPES = {
    'full': {
        'name': '完整供水系統評估',
        'description': '包含水源、管線、水質、淨水場的全面評估',
        'required_agents': ['agent_001', 'agent_002', 'agent_003', 'agent_004', 
                           'agent_005', 'agent_006', 'agent_007']
    },
    'source_only': {
        'name': '水源開發評估',
        'description': '僅評估水源開發可行性',
        'required_agents': ['agent_001', 'agent_007']
    },
    'pipeline_only': {
        'name': '管線工程評估',
        'description': '僅評估管線工程規劃',
        'required_agents': ['agent_002', 'agent_007']
    },
    'water_quality_only': {
        'name': '水質評估',
        'description': '僅評估水質與處理需求',
        'required_agents': ['agent_003', 'agent_007']
    },
    'treatment_only': {
        'name': '淨水場評估',
        'description': '僅評估淨水場規劃',
        'required_agents': ['agent_004', 'agent_007']
    }
}


def get_agent_config(agent_id: str) -> AgentConfig:
    """獲取Agent設定"""
    return DEFAULT_AGENT_CONFIGS.get(agent_id)


def get_design_parameters(category: str = None) -> Dict:
    """獲取設計參數"""
    if category:
        return DEFAULT_DESIGN_PARAMETERS.get(category, {})
    return DEFAULT_DESIGN_PARAMETERS


def get_cost_parameters(category: str = None) -> Dict:
    """獲取成本參數"""
    if category:
        return DEFAULT_COST_PARAMETERS.get(category, {})
    return DEFAULT_COST_PARAMETERS


def get_project_type_config(project_type: str) -> Dict:
    """獲取專案類型設定"""
    return PROJECT_TYPES.get(project_type, PROJECT_TYPES['full'])
