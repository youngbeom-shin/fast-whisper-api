#!/bin/bash
# 视频转写测试脚本

# 使用方法: ./test_transcribe.sh /path/to/your/video.mp4

if [ -z "$1" ]; then
    echo "❌ 请提供视频文件路径"
    echo "使用方法: $0 <视频文件路径>"
    echo "示例: $0 ~/Downloads/test.mp4"
    exit 1
fi

VIDEO_FILE="$1"

if [ ! -f "$VIDEO_FILE" ]; then
    echo "❌ 文件不存在: $VIDEO_FILE"
    exit 1
fi

echo "📹 开始转写视频: $VIDEO_FILE"
echo "⏳ 请稍候，这可能需要一些时间..."
echo ""

# 发送请求并保存结果
RESPONSE=$(curl -s -X POST "http://localhost:8000/transcribe" \
  -H "accept: application/json" \
  -F "file=@$VIDEO_FILE")

# 检查是否有错误
if echo "$RESPONSE" | grep -q "detail"; then
    echo "❌ 转写失败:"
    echo "$RESPONSE" | python3 -m json.tool
    exit 1
fi

# 保存结果到文件
OUTPUT_FILE="${VIDEO_FILE%.*}_transcription.json"
echo "$RESPONSE" | python3 -m json.tool > "$OUTPUT_FILE"

echo "✅ 转写完成！"
echo ""
echo "📊 转写结果摘要:"
echo "$RESPONSE" | python3 -c "
import sys, json
data = json.load(sys.stdin)
print(f\"  视频名称: {data.get('video_name', 'N/A')}\")
print(f\"  视频时长: {data.get('duration', 0):.2f} 秒\")
print(f\"  检测语言: {data.get('language', 'N/A')} (置信度: {data.get('language_probability', 0):.3f})\")
print(f\"  转写片段数: {len(data.get('segments', []))}\")
print(f\"  完整结果已保存到: {sys.argv[1]}\")
" "$OUTPUT_FILE"

echo ""
echo "📝 前3个片段预览:"
echo "$RESPONSE" | python3 -c "
import sys, json
data = json.load(sys.stdin)
segments = data.get('segments', [])[:3]
for seg in segments:
    print(f\"  [{seg['start']:.2f}s - {seg['end']:.2f}s] {seg['text']}\")
"

