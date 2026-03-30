#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rest Reminder v2.1 - 休息提醒小助手
Long-time work essential, reminds you to take breaks regularly
Features: System tray, daily stats, smart pause (idle detection)
"""

import tkinter as tk
from tkinter import ttk
import time
import threading
import os
import json
from datetime import datetime
import ctypes
import pystray
from pystray import Icon, MenuItem, Menu
from PIL import Image, ImageDraw

class RestReminder:
    def __init__(self, root):
        self.root = root
        self.root.title("Rest Reminder - 休息提醒小助手")
        self.root.geometry("420x480")
        self.root.resizable(False, False)
        self.root.attributes('-topmost', True)
        
        # Default settings
        self.work_minutes = tk.IntVar(value=45)
        self.rest_minutes = tk.IntVar(value=5)
        self.auto_pause_minutes = tk.IntVar(value=10)
        self.is_running = False
        self.is_resting = False
        self.is_paused_by_idle = False
        self.time_left = self.work_minutes.get() * 60
        self.timer_thread = None
        self.idle_thread = None
        self.config_file = "rest_config.json"
        self.stats_file = "daily_stats.json"
        self.tray_icon = None
        
        # Stats
        self.today_stats = {
            'date': datetime.now().strftime('%Y-%m-%d'),
            'work_sessions': 0,
            'rest_sessions': 0,
            'total_work_minutes': 0,
            'total_rest_minutes': 0,
            'auto_pauses': 0,
            'manual_pauses': 0
        }
        
        self.last_input_time = time.time()
        
        # Load config and stats
        self.load_config()
        self.load_stats()
        
        # Create UI
        self.create_widgets()
        self.update_display()
        
        # Start idle detection
        self.start_idle_detection()
        
        # Setup tray icon
        self.setup_tray_icon()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
    def create_widgets(self):
        # Title
        title_frame = tk.Frame(self.root, bg="#4A90E2", height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        tk.Label(
            title_frame, 
            text="休息提醒小助手 v2.1",
            font=("Microsoft YaHei", 16, "bold"),
            bg="#4A90E2",
            fg="white"
        ).pack(pady=15)
        
        # Content
        content_frame = tk.Frame(self.root, padx=20, pady=15)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Settings
        settings_frame = tk.LabelFrame(content_frame, text="时间设置", font=("Microsoft YaHei", 10, "bold"), padx=10, pady=10)
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Work duration
        work_frame = tk.Frame(settings_frame)
        work_frame.pack(fill=tk.X, pady=3)
        tk.Label(work_frame, text="工作时长:", font=("Microsoft YaHei", 10), width=10, anchor='w').pack(side=tk.LEFT)
        self.work_spin = ttk.Spinbox(work_frame, from_=10, to=120, width=5, textvariable=self.work_minutes, command=self.on_config_change)
        self.work_spin.pack(side=tk.LEFT, padx=5)
        tk.Label(work_frame, text="分钟", font=("Microsoft YaHei", 10)).pack(side=tk.LEFT)
        
        # Rest duration
        rest_frame = tk.Frame(settings_frame)
        rest_frame.pack(fill=tk.X, pady=3)
        tk.Label(rest_frame, text="休息时长:", font=("Microsoft YaHei", 10), width=10, anchor='w').pack(side=tk.LEFT)
        self.rest_spin = ttk.Spinbox(rest_frame, from_=1, to=30, width=5, textvariable=self.rest_minutes, command=self.on_config_change)
        self.rest_spin.pack(side=tk.LEFT, padx=5)
        tk.Label(rest_frame, text="分钟", font=("Microsoft YaHei", 10)).pack(side=tk.LEFT)
        
        # Auto-pause
        idle_frame = tk.Frame(settings_frame)
        idle_frame.pack(fill=tk.X, pady=3)
        tk.Label(idle_frame, text="自动暂停:", font=("Microsoft YaHei", 10), width=10, anchor='w').pack(side=tk.LEFT)
        self.idle_spin = ttk.Spinbox(idle_frame, from_=5, to=60, width=5, textvariable=self.auto_pause_minutes, command=self.on_config_change)
        self.idle_spin.pack(side=tk.LEFT, padx=5)
        tk.Label(idle_frame, text="分钟无操作", font=("Microsoft YaHei", 9), fg="#666").pack(side=tk.LEFT)
        
        # Timer display
        timer_frame = tk.Frame(content_frame, bg="#F0F0F0", relief=tk.RIDGE, bd=2)
        timer_frame.pack(fill=tk.X, pady=(0, 10), ipady=15)
        
        self.status_label = tk.Label(timer_frame, text="准备就绪", font=("Microsoft YaHei", 12, "bold"), bg="#F0F0F0", fg="#666")
        self.status_label.pack(pady=(5, 0))
        
        self.time_label = tk.Label(timer_frame, text="45:00", font=("Consolas", 36, "bold"), bg="#F0F0F0", fg="#333")
        self.time_label.pack(pady=5)
        
        self.idle_status_label = tk.Label(timer_frame, text="", font=("Microsoft YaHei", 9), bg="#F0F0F0", fg="#FF9800")
        self.idle_status_label.pack(pady=2)
        
        # Control buttons
        btn_frame = tk.Frame(content_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.start_btn = tk.Button(btn_frame, text="开始", font=("Microsoft YaHei", 11, "bold"), bg="#4CAF50", fg="white", width=10, command=self.toggle_timer)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.reset_btn = tk.Button(btn_frame, text="重置", font=("Microsoft YaHei", 11), bg="#FF9800", fg="white", width=8, command=self.reset_timer)
        self.reset_btn.pack(side=tk.LEFT, padx=5)
        
        # Stats
        stats_frame = tk.LabelFrame(content_frame, text="今日统计", font=("Microsoft YaHei", 10, "bold"), padx=10, pady=10)
        stats_frame.pack(fill=tk.BOTH, expand=True)
        
        self.stats_text = tk.Text(stats_frame, font=("Microsoft YaHei", 9), height=8, wrap=tk.WORD, state=tk.DISABLED, bg="#FAFAFA")
        self.stats_text.pack(fill=tk.BOTH, expand=True)
        
        tk.Button(stats_frame, text="刷新", font=("Microsoft YaHei", 9), command=self.update_stats_display).pack(pady=(5, 0))
        
        # Tip
        tk.Label(content_frame, text="提示：站起来走动、喝水、看看远方、转转脖子", font=("Microsoft YaHei", 9), fg="#888", wraplength=350).pack(pady=(5, 0))
        
    def load_config(self):
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.work_minutes.set(config.get('work_minutes', 45))
                    self.rest_minutes.set(config.get('rest_minutes', 5))
                    self.auto_pause_minutes.set(config.get('auto_pause_minutes', 10))
                print(f"[OK] Config loaded: {config}")
        except Exception as e:
            print(f"[ERROR] Load config failed: {e}")
            
    def save_config(self):
        try:
            config = {
                'work_minutes': self.work_minutes.get(),
                'rest_minutes': self.rest_minutes.get(),
                'auto_pause_minutes': self.auto_pause_minutes.get()
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            print(f"[OK] Config saved: {config}")
        except Exception as e:
            print(f"[ERROR] Save config failed: {e}")
            
    def load_stats(self):
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            if os.path.exists(self.stats_file):
                with open(self.stats_file, 'r', encoding='utf-8') as f:
                    all_stats = json.load(f)
                    for stat in all_stats:
                        if stat.get('date') == today:
                            self.today_stats = stat
                            break
                    else:
                        self.today_stats = {
                            'date': today,
                            'work_sessions': 0,
                            'rest_sessions': 0,
                            'total_work_minutes': 0,
                            'total_rest_minutes': 0,
                            'auto_pauses': 0,
                            'manual_pauses': 0
                        }
                        all_stats.append(self.today_stats)
                        self.save_all_stats(all_stats)
            else:
                self.save_all_stats([self.today_stats])
        except Exception as e:
            print(f"[ERROR] Load stats failed: {e}")
            
    def save_all_stats(self, all_stats):
        try:
            with open(self.stats_file, 'w', encoding='utf-8') as f:
                json.dump(all_stats, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[ERROR] Save stats failed: {e}")
            
    def save_today_stats(self):
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            if os.path.exists(self.stats_file):
                with open(self.stats_file, 'r', encoding='utf-8') as f:
                    all_stats = json.load(f)
            else:
                all_stats = []
            
            found = False
            for i, stat in enumerate(all_stats):
                if stat.get('date') == today:
                    all_stats[i] = self.today_stats
                    found = True
                    break
            
            if not found:
                all_stats.append(self.today_stats)
            
            self.save_all_stats(all_stats)
        except Exception as e:
            print(f"[ERROR] Save today stats failed: {e}")
            
    def on_config_change(self):
        if not self.is_running:
            self.time_left = self.work_minutes.get() * 60
            self.update_display()
        self.save_config()
        
    def update_display(self):
        minutes = self.time_left // 60
        seconds = self.time_left % 60
        self.time_label.config(text=f"{minutes:02d}:{seconds:02d}")
        
        if self.is_paused_by_idle:
            self.status_label.config(text="已暂停（无操作）", fg="#FF9800")
            self.time_label.config(fg="#FF9800")
        elif self.is_resting:
            self.status_label.config(text="休息时间！", fg="#FF5722")
            self.time_label.config(fg="#FF5722")
        else:
            if self.is_running:
                self.status_label.config(text="工作中...", fg="#4A90E2")
                self.time_label.config(fg="#333")
            else:
                self.status_label.config(text="准备就绪", fg="#666")
                self.time_label.config(fg="#333")
                
    def toggle_timer(self):
        if self.is_running:
            self.pause_timer(manual=True)
        else:
            self.start_timer()
            
    def start_timer(self):
        if self.is_paused_by_idle:
            self.is_paused_by_idle = False
            self.idle_status_label.config(text="")
        
        self.is_running = True
        self.start_btn.config(text="暂停", bg="#FF9800")
        
        if self.timer_thread is None or not self.timer_thread.is_alive():
            self.timer_thread = threading.Thread(target=self.countdown, daemon=True)
            self.timer_thread.start()
            
    def pause_timer(self, manual=False):
        self.is_running = False
        self.start_btn.config(text="开始", bg="#4CAF50")
        
        if manual and not self.is_paused_by_idle:
            self.today_stats['manual_pauses'] += 1
            self.save_today_stats()
            
    def reset_timer(self):
        self.is_running = False
        self.is_resting = False
        self.is_paused_by_idle = False
        self.time_left = self.work_minutes.get() * 60
        self.start_btn.config(text="开始", bg="#4CAF50")
        self.idle_status_label.config(text="")
        self.update_display()
        
    def countdown(self):
        last_recorded_time = time.time()
        
        while self.is_running and self.time_left > 0:
            time.sleep(1)
            if self.is_running and not self.is_paused_by_idle:
                self.time_left -= 1
                self.root.after(0, self.update_display)
                
                current_time = time.time()
                if current_time - last_recorded_time >= 60:
                    last_recorded_time = current_time
                    if self.is_resting:
                        self.today_stats['total_rest_minutes'] += 1
                    else:
                        self.today_stats['total_work_minutes'] += 1
                    self.root.after(0, self.update_stats_display)
                    self.root.after(0, self.save_today_stats)
                
        if self.is_running and self.time_left <= 0:
            self.root.after(0, self.time_up)
            
    def time_up(self):
        self.is_running = False
        self.start_btn.config(text="开始", bg="#4CAF50")
        
        if not self.is_resting:
            # Work session completed - count it!
            self.today_stats['work_sessions'] += 1
            self.today_stats['total_work_minutes'] += self.work_minutes.get()
            self.save_today_stats()
            self.show_rest_reminder()
        else:
            # Rest session completed - count it and notify
            self.today_stats['rest_sessions'] += 1
            self.today_stats['total_rest_minutes'] += self.rest_minutes.get()
            self.save_today_stats()
            self.is_resting = False
            self.time_left = self.work_minutes.get() * 60
            self.update_display()
            self.play_alert_sound()
            self.unlock_screen_notification()
            
    def show_rest_reminder(self):
        self.is_resting = True
        self.time_left = self.rest_minutes.get() * 60
        
        reminder = tk.Toplevel(self.root)
        reminder.title("休息提醒")
        reminder.geometry("380x260")
        reminder.attributes('-topmost', True)
        
        reminder.update_idletasks()
        x = (reminder.winfo_screenwidth() - 380) // 2
        y = (reminder.winfo_screenheight() - 260) // 2
        reminder.geometry(f"+{x}+{y}")
        
        frame = tk.Frame(reminder, padx=20, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(frame, text="时间到啦！", font=("Microsoft YaHei", 16, "bold"), fg="#FF5722").pack(pady=5)
        tk.Label(frame, text="您已经工作了一段时间\n该休息一下啦！", font=("Microsoft YaHei", 11), justify=tk.CENTER).pack(pady=5)
        tk.Label(frame, text="站起来走动、喝水、看看远方、转转脖子", font=("Microsoft YaHei", 9), fg="#666", wraplength=300).pack(pady=5)
        
        # Lock screen option
        self.lock_screen_var = tk.BooleanVar(value=False)
        lock_check = tk.Checkbutton(frame, text="锁屏休息（倒计时结束自动解锁）", 
                                    variable=self.lock_screen_var, font=("Microsoft YaHei", 9))
        lock_check.pack(pady=5)
        
        btn_frame = tk.Frame(frame)
        btn_frame.pack(pady=10)
        
        # Start rest button - auto-start countdown
        tk.Button(btn_frame, text="开始休息", font=("Microsoft YaHei", 10), bg="#4CAF50", fg="white", 
                  command=lambda: [reminder.destroy(), self.start_rest_timer(), self.update_display()]).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="再等 5 分钟", font=("Microsoft YaHei", 10), command=lambda: [reminder.destroy(), self.snooze()]).pack(side=tk.LEFT, padx=5)
        
        self.play_alert_sound()
        
    def start_rest_timer(self):
        """Start rest countdown automatically"""
        self.is_running = True
        self.start_btn.config(text="暂停", bg="#FF9800")
        self.play_alert_sound()
        
        # Lock screen if requested
        if hasattr(self, 'lock_screen_var') and self.lock_screen_var.get():
            self.lock_screen()
        
        if self.timer_thread is None or not self.timer_thread.is_alive():
            self.timer_thread = threading.Thread(target=self.countdown, daemon=True)
            self.timer_thread.start()
    
    def lock_screen(self):
        """Lock the screen (Windows only)"""
        try:
            ctypes.windll.user32.LockWorkStation()
            print("[OK] Screen locked")
        except Exception as e:
            print(f"[WARN] Lock screen failed: {e}")
    
    def unlock_screen_notification(self):
        """Show notification that screen is unlocked (can't auto-unlock, but notify user)"""
        self.show_tray_notification("休息结束", "休息时间到了！按 Win+L 可以重新锁屏继续工作。")
        
    def snooze(self):
        self.time_left = 5 * 60
        self.is_resting = False
        self.is_running = True
        self.start_btn.config(text="暂停", bg="#FF9800")
        
        if self.timer_thread is None or not self.timer_thread.is_alive():
            self.timer_thread = threading.Thread(target=self.countdown, daemon=True)
            self.timer_thread.start()
            
    def play_alert_sound(self):
        try:
            self.root.bell()
        except:
            pass
            
    def start_idle_detection(self):
        self.idle_thread = threading.Thread(target=self.detect_idle, daemon=True)
        self.idle_thread.start()
        
    def detect_idle(self):
        last_input = self.get_last_input_time()
        was_locked = False
        
        while True:
            time.sleep(2)
            
            # Check if system is locked or in sleep
            is_locked = self.is_system_locked()
            
            # Handle lock/unlock
            if is_locked and not was_locked and self.is_running:
                # System just locked - pause timer
                self.was_running_before_lock = self.is_running
                self.is_running = False
                was_locked = True
                self.root.after(0, lambda: self.idle_status_label.config(text="系统已锁屏 - 已暂停"))
                self.root.after(0, self.update_display)
            elif not is_locked and was_locked:
                # System just unlocked - resume timer
                was_locked = False
                if hasattr(self, 'was_running_before_lock') and self.was_running_before_lock:
                    self.is_running = True
                    self.root.after(0, lambda: self.idle_status_label.config(text=""))
                    self.root.after(0, self.update_display)
            
            # Normal idle detection (only when not locked)
            if not is_locked:
                current_input = self.get_last_input_time()
                
                if current_input != last_input:
                    last_input = current_input
                    self.last_input_time = time.time()
                    
                    if self.is_paused_by_idle and self.is_running:
                        self.is_paused_by_idle = False
                        self.root.after(0, lambda: self.idle_status_label.config(text=""))
                        self.root.after(0, self.update_display)
                else:
                    idle_seconds = time.time() - self.last_input_time
                    idle_minutes = idle_seconds / 60
                    
                    if idle_minutes >= self.auto_pause_minutes.get() and self.is_running and not self.is_resting and not self.is_paused_by_idle:
                        self.is_paused_by_idle = True
                        self.today_stats['auto_pauses'] += 1
                        self.save_today_stats()
                        self.root.after(0, lambda: self.idle_status_label.config(text=f"无操作{int(idle_minutes)}分钟 - 已自动暂停"))
                        self.root.after(0, self.update_display)
                        self.root.after(0, self.show_tray_notification("自动暂停", f"已无操作 {int(idle_minutes)} 分钟，计时器已暂停"))
                        
    def is_system_locked(self):
        """Check if system is locked or in sleep mode"""
        try:
            # Check if session is locked
            SWRL_LOCK = 1
            result = ctypes.windll.user32.GetSystemMetrics(SWRL_LOCK)
            return result != 0
        except:
            return False
                    
    def get_last_input_time(self):
        try:
            class LASTINPUTINFO(ctypes.Structure):
                _fields_ = [('cbSize', ctypes.c_uint), ('dwTime', ctypes.c_ulong)]
            
            lii = LASTINPUTINFO()
            lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
            ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
            return lii.dwTime
        except:
            return time.time()
            
    def update_stats_display(self):
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        
        stats = self.today_stats
        total_time = stats['total_work_minutes'] + stats['total_rest_minutes']
        
        # Calculate average work session length
        avg_work = 0
        if stats['work_sessions'] > 0:
            avg_work = stats['total_work_minutes'] // stats['work_sessions']
        
        stats_content = f"""日期：{stats['date']}

【工作轮次】
  已完成：{stats['work_sessions']} 次
  总时长：{stats['total_work_minutes']} 分钟
  平均每轮：{avg_work} 分钟

【休息轮次】
  已完成：{stats['rest_sessions']} 次
  总时长：{stats['total_rest_minutes']} 分钟

【汇总】
  总计追踪：{total_time} 分钟
  
【暂停统计】
  自动暂停（无操作）：{stats['auto_pauses']} 次
  手动暂停：{stats['manual_pauses']} 次

说明：工作轮次 = 工作倒计时完成次数
      休息轮次 = 休息倒计时完成次数
"""
        self.stats_text.insert(tk.END, stats_content)
        self.stats_text.config(state=tk.DISABLED)
        
    # ========== Tray Icon ==========
    
    def setup_tray_icon(self):
        icon_image = self.create_tray_icon_image()
        
        menu = Menu(
            MenuItem("显示窗口", self.on_tray_show),
            MenuItem("开始/暂停", self.on_tray_toggle),
            MenuItem("重置", self.on_tray_reset),
            Menu.SEPARATOR,
            MenuItem("查看统计", self.on_tray_stats),
            Menu.SEPARATOR,
            MenuItem("退出", self.on_tray_exit)
        )
        
        self.tray_icon = Icon("rest_reminder", icon_image, "休息提醒小助手", menu)
        
        tray_thread = threading.Thread(target=self.tray_icon.run, daemon=True)
        tray_thread.start()
        time.sleep(0.5)
        
    def create_tray_icon_image(self):
        size = (64, 64)
        image = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.ellipse([4, 4, 60, 60], fill=(74, 144, 226, 255))
        draw.ellipse([16, 16, 48, 48], fill=(255, 255, 255, 255))
        draw.line([32, 32, 32, 20], fill=(0, 0, 0, 255), width=2)
        draw.line([32, 32, 42, 32], fill=(0, 0, 0, 255), width=2)
        return image
        
    def on_tray_show(self, icon, item):
        self.root.after(0, lambda: [self.root.deiconify(), self.root.lift(), self.root.focus_force()])
        
    def on_tray_toggle(self, icon, item):
        self.root.after(0, self.toggle_timer)
        
    def on_tray_reset(self, icon, item):
        self.root.after(0, self.reset_timer)
        
    def on_tray_stats(self, icon, item):
        self.root.after(0, lambda: [self.root.deiconify(), self.root.lift(), self.root.focus_force()])
        self.root.after(100, self.update_stats_display)
        
    def on_tray_exit(self, icon, item):
        self.save_today_stats()
        self.save_config()
        if self.tray_icon:
            self.tray_icon.stop()
        self.root.quit()
        self.root.destroy()
        
    def show_tray_notification(self, title, message):
        try:
            self.tray_icon.notify(title, message)
        except:
            pass
            
    def on_close(self):
        """Close window - minimize to tray instead of exit"""
        self.root.withdraw()
        self.save_today_stats()
        self.save_config()


def main():
    root = tk.Tk()
    app = RestReminder(root)
    root.mainloop()


if __name__ == "__main__":
    main()
