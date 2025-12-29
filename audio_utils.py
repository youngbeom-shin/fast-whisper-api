"""
音频工具模块：使用 ffmpeg 从视频中提取音频
"""
import subprocess
import os
from pathlib import Path
from typing import Optional


def extract_audio_from_video(
    video_path: str,
    output_dir: str = "tmp",
    sample_rate: int = 16000,
    channels: int = 1
) -> Optional[str]:
    """
    使用 ffmpeg 从视频文件中提取音频，转换为 WAV 格式
    
    Args:
        video_path: 视频文件路径
        output_dir: 输出目录
        sample_rate: 采样率（默认 16kHz，适合 whisper）
        channels: 声道数（1=单声道，2=立体声）
    
    Returns:
        提取的音频文件路径，失败返回 None
    """
    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)
    
    # 生成输出音频文件路径
    video_name = Path(video_path).stem
    audio_path = os.path.join(output_dir, f"{video_name}_audio.wav")
    
    try:
        # 构建 ffmpeg 命令
        # -i: 输入文件
        # -vn: 禁用视频流
        # -ar: 设置采样率
        # -ac: 设置声道数
        # -f: 输出格式
        # -y: 自动覆盖已存在的文件
        cmd = [
            "ffmpeg",
            "-i", video_path,
            "-vn",  # 不包含视频
            "-ar", str(sample_rate),  # 采样率
            "-ac", str(channels),  # 声道数
            "-f", "wav",  # 输出格式
            "-y",  # 覆盖已存在文件
            audio_path
        ]
        
        # 执行 ffmpeg 命令
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )
        
        # 检查输出文件是否存在
        if os.path.exists(audio_path):
            return audio_path
        else:
            return None
            
    except subprocess.CalledProcessError as e:
        # ffmpeg 执行失败
        error_msg = e.stderr if e.stderr else str(e)
        raise RuntimeError(f"ffmpeg 提取音频失败: {error_msg}")
    except FileNotFoundError:
        raise RuntimeError("未找到 ffmpeg，请确保已安装 ffmpeg")
    except Exception as e:
        raise RuntimeError(f"提取音频时发生错误: {str(e)}")


def get_video_duration(video_path: str) -> float:
    """
    获取视频时长（秒）
    
    Args:
        video_path: 视频文件路径
    
    Returns:
        视频时长（秒）
    """
    try:
        # 使用 ffprobe 获取视频时长
        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            video_path
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )
        
        duration = float(result.stdout.strip())
        return duration
        
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"获取视频时长失败: {e.stderr}")
    except FileNotFoundError:
        raise RuntimeError("未找到 ffprobe，请确保已安装 ffmpeg")
    except ValueError:
        raise RuntimeError("无法解析视频时长")
    except Exception as e:
        raise RuntimeError(f"获取视频时长时发生错误: {str(e)}")

