#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
课表管理工具演示脚本
快速体验所有功能
"""

from course_schedule_manager import CourseScheduleManager
import os

def run_demo():
    """运行演示程序"""
    print("🎓 课表管理工具 - 快速演示")
    print("=" * 50)
    
    # 创建管理器实例
    manager = CourseScheduleManager()
    
    # 检查示例文件是否存在
    sample_file = "sample_schedule.csv"
    if not os.path.exists(sample_file):
        print(f"❌ 找不到示例文件: {sample_file}")
        print("💡 请确保 sample_schedule.csv 文件存在")
        return
    
    print("📁 步骤1: 加载示例课表...")
    if manager.load_excel_schedule(sample_file):
        print("✅ 示例课表加载成功!")
        
        print("\n📊 步骤2: 解析课表数据...")
        if manager.parse_schedule_data():
            print("✅ 课表数据解析成功!")
            
            print("\n📅 步骤3: 显示周视图...")
            manager.generate_weekly_view()
            
            print("\n💾 步骤4: 导出多种格式...")
            manager.export_to_formats()
            
            print("\n🔔 步骤5: 设置提醒功能...")
            manager.setup_notifications()
            
            print("\n🎉 演示完成!")
            print("📋 生成的文件:")
            print("  - my_schedule.html (美观的HTML课表)")
            print("  - my_schedule.json (JSON数据)")
            print("  - my_schedule.csv (CSV表格)")
            print("  - course_reminder.sh (提醒脚本)")
            
        else:
            print("❌ 课表数据解析失败")
    else:
        print("❌ 示例课表加载失败")

if __name__ == "__main__":
    run_demo()