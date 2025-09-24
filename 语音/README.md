文本转音频映射工具
本项目用于将文本命令批量转换为音频文件，并生成对应的映射关系文件（JSON 格式），适用于语音助手、交互式音频提示等场景。

文件说明
text
.
├── output_audio/                 # 生成的音频文件存放目录
├── audio_mapping_simple.json     # 简化的音频映射关系
├── complete_commands.txt         # 待转换的文本命令列表
└── text_to_audio_mapping2.py     # 备用转换脚本（版本2）

环境准备
确保你已安装 Python 3.10+ 及以下依赖：

bash
pip install gtts pygame  
（如果使用其他 TTS 引擎，请根据代码中的导入模块安装相应库）

使用方法
1. 准备文本命令
编辑 complete_commands.txt，每行一个待转换的文本命令，例如：

text
• 用户：“小采小采，前进”
小采：“正在前进，小心避让哦～”

• 用户：“小采小采，后退”
小采：“慢慢后退中，注意后方安全！”

• 用户：“小采小采，停”
小采：“已停止移动，随时待命～”

2. 运行转换脚本
选择其中一个转换脚本运行：

bash
python text_to_audio_mapping.py
或

bash
python text_to_audio_mapping2.py
3. 获取输出
音频文件将保存在 output_audio/ 目录下，以数字或文本命名

映射文件将生成：

audio_mapping.json：包含文本、文件名、路径等详细信息

audio_mapping_simple.json：仅包含文本与音频文件的对应关系

自定义配置
你可以在 Python 脚本中修改以下参数：

音频输出格式（MP3/WAV）

TTS 引擎（如 gTTS、pyttsx3、Azure Speech 等）

音频采样率、语速、音量等

文件命名规则

示例输出
audio_mapping_simple.json
json
{
  "打开灯光": "output_audio/1.mp3",
  "关闭空调": "output_audio/2.mp3"
}
audio_mapping.json
json
[
  {
    "text": "打开灯光",
    "filename": "1.mp3",
    "filepath": "output_audio/1.mp3",
    "duration": 2.34
  }
]
注意事项
请确保网络畅通（如果使用在线 TTS 服务）
可自行扩展脚本支持更多 TTS 引擎或音频后处理




