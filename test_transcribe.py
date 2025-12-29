#!/usr/bin/env python3
"""
视频转写测试脚本（Python 版本）
使用方法: python test_transcribe.py <视频文件路径>
"""
import sys
import requests
import json
from pathlib import Path


def transcribe_video(video_path: str):
    """转写视频文件"""
    video_file = Path(video_path)
    
    if not video_file.exists():
        print(f"❌ 文件不存在: {video_path}")
        return
    
    print(f"📹 开始转写视频: {video_file.name}")
    print("⏳ 请稍候，这可能需要一些时间...")
    print()
    
    # 发送请求
    url = "http://localhost:8000/transcribe"
    
    try:
        with open(video_file, 'rb') as f:
            files = {'file': (video_file.name, f, 'video/mp4')}
            response = requests.post(url, files=files, timeout=600)  # 10分钟超时
        
        # 检查响应
        if response.status_code != 200:
            print(f"❌ 转写失败 (状态码: {response.status_code}):")
            print(response.text)
            return
        
        # 解析结果
        result = response.json()
        
        # 保存结果
        output_file = video_file.parent / f"{video_file.stem}_transcription.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        # 显示摘要
        print("✅ 转写完成！")
        print()
        print("📊 转写结果摘要:")
        print(f"  视频名称: {result.get('video_name', 'N/A')}")
        print(f"  视频时长: {result.get('duration', 0):.2f} 秒")
        print(f"  检测语言: {result.get('language', 'N/A')} (置信度: {result.get('language_probability', 0):.3f})")
        print(f"  转写片段数: {len(result.get('segments', []))}")
        print(f"  完整结果已保存到: {output_file}")
        print()
        
        # 显示前几个片段
        segments = result.get('segments', [])[:5]
        if segments:
            print("📝 前5个片段预览:")
            for seg in segments:
                print(f"  [{seg['start']:.2f}s - {seg['end']:.2f}s] {seg['text']}")
        
        # 显示完整文本（可选）
        print()
        print("📄 完整转写文本:")
        full_text = " ".join([seg['text'] for seg in result.get('segments', [])])
        print(full_text)
        
    except requests.exceptions.Timeout:
        print("❌ 请求超时，视频可能太大或处理时间过长")
    except Exception as e:
        print(f"❌ 发生错误: {str(e)}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("❌ 请提供视频文件路径")
        print(f"使用方法: {sys.argv[0]} <视频文件路径>")
        print(f"示例: {sys.argv[0]} ~/Downloads/test.mp4")
        sys.exit(1)
    
    transcribe_video(sys.argv[1])

