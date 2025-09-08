#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
课表管理工具 - 编程小白的AI辅助项目
功能：Excel课表处理、可视化展示、上课提醒
作者：编程小白 + AI助手
"""

import pandas as pd
import os
import sys
from datetime import datetime, timedelta
import json
import platform
import subprocess
from pathlib import Path

class CourseScheduleManager:
    def __init__(self):
        self.courses_data = []
        self.schedule_df = None
        self.system_os = platform.system()
        
    def load_excel_schedule(self, file_path):
        """
        读取Excel课表文件
        支持常见的教务系统导出格式
        """
        try:
            # 根据文件扩展名选择读取方式
            if file_path.lower().endswith('.csv'):
                df = pd.read_csv(file_path, encoding='utf-8')
                print(f"✅ 成功读取CSV文件: {file_path}")
            else:
                df = pd.read_excel(file_path, sheet_name=0)
                print(f"✅ 成功读取Excel文件: {file_path}")
            
            print(f"📊 数据维度: {df.shape}")
            
            # 显示前几行数据供用户确认
            print("\n📋 数据预览:")
            print(df.head())
            
            self.schedule_df = df
            return True
            
        except Exception as e:
            print(f"❌ 读取文件失败: {str(e)}")
            print("💡 请检查文件路径是否正确，或文件是否被其他程序占用")
            return False
    
    def parse_schedule_data(self):
        """
        解析课表数据，提取课程信息
        这里提供一个通用的解析模板，用户可根据实际格式调整
        """
        if self.schedule_df is None:
            print("❌ 请先加载Excel文件")
            return False
        
        try:
            # 通用解析逻辑（智能识别列名）
            courses = []
            
            # 获取可用列名
            available_columns = self.schedule_df.columns.tolist()
            print(f"\n📋 文件包含的列: {available_columns}")
            
            # 智能匹配列名
            course_name_col = self._smart_match_column(['课程名称', '课程', '科目', '课程名'], available_columns)
            time_col = self._smart_match_column(['上课时间', '时间', '时间安排', '课程时间'], available_columns)
            location_col = self._smart_match_column(['上课地点', '地点', '教室', '课室', '地址'], available_columns)
            
            if not all([course_name_col, time_col, location_col]):
                print("\n🔧 无法自动识别列名，请手动指定:")
                if not course_name_col:
                    course_name_col = self._select_column("课程名称", available_columns)
                if not time_col:
                    time_col = self._select_column("上课时间", available_columns)
                if not location_col:
                    location_col = self._select_column("上课地点", available_columns)
            else:
                print(f"✅ 自动识别列名: 课程={course_name_col}, 时间={time_col}, 地点={location_col}")
            
            # 解析每行数据
            for index, row in self.schedule_df.iterrows():
                if pd.notna(row[course_name_col]):
                    course = {
                        'name': str(row[course_name_col]).strip(),
                        'time': str(row[time_col]) if pd.notna(row[time_col]) else '',
                        'location': str(row[location_col]) if pd.notna(row[location_col]) else '',
                        'teacher': str(row.get('教师', '')) if '教师' in row.index and pd.notna(row.get('教师', '')) else ''
                    }
                    courses.append(course)
            
            self.courses_data = courses
            print(f"✅ 成功解析 {len(courses)} 门课程")
            return True
            
        except Exception as e:
            print(f"❌ 解析课表数据失败: {str(e)}")
            return False
    
    def _smart_match_column(self, possible_names, available_columns):
        """智能匹配列名"""
        for name in possible_names:
            if name in available_columns:
                return name
        return None
    
    def _select_column(self, field_name, available_columns):
        """交互式选择列名"""
        print(f"\n请为 '{field_name}' 选择对应的列:")
        for i, col in enumerate(available_columns):
            print(f"{i+1}. {col}")
        
        while True:
            try:
                choice = int(input(f"请输入数字选择 {field_name} 对应的列 (1-{len(available_columns)}): "))
                if 1 <= choice <= len(available_columns):
                    return available_columns[choice-1]
                else:
                    print("❌ 输入无效，请重新选择")
            except ValueError:
                print("❌ 请输入数字")
    
    def generate_weekly_view(self):
        """生成周视图课表"""
        if not self.courses_data:
            print("❌ 没有课程数据，请先解析Excel文件")
            return
        
        print("\n📅 本周课程安排:")
        print("=" * 60)
        
        # 按时间排序显示课程
        for i, course in enumerate(self.courses_data, 1):
            print(f"{i:2d}. 📚 {course['name']}")
            print(f"    ⏰ 时间: {course['time']}")
            print(f"    📍 地点: {course['location']}")
            if course['teacher']:
                print(f"    👨‍🏫 教师: {course['teacher']}")
            print("-" * 40)
    
    def export_to_formats(self):
        """导出为多种格式"""
        if not self.courses_data:
            print("❌ 没有课程数据可导出")
            return
        
        # 导出为JSON
        json_file = "my_schedule.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(self.courses_data, f, ensure_ascii=False, indent=2)
        print(f"✅ 已导出JSON格式: {json_file}")
        
        # 导出为CSV
        if self.courses_data:
            df_export = pd.DataFrame(self.courses_data)
            csv_file = "my_schedule.csv"
            df_export.to_csv(csv_file, index=False, encoding='utf-8-sig')
            print(f"✅ 已导出CSV格式: {csv_file}")
        
        # 生成HTML课表
        self._generate_html_schedule()
    
    def _generate_html_schedule(self):
        """生成HTML格式的美观课表"""
        html_content = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>我的课程表</title>
    <style>
        body {
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 30px;
        }
        .course-card {
            border: 1px solid #ddd;
            border-radius: 8px;
            padding: 15px;
            margin: 10px 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        .course-name {
            font-size: 18px;
            font-weight: bold;
            margin-bottom: 8px;
        }
        .course-info {
            font-size: 14px;
            opacity: 0.9;
        }
        .footer {
            text-align: center;
            margin-top: 30px;
            color: #666;
            font-size: 12px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📚 我的课程表</h1>
"""
        
        for course in self.courses_data:
            html_content += f"""
        <div class="course-card">
            <div class="course-name">📖 {course['name']}</div>
            <div class="course-info">⏰ {course['time']}</div>
            <div class="course-info">📍 {course['location']}</div>
            {f"<div class='course-info'>👨‍🏫 {course['teacher']}</div>" if course['teacher'] else ""}
        </div>
"""
        
        html_content += """
        <div class="footer">
            <p>📱 课表工具 | 编程小白的AI项目</p>
            <p>生成时间: """ + datetime.now().strftime("%Y-%m-%d %H:%M") + """</p>
        </div>
    </div>
</body>
</html>
"""
        
        html_file = "my_schedule.html"
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"✅ 已生成HTML课表: {html_file}")
        
        # 尝试在浏览器中打开
        try:
            if self.system_os == "Darwin":  # macOS
                subprocess.run(["open", html_file])
            elif self.system_os == "Windows":
                os.startfile(html_file)
            else:  # Linux
                subprocess.run(["xdg-open", html_file])
            print("🌐 已在浏览器中打开HTML课表")
        except:
            print("💡 请手动打开 my_schedule.html 文件查看课表")
    
    def setup_notifications(self):
        """设置上课提醒功能"""
        print("\n🔔 设置上课提醒功能")
        print("=" * 40)
        
        if self.system_os == "Darwin":  # macOS
            self._setup_macos_notifications()
        elif self.system_os == "Windows":
            self._setup_windows_notifications()
        else:
            print("💡 Linux系统请手动设置cron任务")
    
    def _setup_macos_notifications(self):
        """macOS系统通知设置"""
        print("🍎 检测到macOS系统")
        
        # 创建通知脚本
        script_content = '''#!/bin/bash
# 课程提醒脚本
osascript -e 'display notification "准备上课啦！记得带课本和笔记本 📚" with title "📢 上课提醒" sound name "Glass"'
'''
        
        script_file = "course_reminder.sh"
        with open(script_file, 'w') as f:
            f.write(script_content)
        
        # 设置执行权限
        os.chmod(script_file, 0o755)
        print(f"✅ 已创建提醒脚本: {script_file}")
        print("💡 可以使用crontab设置定时提醒，例如:")
        print("   crontab -e")
        print("   添加: 0 8 * * 1-5 /path/to/course_reminder.sh  # 每周一到五早8点提醒")
    
    def _setup_windows_notifications(self):
        """Windows系统通知设置"""
        print("🪟 检测到Windows系统")
        
        try:
            # 尝试安装win10toast库
            subprocess.check_call([sys.executable, "-m", "pip", "install", "win10toast"])
            
            # 创建Windows通知脚本
            notification_script = '''
import sys
sys.path.append('.')
from win10toast import ToastNotifier
import time

def send_course_reminder():
    toaster = ToastNotifier()
    toaster.show_toast(
        "📢 上课提醒",
        "准备上课啦！记得带课本和笔记本 📚",
        duration=10,
        icon_path=None
    )

if __name__ == "__main__":
    send_course_reminder()
'''
            
            with open("windows_reminder.py", 'w', encoding='utf-8') as f:
                f.write(notification_script)
            
            print("✅ 已创建Windows提醒脚本: windows_reminder.py")
            print("💡 可以使用任务计划程序设置定时提醒")
            
        except Exception as e:
            print(f"⚠️ 设置Windows通知时出错: {str(e)}")
            print("💡 请手动安装: pip install win10toast")


def main():
    """主程序入口"""
    print("🎓 课表管理工具 - 编程小白的AI项目")
    print("=" * 50)
    
    manager = CourseScheduleManager()
    
    while True:
        print("\n📋 请选择功能:")
        print("1. 📁 加载Excel课表")
        print("2. 📊 解析课表数据")
        print("3. 📅 查看周视图")
        print("4. 💾 导出多种格式")
        print("5. 🔔 设置上课提醒")
        print("6. ❌ 退出程序")
        
        try:
            choice = input("\n请输入选项数字 (1-6): ").strip()
            
            if choice == '1':
                file_path = input("请输入Excel文件路径: ").strip()
                if file_path.startswith('"') and file_path.endswith('"'):
                    file_path = file_path[1:-1]  # 去除引号
                manager.load_excel_schedule(file_path)
                
            elif choice == '2':
                manager.parse_schedule_data()
                
            elif choice == '3':
                manager.generate_weekly_view()
                
            elif choice == '4':
                manager.export_to_formats()
                
            elif choice == '5':
                manager.setup_notifications()
                
            elif choice == '6':
                print("👋 感谢使用课表管理工具！")
                break
                
            else:
                print("❌ 无效选项，请重新选择")
                
        except KeyboardInterrupt:
            print("\n\n👋 程序已退出")
            break
        except Exception as e:
            print(f"❌ 程序出错: {str(e)}")
            print("💡 请重试或检查输入")


if __name__ == "__main__":
    main()