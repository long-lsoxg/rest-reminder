#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成程序图标
"""

from PIL import Image, ImageDraw

def create_icon():
    # 创建 256x256 的图标
    size = (256, 256)
    image = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    
    # 渐变蓝色背景
    for y in range(size[1]):
        r = int(74 + (200 - 74) * y / size[1])
        g = int(144 + (220 - 144) * y / size[1])
        b = int(226 + (255 - 226) * y / size[1])
        draw.line([(0, y), (size[0], y)], fill=(r, g, b, 255))
    
    # 画一个白色圆形
    margin = 40
    draw.ellipse([margin, margin, size[0]-margin, size[1]-margin], fill=(255, 255, 255, 255))
    
    # 画时钟表盘
    center = size[0] // 2
    radius = 70
    
    # 表盘刻度
    for i in range(12):
        angle = i * 30 - 90  # 从 12 点开始
        import math
        x1 = center + int((radius - 10) * math.cos(math.radians(angle)))
        y1 = size[1] // 2 + int((radius - 10) * math.sin(math.radians(angle)))
        x2 = center + int(radius * math.cos(math.radians(angle)))
        y2 = size[1] // 2 + int(radius * math.sin(math.radians(angle)))
        draw.line([(x1, y1), (x2, y2)], fill=(100, 100, 100, 255), width=3)
    
    # 时针（指向 10 点）
    hour_angle = 300 - 90
    x1 = center + int(20 * math.cos(math.radians(hour_angle)))
    y1 = size[1] // 2 + int(20 * math.sin(math.radians(hour_angle)))
    x2 = center + int(45 * math.cos(math.radians(hour_angle)))
    y2 = size[1] // 2 + int(45 * math.sin(math.radians(hour_angle)))
    draw.line([(x1, y1), (x2, y2)], fill=(50, 50, 50, 255), width=5, cap='round')
    
    # 分针（指向 2 点）
    minute_angle = 60 - 90
    x1 = center + int(15 * math.cos(math.radians(minute_angle)))
    y1 = size[1] // 2 + int(15 * math.sin(math.radians(minute_angle)))
    x2 = center + int(60 * math.cos(math.radians(minute_angle)))
    y2 = size[1] // 2 + int(60 * math.sin(math.radians(minute_angle)))
    draw.line([(x1, y1), (x2, y2)], fill=(50, 50, 50, 255), width=4, cap='round')
    
    # 中心点
    draw.ellipse([center-5, size[1]//2-5, center+5, size[1]//2+5], fill=(74, 144, 226, 255))
    
    # 保存为 ico 格式（多尺寸）
    sizes = [256, 128, 64, 48, 32, 16]
    icon_images = []
    
    for s in sizes:
        img = image.resize((s, s), Image.Resampling.LANCZOS)
        icon_images.append(img)
    
    # 保存 ico
    icon_images[0].save(
        'icon.ico',
        format='ICO',
        sizes=[(s, s) for s in sizes],
        append_images=icon_images[1:]
    )
    
    print("✅ 图标已生成：icon.ico")

if __name__ == "__main__":
    create_icon()
