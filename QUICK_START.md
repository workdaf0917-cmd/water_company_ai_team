# 快速啟動指南

## 5分鐘快速上手

### 步驟1: 安裝

```bash
# 複製專案
cd water_company_ai_team

# 目前僅需Python 3.8+，無需額外套件
python --version
```

### 步驟2: 執行範例

```bash
# 執行使用範例
cd examples
python example_usage.py
```

### 步驟3: 自訂專案

```python
from workflows.orchestrator import Orchestrator

# 創建協調器
orchestrator = Orchestrator()

# 定義您的專案
my_project = {
    'project_name': '我的供水專案',
    'population': 30000,
    'water_demand_per_capita': 300,
    'source_type': 'river',
    'budget': 500000000,
    'timeline': '2年'
}

# 執行
result = orchestrator.execute_workflow(my_project)

# 查看結果
print(result['executive_summary'])
```

---

## 常見使用情境

### 情境1: 新市鎮開發評估

```python
project = {
    'project_name': '新市鎮供水評估',
    'population': 50000,
    'water_demand_per_capita': 300,
    'source_type': 'river',
    'distance': 5,
    'site_area': 20000,
    'budget': 1000000000
}
```

### 情境2: 水源替代方案

```python
project = {
    'project_name': '水源替代評估',
    'population': 20000,
    'source_type': 'groundwater',
    'project_type': 'source_only'
}
```

### 情境3: 管線更新

```python
project = {
    'project_name': '管線更新評估',
    'population': 30000,
    'distance': 8,
    'project_type': 'pipeline_only'
}
```

---

## 輸出結果說明

執行完成後，您將獲得：

```python
{
    'project_name': '專案名稱',
    'execution_time': '執行時間',
    'phases_completed': 5,  # 完成階段數
    'agent_outputs': {      # 各Agent分析結果
        'agent_001': {...},  # 水源分析
        'agent_002': {...},  # 管線分析
        'agent_003': {...},  # 水質分析
        'agent_004': {...},  # 淨水場分析
        'agent_005': {...},  # 整合分析
        'agent_006': {...},  # 財務分析
        'agent_007': {...}   # 報告
    },
    'executive_summary': {...},  # 執行摘要
    'report_structure': {...},   # 報告結構
    'deliverables': [...]        # 交付物清單
}
```

---

## 下一步

- 閱讀 [README.md](README.md) 了解完整功能
- 參考 [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) 了解系統架構
- 查看 [examples/](examples/) 更多使用範例
