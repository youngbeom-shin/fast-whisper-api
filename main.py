"""
FastAPI 视频转写服务主入口
"""
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import os
import tempfile
from pathlib import Path
from typing import Optional

from audio_utils import extract_audio_from_video, get_video_duration
from transcriber import VideoTranscriber

# 创建 FastAPI 应用
app = FastAPI(
    title="视频转写服务",
    description="使用 faster-whisper 进行视频语音转文字",
    version="1.0.0"
)

# 初始化转写器（使用 small 模型，CPU 模式）
transcriber = VideoTranscriber(
    model_size="small",
    device="cpu",
    compute_type="int8"
)

# 临时文件目录
TMP_DIR = "tmp"
os.makedirs(TMP_DIR, exist_ok=True)


@app.get("/")
async def root():
    """健康检查端点"""
    return {
        "service": "视频转写服务",
        "status": "运行中",
        "version": "1.0.0"
    }


@app.post("/transcribe")
async def transcribe_video(file: UploadFile = File(...)):
    """
    转写视频文件
    
    Args:
        file: 上传的视频文件（支持 mp4, mov, mkv 等格式）
    
    Returns:
        JSON 格式的转写结果，包含：
        - video_name: 视频文件名
        - duration: 视频时长（秒）
        - segments: 转写片段列表，每个片段包含 start, end, text
    """
    # 验证文件类型
    allowed_extensions = {".mp4", ".mov", ".mkv", ".avi", ".flv", ".wmv"}
    file_ext = Path(file.filename).suffix.lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件格式: {file_ext}。支持的格式: {', '.join(allowed_extensions)}"
        )
    
    # 保存上传的视频文件到临时目录
    video_path = None
    audio_path = None
    
    try:
        # 保存视频文件
        video_path = os.path.join(TMP_DIR, file.filename)
        with open(video_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # 获取视频时长
        try:
            duration = get_video_duration(video_path)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"获取视频时长失败: {str(e)}")
        
        # 提取音频
        try:
            audio_path = extract_audio_from_video(
                video_path,
                output_dir=TMP_DIR,
                sample_rate=16000,
                channels=1
            )
            if not audio_path:
                raise HTTPException(status_code=500, detail="音频提取失败")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"音频提取失败: {str(e)}")
        
        # 执行转写
        try:
            transcribe_result = transcriber.transcribe(
                audio_path,
                language=None,  # 自动检测语言
                task="transcribe"
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"转写失败: {str(e)}")
        
        # 构建返回结果
        result = {
            "video_name": file.filename,
            "duration": round(duration, 2),
            "segments": transcribe_result["segments"],
            "language": transcribe_result.get("language"),
            "language_probability": transcribe_result.get("language_probability")
        }
        
        return JSONResponse(content=result)
        
    except HTTPException:
        # 重新抛出 HTTP 异常
        raise
    except Exception as e:
        # 其他未预期的错误
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")
    
    finally:
        # 清理临时文件
        if video_path and os.path.exists(video_path):
            try:
                os.remove(video_path)
            except:
                pass
        
        if audio_path and os.path.exists(audio_path):
            try:
                os.remove(audio_path)
            except:
                pass


@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

