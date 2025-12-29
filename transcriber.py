"""
转写模块：使用 faster-whisper 进行语音转文字
"""
from faster_whisper import WhisperModel
from typing import List, Dict, Any
import os


class VideoTranscriber:
    """视频转写器类"""
    
    def __init__(self, model_size: str = "small", device: str = "cpu", compute_type: str = "int8"):
        """
        初始化转写器
        
        Args:
            model_size: whisper 模型大小（tiny, base, small, medium, large）
            device: 设备类型（cpu 或 cuda）
            compute_type: 计算类型（int8, int8_float16, float16, float32）
        """
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.model = None
    
    def _load_model(self):
        """懒加载模型（首次使用时加载）"""
        if self.model is None:
            self.model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type
            )
    
    def transcribe(
        self,
        audio_path: str,
        language: str = None,
        task: str = "transcribe"
    ) -> Dict[str, Any]:
        """
        转写音频文件
        
        Args:
            audio_path: 音频文件路径
            language: 语言代码（如 "zh", "en"），None 表示自动检测
            task: 任务类型（"transcribe" 或 "translate"）
        
        Returns:
            包含 segments 的字典
        """
        # 确保模型已加载
        self._load_model()
        
        # 检查音频文件是否存在
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"音频文件不存在: {audio_path}")
        
        try:
            # 执行转写
            # faster-whisper 返回的是生成器，需要转换为列表
            segments_generator, info = self.model.transcribe(
                audio_path,
                language=language,
                task=task
            )
            
            # 提取检测到的语言信息
            detected_language = info.language
            language_probability = info.language_probability
            
            # 将生成器转换为列表
            segments = []
            for segment in segments_generator:
                segments.append({
                    "start": round(segment.start, 2),  # 开始时间（秒）
                    "end": round(segment.end, 2),  # 结束时间（秒）
                    "text": segment.text.strip()  # 转写文本
                })
            
            return {
                "segments": segments,
                "language": detected_language,
                "language_probability": round(language_probability, 3)
            }
            
        except Exception as e:
            raise RuntimeError(f"转写失败: {str(e)}")

