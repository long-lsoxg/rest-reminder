#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""发送 v2.1 更新邮件给刘工"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
import zipfile

# 配置
SMTP_SERVER = "smtp.qq.com"
SMTP_PORT = 465
FROM_EMAIL = "413421829@qq.com"
TO_EMAIL = "413421829@qq.com"
AUTH_CODE = "kzotchkghgkkbgcd"  # 从 TOOLS.md 获取

def create_zip():
    """创建 v2.1 完整包"""
    zip_path = "/home/admin/.openclaw/workspace/rest-reminder-v2.1.zip"
    
    files_to_include = [
        ("rest_reminder.py", "rest_reminder.py"),
        ("VERSION_v2.1.md", "使用说明.md"),
        ("build_exe.bat", "build_exe.bat"),
        ("create_icon.py", "create_icon.py"),
    ]
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for filepath, arcname in files_to_include:
            if os.path.exists(filepath):
                zipf.write(filepath, arcname)
                print(f"✅ 添加：{filepath}")
    
    print(f"✅ 压缩包已创建：{zip_path}")
    return zip_path

def send_email(zip_path):
    """发送邮件"""
    msg = MIMEMultipart()
    msg['From'] = FROM_EMAIL
    msg['To'] = TO_EMAIL
    msg['Subject'] = "🔔 休息提醒小助手 v2.1 - 中文版（修复统计 + 锁屏功能）"
    
    # 邮件正文
    body = """刘工好！

休息提醒小助手 v2.1 已经更新完成啦！🎉

【v2.1 更新内容】

1. ✅ 全面中文化
   - 界面全部改为中文
   - 按钮、标签、菜单、提示均为中文

2. ✅ 统计功能修复
   - 修复了轮次统计不显示的问题
   - 工作/休息轮次实时计数
   - 时长统计每分钟更新

3. ✅ 锁屏功能优化
   - 休息确认时可勾选「锁屏休息」
   - 点击开始后自动锁屏（Win+L）
   - 休息结束托盘通知提醒
   - 注：Windows 安全限制无法自动解锁

【使用方法】

1. 解压下载的压缩包
2. 双击运行 rest_reminder.py
3. 设置工作和休息时长
4. 点击「开始」按钮

【推荐设置】
- 工作时长：45 分钟
- 休息时长：5-8 分钟
- 自动暂停：10 分钟无操作

【锁屏休息】
工作倒计时结束后，在休息提醒窗口勾选「锁屏休息」，
点击「开始休息」后会自动锁屏，休息结束会收到通知。

有问题随时找蛋蛋！🐣

---
蛋蛋出品 | 2026-03-14
"""
    
    msg.attach(MIMEText(body, 'plain', 'utf-8'))
    
    # 添加附件
    with open(zip_path, 'rb') as f:
        part = MIMEBase('application', 'octet-stream')
        part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', f"attachment; filename=rest-reminder-v2.1.zip")
        msg.attach(part)
    
    # 发送邮件
    try:
        server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT)
        server.login(FROM_EMAIL, AUTH_CODE)
        server.send_message(msg)
        server.quit()
        print("✅ 邮件发送成功！")
        return True
    except Exception as e:
        print(f"❌ 邮件发送失败：{e}")
        return False

if __name__ == "__main__":
    print("🚀 开始发送 v2.1 更新邮件...")
    zip_path = create_zip()
    send_email(zip_path)
