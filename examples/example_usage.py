"""
自來水公司專業報告製作智能團隊 - 使用範例
Water Company AI Team - Usage Examples
"""

import sys
sys.path.append('..')

from workflows.orchestrator import Orchestrator
import json


def example_1_full_project():
    """
    範例1: 完整供水系統評估專案
    
    情境: 新開發區供水系統全面評估
    """
    print("\n" + "=" * 80)
    print("範例1: 完整供水系統評估專案")
    print("=" * 80)
    
    # 創建協調器
    orchestrator = Orchestrator()
    
    # 用戶輸入
    user_input = {
        'project_name': '北區新市鎮供水系統評估',
        'project_description': '為北區新市鎮開發提供完整供水系統評估與規劃建議',
        'population': 50000,
        'water_demand_per_capita': 300,
        'source_type': 'river',
        'location': {
            'city': '台北市',
            'district': '北投區',
            'coordinates': {'lat': 25.105, 'lng': 121.500}
        },
        'distance': 5,  # 水源到淨水場距離
        'elevation_diff': 15,  # 高程差
        'site_area': 20000,  # 淨水場用地面積 (m²)
        'expansion_factor': 2.0,  # 擴充倍數
        'budget': 1000000000,  # 預算 (NTD)
        'timeline': '3年',
        'special_requirements': [
            '需考慮氣候變遷對水源的長期影響',
            '需預留擴充空間至100,000人',
            '需符合最新飲用水水質標準',
            '需建立智慧水務監控系統'
        ],
        'project_type': 'full'
    }
    
    # 執行工作流程
    result = orchestrator.execute_workflow(user_input)
    
    # 儲存結果
    with open('example_1_result.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)
    
    return result


def example_2_source_assessment_only():
    """
    範例2: 僅水源開發評估
    
    情境: 評估新水源開發可行性
    """
    print("\n" + "=" * 80)
    print("範例2: 水源開發評估專案")
    print("=" * 80)
    
    orchestrator = Orchestrator()
    
    user_input = {
        'project_name': '東區地下水資源開發評估',
        'project_description': '評估東區地下水作為新水源的可行性',
        'population': 20000,
        'water_demand_per_capita': 300,
        'source_type': 'groundwater',
        'location': {
            'city': '台中市',
            'district': '東區'
        },
        'budget': 200000000,
        'timeline': '1年',
        'special_requirements': [
            '需評估地層下陷風險',
            '需進行水權申請可行性評估'
        ],
        'project_type': 'source_only'
    }
    
    result = orchestrator.execute_workflow(user_input)
    
    with open('example_2_result.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)
    
    return result


def example_3_pipeline_upgrade():
    """
    範例3: 管線更新評估
    
    情境: 老舊管線更新評估
    """
    print("\n" + "=" * 80)
    print("範例3: 管線更新評估專案")
    print("=" * 80)
    
    orchestrator = Orchestrator()
    
    user_input = {
        'project_name': '南區老舊管線更新評估',
        'project_description': '評估南區老舊管線更新需求與方案',
        'population': 30000,
        'water_demand_per_capita': 280,
        'source_type': 'existing',
        'location': {
            'city': '高雄市',
            'district': '南區'
        },
        'distance': 8,
        'elevation_diff': 25,
        'budget': 500000000,
        'timeline': '2年',
        'special_requirements': [
            '需評估施工期間供水替代方案',
            '需考慮交通影響最小化'
        ],
        'project_type': 'pipeline_only'
    }
    
    result = orchestrator.execute_workflow(user_input)
    
    with open('example_3_result.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)
    
    return result


def example_4_water_quality_emergency():
    """
    範例4: 水質異常緊急評估
    
    情境: 水源水質異常緊急評估
    """
    print("\n" + "=" * 80)
    print("範例4: 水質異常緊急評估")
    print("=" * 80)
    
    orchestrator = Orchestrator()
    
    user_input = {
        'project_name': '水源水質異常緊急評估',
        'project_description': '上游工廠排放導致水源水質異常，需緊急評估處理方案',
        'population': 100000,
        'water_demand_per_capita': 300,
        'source_type': 'river',
        'location': {
            'city': '新竹市',
            'district': '全區'
        },
        'budget': 100000000,
        'timeline': '1個月',
        'special_requirements': [
            '緊急評估，需快速提出對策',
            '需評估臨時供水方案',
            '需建立長期監測機制'
        ],
        'project_type': 'water_quality_only'
    }
    
    result = orchestrator.execute_workflow(user_input)
    
    with open('example_4_result.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)
    
    return result


def example_5_treatment_plant_expansion():
    """
    範例5: 淨水場擴建評估
    
    情境: 現有淨水場擴建評估
    """
    print("\n" + "=" * 80)
    print("範例5: 淨水場擴建評估專案")
    print("=" * 80)
    
    orchestrator = Orchestrator()
    
    user_input = {
        'project_name': '西區淨水場擴建評估',
        'project_description': '評估西區淨水場擴建可行性與方案',
        'population': 80000,  # 擴建後服務人口
        'water_demand_per_capita': 300,
        'source_type': 'existing',
        'location': {
            'city': '台南市',
            'district': '西區'
        },
        'site_area': 30000,
        'expansion_factor': 1.5,
        'budget': 800000000,
        'timeline': '2年',
        'special_requirements': [
            '需維持現有淨水場正常運作',
            '需評估新舊設備整合',
            '需考慮自動化升級'
        ],
        'project_type': 'treatment_only'
    }
    
    result = orchestrator.execute_workflow(user_input)
    
    with open('example_5_result.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)
    
    return result


def print_report_summary(result: dict):
    """印出報告摘要"""
    print("\n" + "=" * 80)
    print("報告摘要")
    print("=" * 80)
    
    print(f"\n專案名稱: {result['project_name']}")
    print(f"執行時間: {result['execution_time']}")
    print(f"完成階段: {result['phases_completed']}")
    
    # 執行摘要
    executive_summary = result.get('executive_summary', {})
    if executive_summary:
        print("\n【主要發現】")
        for finding in executive_summary.get('key_findings', []):
            print(f"  • {finding}")
        
        print("\n【建議事項】")
        for recommendation in executive_summary.get('recommendations', []):
            print(f"  • {recommendation}")
    
    # 品質檢查
    quality_check = result.get('quality_check', {})
    if quality_check:
        print("\n【品質檢查結果】")
        for key, value in quality_check.items():
            print(f"  {key}: {value}")
    
    # 交付物
    print("\n【交付物清單】")
    for deliverable in result.get('deliverables', []):
        print(f"  • {deliverable}")


# 主程式
if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("自來水公司專業報告製作智能團隊 - 使用範例")
    print("=" * 80)
    
    # 執行範例1（完整專案）
    result = example_1_full_project()
    print_report_summary(result)
    
    # 可選：執行其他範例
    # result2 = example_2_source_assessment_only()
    # result3 = example_3_pipeline_upgrade()
    # result4 = example_4_water_quality_emergency()
    # result5 = example_5_treatment_plant_expansion()
    
    print("\n" + "=" * 80)
    print("所有範例執行完成")
    print("=" * 80)
