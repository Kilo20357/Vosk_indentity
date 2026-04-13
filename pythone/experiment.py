import vosk
import pyaudio
import json
import os
import sys

# 1. 变量初始化：设置模型文件夹路径
CH_MODEL = "vosk-model-cn-0.22"
EN_MODEL = "vosk-model-en-us-0.22"

# 检查模型是否存在
for path in [CH_MODEL, EN_MODEL]:
    if not os.path.exists(path):
        print(f"错误：没找到文件夹 {path}，请确认已解压并放在 main.py 旁边")
        sys.exit(1)

# 2. 加载模型与识别器
print("正在加载中英文双引擎...")
model_ch = vosk.Model(CH_MODEL)
model_en = vosk.Model(EN_MODEL)

# 创建识别器，采样率 16000
rec_ch = vosk.KaldiRecognizer(model_ch, 16000)
rec_en = vosk.KaldiRecognizer(model_en, 16000)

# 3. 初始化麦克风
p = pyaudio.PyAudio()
stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, 
                input=True, frames_per_buffer=8000)
stream.start_stream()

print("\n" + "="*40)
print(">>> 双语系统已就绪！请说话...")
print(">>> (按 Ctrl+C 正常退出程序)")
print("="*40 + "\n")

try:
    while True:
        # 读取 4000 字节音频数据
        data = stream.read(4000, exception_on_overflow=False)
        
        # 中文引擎处理
        if rec_ch.AcceptWaveform(data):
            res = json.loads(rec_ch.Result())
            if res.get("text"): # 使用 .get() 防止 KeyError
                print(f"【中文】: {res['text']}")
        
        # 英文引擎处理
        if rec_en.AcceptWaveform(data):
            res = json.loads(rec_en.Result())
            if res.get("text"):
                print(f"【English】: {res['text']}")
        
        # 实时显示中间结果（处理截图报错的关键点）
        partial_data = json.loads(rec_ch.PartialResult())
        # 安全检查：只有当 'partial' 键存在且不为空时才打印
        content = partial_data.get("partial", "")
        if content:
            print(f"正在听: {content}", end="\r")

except KeyboardInterrupt:
    print("\n程序手动停止")
finally:
    # 释放资源
    stream.stop_stream()
    stream.close()
    p.terminate()