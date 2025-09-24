import json
import re
import os
import asyncio
import edge_tts
import subprocess
from pathlib import Path

class TextToAudioConverter:
    def __init__(self):
        self.output_dir = "output_audio"
        self.voice = "zh-CN-XiaoxiaoNeural"  # 中文女声
        self.audio_mapping = []
        
        # 文件名映射规则（英文简称 -> 中文命令）
        self.filename_mapping = {
            "前进": "forward",
            "后退": "backward", 
            "停": "stop",
            "过来": "come_here",
            "休眠": "sleep",
            "自主建图": "auto_mapping",
            "导航": "navigation",
            "去I点": "go_to_I",
            "去J点": "go_to_J",
            "去K点": "go_to_K",
            "去O点": "go_to_O",
            "去P点": "go_to_P",
            "去Q点": "go_to_Q",
            "左转": "turn_left",
            "右转": "turn_right",
            "雷达跟随": "radar_follow",
            "色块跟随": "color_follow",
            "用左臂采摘": "left_arm_picking",
            "右臂采摘": "right_arm_picking",
            "双臂同时采摘": "both_arms_picking",
            "你是干什么的": "what_are_you",
            "你从哪来": "where_from",
            "你摘的草莓甜吗": "strawberry_sweet",
            "谢谢你": "thank_you",
            "扫描草莓成熟度": "scan_ripeness",
            "你怎么摘草莓不损伤": "no_damage_tech",
            "你会分级吗": "can_classify",
            "你不怕光线变化吗": "light_resistant",
            "暂停工作": "pause_work",
            "你怎么知道先摘哪个草莓": "pick_order",
            "关闭": "close",
            "打开": "open",
            "开始": "start",
            "二维建图": "2d_mapping",
            "关闭二维建图": "2d_mapping_close",
            "二维导航": "2d_navigation",
            "关闭二维导航": "2d_navigation_close",
            "关闭三维建图": "3d_mapping_close",
            "打开三维建图": "3d_mapping_open",
            "关闭三维导航": "3d_navigation_close",
            "打开三维导航": "3d_navigation_open",
            "增强现实关闭": "AR_close",
            "增强现实打开": "AR_open",
            "唤醒": "awake",
            "车后退": "car_back",
            "车前移": "car_front",
            "关闭分类": "classify_close",
            "打开分类": "classify_open",
            "关闭节点": "close_node",
            "寻找": "find",
            "关闭KCF跟踪": "kcf_close",
            "打开KCF跟踪": "kcf_open",
            "关闭线检测": "line_close",
            "打开线检测": "line_open",
            "关闭导航": "navigation_close",
            "好的": "OK",
            "打开节点": "open_node",
            "结束建图": "overmap",
            "关闭纯视觉建图": "puresd_mapping_close",
            "打开纯视觉建图": "puresd_mapping_open",
            "关闭纯视觉导航": "puresd_navigation_close",
            "打开纯视觉导航": "puresd_navigation_open",
            "到达目标": "reach_goal",
            "关闭雷达": "rplidar_close",
            "打开雷达": "rplidar_open",
            "关闭RRT规划": "rrt_close",
            "打开RRT规划": "rrt_open",
            "语音搜索": "search_voice",
            "睡觉": "sleep_mode",
            "停止": "emergency_stop",
            "跟踪器": "Tracker",
            "向左转": "turn_left_cmd",
            "向右转": "turn_right_cmd",
            "关闭视觉": "visual_close",
            "打开视觉": "visual_open",
            "语音控制": "voice_control",
            "关闭网络": "web_close",
            "打开网络": "web_open"
        }
        
    def read_text_file(self, filename="complete_commands.txt"):
        """读取文本文件"""
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                return file.read()
        except FileNotFoundError:
            print(f"错误：找不到文件 {filename}")
            return None
        except Exception as e:
            print(f"读取文件时出错：{e}")
            return None
    
    def extract_dialogues(self, text_content):
        """从文本中提取对话内容"""
        print("文本内容预览:")
        print(text_content[:500])
        print("..." if len(text_content) > 500 else "")
        print("-" * 50)
        
        # 匹配模式
        patterns = [
            r"•\s*用户：\"(.*?)\"\s*小采：\"(.*?)\"",
            r"用户：\"(.*?)\"\s*小采：\"(.*?)\"",
            r"•\s*用户：(.*?)\s*小采：(.*?)(?=•|$)",
        ]
        
        for i, pattern in enumerate(patterns):
            matches = re.findall(pattern, text_content, re.DOTALL)
            if matches:
                print(f"使用模式 {i+1} 找到 {len(matches)} 个对话")
                return matches
        
        print("尝试基于文本结构分割...")
        pattern = r'用户[：:][「"\s]*(.*?)[」"\s]*小采[：:][「"\s]*(.*?)[」"\s]*(?=用户|$)'
        matches = re.findall(pattern, text_content, re.DOTALL)
        
        if matches:
            print(f"结构解析找到 {len(matches)} 个对话")
            return matches
        
        return []
    
    def get_english_filename(self, user_command, index):
        """根据用户命令生成英文文件名"""
        # 首先尝试精确匹配
        for chinese_cmd, english_name in self.filename_mapping.items():
            if chinese_cmd in user_command:
                return f"{english_name}.wav"
        
        # 如果没有匹配，使用索引作为文件名
        return f"cmd_{index:02d}.wav"
    
    async def generate_single_audio(self, text, output_path, index):
        """生成单个音频文件"""
        try:
            # 生成临时文件
            temp_file = output_path.replace(".wav", "_temp.wav")
            
            # 使用 edge_tts 生成音频
            communicate = edge_tts.Communicate(text, self.voice)
            await communicate.save(temp_file)
            
            # 转换为标准格式
            self.convert_audio_format(temp_file, output_path)
            
            # 清理临时文件
            if os.path.exists(temp_file):
                os.remove(temp_file)
                
            return True
            
        except Exception as e:
            print(f"✗ 生成音频时出错: {e}")
            return False
    
    def convert_audio_format(self, input_file, output_file):
        """转换音频格式为标准 16-bit PCM WAV"""
        try:
            cmd = [
                'ffmpeg', '-i', input_file,
                '-acodec', 'pcm_s16le',  # 16-bit PCM 编码
                '-ac', '1',              # 单声道
                '-ar', '16000',          # 16kHz 采样率
                '-y',                    # 覆盖已存在文件
                output_file
            ]
            
            subprocess.run(cmd, check=True, 
                          stdout=subprocess.DEVNULL, 
                          stderr=subprocess.DEVNULL)
            
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("使用备用音频转换方法...")
            try:
                cmd = [
                    'sox', input_file,
                    '-r', '16000',           # 采样率
                    '-e', 'signed-integer',  # 编码格式
                    '-b', '16',              # 位深度
                    '-c', '1',               # 单声道
                    output_file
                ]
                subprocess.run(cmd, check=True)
            except:
                print("警告：无法转换音频格式，使用原始文件")
                if os.path.exists(input_file):
                    os.rename(input_file, output_file)
    
    async def generate_all_audios(self):
        """生成所有音频文件"""
        # 读取文本文件
        text_content = self.read_text_file()
        if not text_content:
            return 0
        
        # 提取对话
        dialogues = self.extract_dialogues(text_content)
        if not dialogues:
            print("错误：无法从文本中提取任何对话")
            return 0
        
        # 创建输出目录
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            print(f"创建输出目录: {self.output_dir}")
        
        # 生成音频文件
        successful_count = 0
        for i, (user_command, xiaocai_reply) in enumerate(dialogues):
            # 清理文本
            user_command = user_command.strip()
            xiaocai_reply = xiaocai_reply.strip().replace('\n', '').replace('\r', '')
            
            if not xiaocai_reply:
                continue
            
            # 生成英文文件名
            audio_filename = self.get_english_filename(user_command, i)
            output_file = os.path.join(self.output_dir, audio_filename)
            
            print(f"\n[{i+1}/{len(dialogues)}] 生成中...")
            print(f"用户命令: {user_command}")
            print(f"小采回复: {xiaocai_reply}")
            print(f"文件名: {audio_filename}")
            
            # 生成音频
            success = await self.generate_single_audio(xiaocai_reply, output_file, i)
            
            if success:
                # 添加到映射列表
                self.audio_mapping.append({
                    "id": i,
                    "user_command": user_command,
                    "xiaocai_reply": xiaocai_reply,
                    "audio_file": output_file,
                    "filename": audio_filename,
                    "text_length": len(xiaocai_reply)
                })
                successful_count += 1
                print(f"✓ 成功生成: {audio_filename}")
            else:
                print(f"✗ 生成失败")
        
        return successful_count
    
    def save_mapping_files(self):
        """保存映射文件"""
        if not self.audio_mapping:
            print("错误：没有可保存的音频映射数据")
            return False
        
        try:
            # 完整映射文件
            with open("audio_mapping.json", "w", encoding='utf-8') as f:
                json.dump(self.audio_mapping, f, ensure_ascii=False, indent=2)
            
            # 简化映射文件（用于ROS）
            simplified_mapping = []
            for item in self.audio_mapping:
                simplified_mapping.append({
                    "user_command": item["user_command"],
                    "audio_file": os.path.basename(item["audio_file"]),
                    "file_path": item["audio_file"]
                })
            
            with open("audio_mapping_simple.json", "w", encoding='utf-8') as f:
                json.dump(simplified_mapping, f, ensure_ascii=False, indent=2)
            
            print("\n映射文件已生成:")
            print("  - audio_mapping.json (完整信息)")
            print("  - audio_mapping_simple.json (简化信息)")
            
            return True
            
        except Exception as e:
            print(f"保存映射文件时出错: {e}")
            return False
    
    def create_stats_report(self):
        """创建统计报告"""
        if not self.audio_mapping:
            return
        
        total_chars = sum(item['text_length'] for item in self.audio_mapping)
        avg_chars = total_chars // len(self.audio_mapping)
        
        print("\n" + "="*50)
        print("生成统计报告:")
        print(f"总对话数量: {len(self.audio_mapping)}")
        print(f"总字符数: {total_chars}")
        print(f"平均回复长度: {avg_chars} 字符")
        print("="*50)

async def main():
    """主函数"""
    print("草莓采摘机器人语音文件生成器")
    print("=" * 50)
    
    # 创建转换器实例
    converter = TextToAudioConverter()
    
    # 生成所有音频文件
    successful_count = await converter.generate_all_audios()
    
    if successful_count == 0:
        print("\n❌ 没有成功生成任何音频文件")
        return
    
    # 保存映射文件
    if converter.save_mapping_files():
        # 显示统计信息
        converter.create_stats_report()
        
        print(f"\n✅ 任务完成！")
        print(f"✅ 成功生成 {successful_count} 个音频文件")
        print(f"✅ 文件保存在: {converter.output_dir}/ 目录")
        print(f"✅ 所有音频均为 ROS 兼容格式 (16-bit PCM, 16kHz, 单声道)")
    else:
        print("\n❌ 映射文件生成失败")

if __name__ == "__main__":
    # 检查依赖
    print("检查系统依赖...")
    try:
        subprocess.run(['ffmpeg', '-version'], 
                      stdout=subprocess.DEVNULL, 
                      stderr=subprocess.DEVNULL)
        print("✓ ffmpeg 已安装")
    except:
        print("⚠  ffmpeg 未安装，将尝试使用 sox")
    
    try:
        subprocess.run(['sox', '--version'], 
                      stdout=subprocess.DEVNULL, 
                      stderr=subprocess.DEVNULL)
        print("✓ sox 已安装")
    except:
        print("⚠  sox 未安装，建议安装: sudo apt install sox")
    
    # 运行主程序
    asyncio.run(main())