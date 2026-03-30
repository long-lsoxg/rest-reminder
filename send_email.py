#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
发送邮件带附件
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os

# 配置
SMTP_SERVER = "smtp.qq.com"
SMTP_PORT = 465
SENDER_EMAIL = "Kingfisherdream@qq.com"
SENDER_PASSWORD = "kzotchkghgkkbgcd"  # 授权码
RECEIVER_EMAIL = "413421829@qq.com"

def send_email_with_attachment(subject, body, attachment_path):
    """发送带附件的邮件"""
    
    # 创建邮件
    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECEIVER_EMAIL
    msg['Subject'] = subject
    
    # 添加正文
    msg.attach(MIMEText(body, 'plain', 'utf-8'))
    
    # 添加附件
    if os.path.exists(attachment_path):
        with open(attachment_path, 'rb') as f:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(f.read())
            encoders.encode_base64(part)
            filename = os.path.basename(attachment_path)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename="{filename}"'
            )
            msg.attach(part)
            print(f"✅ 附件已添加：{filename}")
    else:
        print(f"❌ 附件不存在：{attachment_path}")
        return False
    
    # 发送邮件
    try:
        print(f"📧 正在发送邮件到 {RECEIVER_EMAIL}...")
        server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT)
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        print("✅ 邮件发送成功！")
        return True
    except Exception as e:
        print(f"❌ 邮件发送失败：{e}")
        return False

if __name__ == "__main__":
    subject = "Rest Reminder v2.2 - 自动开始休息 + 锁屏暂停 + 统计优化"
    
    body = """刘工好！

这是 v2.2 新版，根据你的建议优化了！

【v2.2 新功能】

1. 休息自动开始倒计时
   - 点"开始休息"后自动倒计时
   - 不需要再手动点开始按钮

2. 锁屏/睡眠检测
   - 按 Win+L 锁屏 → 倒计时自动暂停
   - 解锁 → 自动恢复
   - 开会、吃饭时锁屏就不会白计时了！

3. 统计显示优化
   - 清楚说明什么时候计数
   - 工作会话：工作倒计时结束算 1 次
   - 休息会话：休息倒计时结束算 1 次
   - 显示平均每次工作时长

【统计逻辑说明】

| 事件 | 何时计数 |
|------|----------|
| 工作会话 +1 | 工作倒计时结束时 |
| 休息会话 +1 | 休息倒计时结束时 |
| 工作分钟 +1 | 工作期间每分钟 |
| 休息分钟 +1 | 休息期间每分钟 |

举例：工作 45 分钟 → 休息 5 分钟 → 工作 45 分钟
统计显示：工作 2 次（90 分钟），休息 1 次（5 分钟）

【使用说明】

方式 A：直接运行（推荐）
1. 解压到 C:\\rest-reminder\\
2. 双击 run_simple.bat
3. 首次运行自动安装依赖

方式 B：打包成 EXE
1. 双击 build_simple.bat
2. 等待 1-3 分钟
3. 在 release\\ 获得 EXE

方式 C：开机自启动
1. 双击 setup_autostart.bat
2. 之后开机自动运行

【如果遇到问题】
用 CMD 方式运行查看错误：
1. Win+R → 输入 cmd 回车
2. cd /d C:\\rest-reminder
3. run_simple.bat

有问题随时告诉我！记得按时休息~

---
蛋蛋出品
"""
    
    attachment = "/home/admin/.openclaw/workspace/rest-reminder/rest-reminder-v2.2.zip"
    
    send_email_with_attachment(subject, body, attachment)
