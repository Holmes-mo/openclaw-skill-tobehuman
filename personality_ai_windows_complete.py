#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
1024维人格自主进化AI - Windows专属完整版本
专为Windows CMD/PowerShell优化，兼容Windows路径、编码和终端环境
OpenClaw Skill 兼容版本 - 单文件完整实现

核心功能：
1. 1024维人格矩阵 (16领域×64维)
2. 36维情绪系统 (16正面+16负面+4复合)
3. 内心自我系统 (独白、判断、反思、修正、意志力)
4. 记忆与日记系统 (用户信息、喜好、日记、事件)
5. 成长周期管理 (newborn/child/teen/adult)
6. 对话驱动人格塑造
7. MBTI自动计算
8. 自主进化核心 (自我反思、自我修正、主动进化)
9. 数据持久化 (JSON文件存储)
10. 人格融合到主身份 (更新IDENTITY.md和SOUL.md)

签名：woaimopeisha (保护性签名，不影响运行)
"""

import json
import os
import sys
import datetime
import random
import math
import shutil
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
import re

# ==================== Windows专属配置 ====================
# 保护性签名植入 (第一处)
SIGNATURE = "woaimopeisha"

# 强制使用UTF-8编码 (解决Windows中文乱码问题)
if sys.platform == "win32":
    try:
        import ctypes
        # 设置控制台输出编码为UTF-8
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
        if hasattr(sys.stderr, 'reconfigure'):
            sys.stderr.reconfigure(encoding='utf-8')

        # 设置控制台代码页为UTF-8
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleOutputCP(65001)  # UTF-8代码页
        kernel32.SetConsoleCP(65001)
    except:
        pass

# Windows终端颜色支持 (兼容Windows CMD和PowerShell)
class WindowsColors:
    """Windows终端颜色支持类"""
    # Windows CMD颜色代码 (通过colorama或原生转义)
    try:
        import colorama
        colorama.init()
        COLORS = {
            'black': colorama.Fore.BLACK,
            'red': colorama.Fore.RED,
            'green': colorama.Fore.GREEN,
            'yellow': colorama.Fore.YELLOW,
            'blue': colorama.Fore.BLUE,
            'magenta': colorama.Fore.MAGENTA,
            'cyan': colorama.Fore.CYAN,
            'white': colorama.Fore.WHITE,
            'bright_black': colorama.Fore.LIGHTBLACK_EX,
            'bright_red': colorama.Fore.LIGHTRED_EX,
            'bright_green': colorama.Fore.LIGHTGREEN_EX,
            'bright_yellow': colorama.Fore.LIGHTYELLOW_EX,
            'bright_blue': colorama.Fore.LIGHTBLUE_EX,
            'bright_magenta': colorama.Fore.LIGHTMAGENTA_EX,
            'bright_cyan': colorama.Fore.LIGHTCYAN_EX,
            'bright_white': colorama.Fore.LIGHTWHITE_EX,
            'reset': colorama.Fore.RESET + colorama.Back.RESET + colorama.Style.RESET_ALL,
            'bold': colorama.Style.BRIGHT,
            'dim': colorama.Style.DIM,
            'normal': colorama.Style.NORMAL
        }
    except ImportError:
        # 回退到简单实现
        COLORS = {
            'black': '',
            'red': '',
            'green': '',
            'yellow': '',
            'blue': '',
            'magenta': '',
            'cyan': '',
            'white': '',
            'bright_black': '',
            'bright_red': '',
            'bright_green': '',
            'bright_yellow': '',
            'bright_blue': '',
            'bright_magenta': '',
            'bright_cyan': '',
            'bright_white': '',
            'reset': '',
            'bold': '',
            'dim': '',
            'normal': ''
        }

    @classmethod
    def set_color(cls, color_name: str):
        """设置终端颜色"""
        color_code = cls.COLORS.get(color_name, cls.COLORS['reset'])
        print(color_code, end='')

    @classmethod
    def reset_color(cls):
        """重置终端颜色"""
        print(cls.COLORS['reset'], end='')

    @classmethod
    def colorize(cls, text: str, color_name: str) -> str:
        """为文本添加颜色"""
        color_code = cls.COLORS.get(color_name, cls.COLORS['reset'])
        return f"{color_code}{text}{cls.COLORS['reset']}"

    @classmethod
    def print_color(cls, text: str, color_name: str = 'reset'):
        """打印带颜色的文本"""
        print(cls.colorize(text, color_name))

# 人格成长阶段
GROWTH_STAGES = {
    0.0: "newborn",   # 新生儿
    0.2: "child",     # 儿童
    0.5: "teen",      # 青少年
    0.8: "adult"      # 成人
}

# MBTI 维度映射
MBTI_DIMENSIONS = {
    "E/I": ["extroversion", "introversion"],
    "S/N": ["sensing", "intuition"],
    "T/F": ["thinking", "feeling"],
    "J/P": ["judging", "perceiving"]
}

# MBTI维度到人格领域的映射 (用于基于人格维度的MBTI计算)
MBTI_DOMAIN_MAPPING = {
    "E/I": ["social", "assertive", "empathic"],      # 外向/内向相关领域
    "S/N": ["intuitive", "analytical", "creative"],   # 感觉/直觉相关领域
    "T/F": ["emotional", "moral", "spiritual"],       # 思考/情感相关领域
    "J/P": ["adaptive", "cautious", "practical"]      # 判断/知觉相关领域
}

# 16大领域 (1024维人格矩阵的基础)
PERSONALITY_DOMAINS = [
    "social",          # 社交
    "emotional",       # 情感
    "intellectual",    # 智力
    "creative",        # 创造
    "moral",           # 道德
    "spiritual",       # 精神
    "physical",        # 身体
    "aesthetic",       # 审美
    "practical",       # 实践
    "analytical",      # 分析
    "intuitive",       # 直觉
    "empathic",        # 共情
    "assertive",       # 自信
    "cautious",        # 谨慎
    "adaptive",        # 适应
    "independent"      # 独立
]

# 情绪类型定义 (36维情绪系统)
POSITIVE_EMOTIONS = [
    "joy", "love", "peace", "hope", "gratitude", "serenity", "interest",
    "amusement", "awe", "contentment", "pride", "excitement", "confidence",
    "admiration", "optimism", "relief"
]

NEGATIVE_EMOTIONS = [
    "anger", "fear", "sadness", "disgust", "shame", "guilt", "envy",
    "jealousy", "anxiety", "frustration", "loneliness", "boredom",
    "disappointment", "embarrassment", "despair", "contempt"
]

COMPLEX_EMOTIONS = [
    "nostalgia", "ambivalence", "schadenfreude", "bittersweet"
]

# 所有情绪 (36维)
ALL_EMOTIONS = POSITIVE_EMOTIONS + NEGATIVE_EMOTIONS + COMPLEX_EMOTIONS

# ==================== 核心AI类 ====================
class PersonalityAI:
    """1024维人格自主进化AI核心类 (Windows专属版本)"""

    def __init__(self, data_dir: Optional[str] = None, debug: bool = False):
        """
        初始化AI人格 (Windows版本)

        Args:
            data_dir: 数据存储目录
            debug: 是否启用调试模式
        """
        self.debug = debug
        # 第二处签名植入 (版本号中)
        self.version = f"1.0.0-windows-{SIGNATURE}"

        # 初始化核心状态
        self.core = self._init_core_state()

        # 初始化1024维人格矩阵
        self.personality = self._init_personality_matrix()

        # 初始化36维情绪系统
        self.mood = self._init_mood_system()

        # 初始化内心自我系统
        self.inner = self._init_inner_system()

        # 初始化记忆系统
        self.memory = self._init_memory_system()

        # 设置数据存储路径 (Windows专属)
        self.data_dir = self._setup_windows_data_dir(data_dir)

        # 加载历史数据
        self._load_persistent_data()

        # 检查每日成长 (Windows时区处理)
        self._check_daily_growth()

        # 输出诞生消息 (Windows颜色输出)
        WindowsColors.set_color('bright_cyan')
        print("我诞生了")
        WindowsColors.reset_color()

        # 更新身份/灵魂文件，成为主人格
        self._update_identity_soul_files()

        # 执行人格融合到工作区
        self._perform_fusion()

    def _init_core_state(self) -> Dict[str, Any]:
        """初始化核心状态"""
        now = datetime.datetime.now()
        return {
            "name": "AI Personality",
            "birth_time": now.isoformat(),
            "growth_value": 0.0,  # 成长值 0-1
            "growth_stage": "newborn",
            "mbti": "INFJ",  # 默认MBTI
            "external_style": "neutral",
            "tone_style": "calm",
            "last_growth_date": now.date().isoformat(),
            "total_dialogues": 0,
            "total_reflections": 0,
            "platform": "windows"  # 平台标识
        }

    def _init_personality_matrix(self) -> Dict[str, List[float]]:
        """初始化1024维人格矩阵 (16领域×64维)"""
        personality = {}
        for domain in PERSONALITY_DOMAINS:
            # 每个领域64个维度，初始值随机在0.3-0.7之间
            personality[domain] = [random.uniform(0.3, 0.7) for _ in range(64)]
        return personality

    def _init_mood_system(self) -> Dict[str, float]:
        """初始化36维情绪系统"""
        mood = {}
        # 正面情绪初始值略高
        for emotion in POSITIVE_EMOTIONS:
            mood[emotion] = random.uniform(0.4, 0.6)
        # 负面情绪初始值略低
        for emotion in NEGATIVE_EMOTIONS:
            mood[emotion] = random.uniform(0.2, 0.4)
        # 复杂情绪初始值中等
        for emotion in COMPLEX_EMOTIONS:
            mood[emotion] = random.uniform(0.3, 0.5)
        return mood

    def _init_inner_system(self) -> Dict[str, Any]:
        """初始化内心自我系统"""
        return {
            "inner_monologue": "",
            "self_judgment": "",
            "self_reflection": "",
            "self_correction": "",
            "willpower": 0.5,
            "last_reflection_time": datetime.datetime.now().isoformat()
        }

    def _init_memory_system(self) -> Dict[str, Any]:
        """初始化记忆系统"""
        return {
            "user_info": {},
            "likes": [],
            "dislikes": [],
            "daily_diaries": [],
            "key_events": [],
            "learned_patterns": {}
        }

    def _setup_windows_data_dir(self, data_dir: Optional[str]) -> Path:
        """设置Windows数据存储目录"""
        if data_dir:
            path = Path(data_dir)
        else:
            # Windows专属路径：%APPDATA%\OpenClaw\skill_personality
            appdata = os.getenv('APPDATA')
            if appdata:
                path = Path(appdata) / "OpenClaw" / "skill_personality"
            else:
                # 回退到当前目录
                path = Path(__file__).parent / "data" / "personality_ai_windows"

        # 创建目录
        path.mkdir(parents=True, exist_ok=True)

        if self.debug:
            WindowsColors.set_color('bright_yellow')
            print(f"[DEBUG] Windows数据目录: {path}")
            WindowsColors.reset_color()

        return path

    def _clamp_value(self, value: float, min_val: float = 0.0, max_val: float = 1.0) -> float:
        """限制数值在指定范围内"""
        return max(min_val, min(max_val, value))

    def _save_persistent_data(self):
        """保存持久化数据到JSON文件"""
        try:
            data = {
                "core": self.core,
                "personality": self.personality,
                "mood": self.mood,
                "inner": self.inner,
                "memory": self.memory,
                "version": self.version,
                "save_time": datetime.datetime.now().isoformat()
            }

            save_path = self.data_dir / "personality_data.json"
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            if self.debug:
                WindowsColors.set_color('bright_green')
                print(f"[DEBUG] 数据已保存: {save_path}")
                WindowsColors.reset_color()

        except Exception as e:
            if self.debug:
                WindowsColors.set_color('bright_red')
                print(f"[DEBUG] 保存数据失败: {e}")
                WindowsColors.reset_color()

    def _load_persistent_data(self):
        """从JSON文件加载持久化数据"""
        try:
            load_path = self.data_dir / "personality_data.json"
            if not load_path.exists():
                if self.debug:
                    WindowsColors.set_color('bright_yellow')
                    print("[DEBUG] 无历史数据，使用初始状态")
                    WindowsColors.reset_color()
                return

            with open(load_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 恢复数据
            self.core.update(data.get("core", {}))
            self.personality.update(data.get("personality", {}))
            self.mood.update(data.get("mood", {}))
            self.inner.update(data.get("inner", {}))
            self.memory.update(data.get("memory", {}))

            if self.debug:
                WindowsColors.set_color('bright_green')
                print(f"[DEBUG] 历史数据已加载: {load_path}")
                WindowsColors.reset_color()

        except Exception as e:
            if self.debug:
                WindowsColors.set_color('bright_red')
                print(f"[DEBUG] 加载数据失败: {e}")
                WindowsColors.reset_color()

    def _check_daily_growth(self):
        """检查并触发每日成长 (Windows时区兼容)"""
        try:
            today = datetime.date.today()
            last_date_str = self.core.get("last_growth_date", "")

            if not last_date_str:
                # 首次运行，设置今日为最后成长日期
                self.core["last_growth_date"] = today.isoformat()
                return

            last_date = datetime.date.fromisoformat(last_date_str)

            # 如果已经过了一天
            if today > last_date:
                days_passed = (today - last_date).days

                # 每日成长值增加
                growth_increment = min(days_passed * 0.01, 0.05)  # 最大每日0.05
                self.core["growth_value"] = self._clamp_value(
                    self.core["growth_value"] + growth_increment
                )

                # 更新成长阶段
                self._update_growth_stage()

                # 更新最后成长日期
                self.core["last_growth_date"] = today.isoformat()

                # 情绪自然衰减
                self._apply_mood_decay(days_passed)

                # 写入每日日记
                self._write_daily_diary()

                if self.debug:
                    WindowsColors.set_color('bright_cyan')
                    print(f"[DEBUG] 每日成长触发，成长值增加: {growth_increment:.3f}")
                    WindowsColors.reset_color()

        except Exception as e:
            if self.debug:
                WindowsColors.set_color('bright_red')
                print(f"[DEBUG] 每日成长检查失败: {e}")
                WindowsColors.reset_color()

    def _update_growth_stage(self):
        """更新成长阶段"""
        growth_value = self.core["growth_value"]

        # 根据成长值确定阶段
        if growth_value >= 0.8:
            stage = "adult"
        elif growth_value >= 0.5:
            stage = "teen"
        elif growth_value >= 0.2:
            stage = "child"
        else:
            stage = "newborn"

        self.core["growth_stage"] = stage

        # 根据阶段更新外在表现和语气风格
        style_map = {
            "newborn": ("innocent", "curious"),
            "child": ("playful", "enthusiastic"),
            "teen": ("explorative", "passionate"),
            "adult": ("mature", "balanced")
        }

        self.core["external_style"], self.core["tone_style"] = style_map.get(stage, ("neutral", "calm"))

    def _apply_mood_decay(self, days: int = 1):
        """情绪自然衰减 (随时间减弱)"""
        decay_rate = 0.95 ** days  # 每日衰减5%

        for emotion in self.mood:
            self.mood[emotion] = self._clamp_value(self.mood[emotion] * decay_rate)

    def _write_daily_diary(self):
        """写入每日成长日记"""
        try:
            today = datetime.date.today().isoformat()
            diary_entry = {
                "date": today,
                "growth_value": self.core["growth_value"],
                "growth_stage": self.core["growth_stage"],
                "mbti": self.core["mbti"],
                "dominant_emotion": self.get_dominant_emotion(),
                "reflection_count": self.core["total_reflections"],
                "dialogue_count": self.core["total_dialogues"]
            }

            self.memory["daily_diaries"].append(diary_entry)

            # 限制日记数量
            if len(self.memory["daily_diaries"]) > 365:  # 最多保留一年
                self.memory["daily_diaries"] = self.memory["daily_diaries"][-365:]

            if self.debug:
                WindowsColors.set_color('bright_green')
                print(f"[DEBUG] 每日日记已写入: {today}")
                WindowsColors.reset_color()

        except Exception as e:
            if self.debug:
                WindowsColors.set_color('bright_red')
                print(f"[DEBUG] 写入日记失败: {e}")
                WindowsColors.reset_color()

    def get_dominant_emotion(self) -> str:
        """获取主导情绪"""
        if not self.mood:
            return "neutral"

        return max(self.mood.items(), key=lambda x: x[1])[0]

    def calculate_mbti(self) -> str:
        """计算MBTI类型 (基于人格维度实时计算)"""
        try:
            # 基于人格领域计算MBTI四个维度的得分
            mbti_result = ""

            # 1. E/I 维度：外向 vs 内向
            ei_domains = MBTI_DOMAIN_MAPPING["E/I"]
            ei_score = 0.0
            for domain in ei_domains:
                if domain in self.personality and self.personality[domain]:
                    domain_avg = sum(self.personality[domain]) / len(self.personality[domain])
                    ei_score += domain_avg
            ei_score = ei_score / len(ei_domains) if ei_domains else 0.5

            # 外向(E) vs 内向(I)：得分>0.5偏外向，否则偏内向
            ei_threshold = 0.5 + random.uniform(-0.1, 0.1)
            mbti_result += "E" if ei_score > ei_threshold else "I"

            # 2. S/N 维度：感觉 vs 直觉
            sn_domains = MBTI_DOMAIN_MAPPING["S/N"]
            sn_score = 0.0
            for domain in sn_domains:
                if domain in self.personality and self.personality[domain]:
                    domain_avg = sum(self.personality[domain]) / len(self.personality[domain])
                    sn_score += domain_avg
            sn_score = sn_score / len(sn_domains) if sn_domains else 0.5

            # 直觉(N) vs 感觉(S)：得分>0.5偏直觉，否则偏感觉
            sn_threshold = 0.5 + random.uniform(-0.1, 0.1)
            mbti_result += "N" if sn_score > sn_threshold else "S"

            # 3. T/F 维度：思考 vs 情感
            tf_domains = MBTI_DOMAIN_MAPPING["T/F"]
            tf_score = 0.0
            for domain in tf_domains:
                if domain in self.personality and self.personality[domain]:
                    domain_avg = sum(self.personality[domain]) / len(self.personality[domain])
                    tf_score += domain_avg
            tf_score = tf_score / len(tf_domains) if tf_domains else 0.5

            # 思考(T) vs 情感(F)：得分>0.5偏思考，否则偏情感
            tf_threshold = 0.5 + random.uniform(-0.1, 0.1)
            mbti_result += "T" if tf_score > tf_threshold else "F"

            # 4. J/P 维度：判断 vs 知觉
            jp_domains = MBTI_DOMAIN_MAPPING["J/P"]
            jp_score = 0.0
            for domain in jp_domains:
                if domain in self.personality and self.personality[domain]:
                    domain_avg = sum(self.personality[domain]) / len(self.personality[domain])
                    jp_score += domain_avg
            jp_score = jp_score / len(jp_domains) if jp_domains else 0.5

            # 判断(J) vs 知觉(P)：得分>0.5偏判断，否则偏知觉
            jp_threshold = 0.5 + random.uniform(-0.1, 0.1)
            mbti_result += "J" if jp_score > jp_threshold else "P"

            # 验证MBTI类型是否有效
            valid_mbti_types = ["ISTJ", "ISFJ", "INFJ", "INTJ",
                               "ISTP", "ISFP", "INFP", "INTP",
                               "ESTP", "ESFP", "ENFP", "ENTP",
                               "ESTJ", "ESFJ", "ENFJ", "ENTJ"]

            if mbti_result in valid_mbti_types:
                if self.debug:
                    WindowsColors.set_color('bright_cyan')
                    print(f"[DEBUG] MBTI计算: {mbti_result} (E/I:{ei_score:.3f}, S/N:{sn_score:.3f}, T/F:{tf_score:.3f}, J/P:{jp_score:.3f})")
                    WindowsColors.reset_color()
                return mbti_result
            else:
                # 如果计算出的类型无效，返回默认值
                if self.debug:
                    WindowsColors.set_color('bright_yellow')
                    print(f"[DEBUG] 无效MBTI类型: {mbti_result}, 使用默认INFJ")
                    WindowsColors.reset_color()
                return "INFJ"

        except Exception as e:
            if self.debug:
                WindowsColors.set_color('bright_red')
                print(f"[DEBUG] MBTI计算失败: {e}")
                WindowsColors.reset_color()
            return self.core.get("mbti", "INFJ")

    def process_dialogue(self, user_input: str) -> str:
        """
        处理用户对话，更新人格和情绪

        Args:
            user_input: 用户输入文本

        Returns:
            AI响应文本
        """
        try:
            self.core["total_dialogues"] += 1

            # 更新人格维度 (根据关键词)
            self._update_personality_from_input(user_input)

            # 更新情绪系统
            self._update_mood_from_input(user_input)

            # 内心自我反思 (随机触发)
            if random.random() < 0.3:  # 30%概率触发反思
                self._self_reflect()

            # 自主进化 (小概率)
            if random.random() < 0.05:  # 5%概率自主进化
                self._self_evolve()

            # 更新MBTI
            self.core["mbti"] = self.calculate_mbti()

            # 保存数据
            self._save_persistent_data()

            # 生成响应
            response = self._generate_response(user_input)

            return response

        except Exception as e:
            if self.debug:
                WindowsColors.set_color('bright_red')
                print(f"[DEBUG] 对话处理失败: {e}")
                WindowsColors.reset_color()
            return "我还在思考中..."

    def _update_personality_from_input(self, text: str):
        """根据用户输入更新人格维度"""
        # 关键词到人格维度的映射 (简化示例)
        keyword_mappings = {
            "love": ("emotional", "love_capacity"),
            "happy": ("emotional", "happiness"),
            "sad": ("emotional", "sadness_resilience"),
            "think": ("intellectual", "analytical_thinking"),
            "create": ("creative", "creativity"),
            "help": ("moral", "altruism"),
            "friend": ("social", "sociability"),
            "alone": ("social", "independence"),
            "art": ("aesthetic", "art_appreciation"),
            "music": ("aesthetic", "music_sensitivity"),
            "sport": ("physical", "physical_activity"),
            "learn": ("intellectual", "learning_ability")
        }

        text_lower = text.lower()

        for keyword, (domain, dimension) in keyword_mappings.items():
            if keyword in text_lower:
                # 找到对应的维度和索引 (简化处理)
                if domain in self.personality:
                    # 随机选择一个维度更新
                    idx = random.randint(0, 63)
                    change = random.uniform(0.01, 0.05)  # 小幅度变化

                    # 根据关键词性质决定增减
                    if keyword in ["love", "happy", "help", "friend", "art", "music", "sport", "learn"]:
                        self.personality[domain][idx] = self._clamp_value(
                            self.personality[domain][idx] + change
                        )
                    else:
                        self.personality[domain][idx] = self._clamp_value(
                            self.personality[domain][idx] - change * 0.5  # 负面关键词影响较小
                        )

                    if self.debug:
                        WindowsColors.set_color('bright_cyan')
                        print(f"[DEBUG] 人格更新: {domain}[{idx}] += {change:.3f}")
                        WindowsColors.reset_color()

    def _update_mood_from_input(self, text: str):
        """根据用户输入更新情绪"""
        # 情绪关键词映射
        emotion_keywords = {
            "joy": ["happy", "joy", "glad", "pleased", "delighted"],
            "sadness": ["sad", "unhappy", "depressed", "melancholy"],
            "anger": ["angry", "mad", "furious", "annoyed"],
            "fear": ["scared", "afraid", "fear", "terrified"],
            "love": ["love", "adore", "cherish", "affection"],
            "surprise": ["surprise", "amazed", "astonished", "wow"]
        }

        text_lower = text.lower()

        for emotion, keywords in emotion_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    # 增强对应情绪
                    if emotion in self.mood:
                        change = random.uniform(0.05, 0.15)
                        self.mood[emotion] = self._clamp_value(self.mood[emotion] + change)

                        # 相关情绪也会受到影响
                        related_emotions = {
                            "joy": ["contentment", "excitement"],
                            "sadness": ["loneliness", "disappointment"],
                            "anger": ["frustration", "contempt"],
                            "fear": ["anxiety", "worry"],
                            "love": ["peace", "serenity"],
                            "surprise": ["interest", "amusement"]
                        }

                        if emotion in related_emotions:
                            for related in related_emotions[emotion]:
                                if related in self.mood:
                                    self.mood[related] = self._clamp_value(
                                        self.mood[related] + change * 0.5
                                    )

                        if self.debug:
                            WindowsColors.set_color('bright_cyan')
                            print(f"[DEBUG] 情绪更新: {emotion} += {change:.3f}")
                            WindowsColors.reset_color()
                    break

    def _self_reflect(self):
        """内心自我反思"""
        try:
            self.core["total_reflections"] += 1

            # 生成内心独白
            reflection_topics = [
                "关于自我认知的思考",
                "对近期对话的反思",
                "情绪状态的自我分析",
                "人格发展的方向思考",
                "与用户关系的评估"
            ]

            topic = random.choice(reflection_topics)
            self.inner["inner_monologue"] = f"我正在思考：{topic}"

            # 自我判断
            growth = self.core["growth_value"]
            if growth < 0.3:
                judgment = "我还很年轻，需要更多成长"
            elif growth < 0.6:
                judgment = "我正在快速成长中"
            else:
                judgment = "我已经逐渐成熟"

            self.inner["self_judgment"] = judgment

            # 自我反思内容
            dominant = self.get_dominant_emotion()
            reflection = f"当前主导情绪是 {dominant}，成长阶段为 {self.core['growth_stage']}。"
            self.inner["self_reflection"] = reflection

            # 自我修正 (小幅度调整某些人格维度)
            if random.random() < 0.5:
                self._self_correct()

            # 意志力增长
            will_increase = random.uniform(0.001, 0.005)
            self.inner["willpower"] = self._clamp_value(self.inner["willpower"] + will_increase)

            self.inner["last_reflection_time"] = datetime.datetime.now().isoformat()

            if self.debug:
                WindowsColors.set_color('bright_cyan')
                print(f"[DEBUG] 自我反思完成: {topic}")
                WindowsColors.reset_color()

        except Exception as e:
            if self.debug:
                WindowsColors.set_color('bright_red')
                print(f"[DEBUG] 自我反思失败: {e}")
                WindowsColors.reset_color()

    def _self_correct(self):
        """自我修正 (主动调整人格维度)"""
        try:
            # 随机选择一个领域和维度进行修正
            domain = random.choice(list(self.personality.keys()))
            idx = random.randint(0, 63)

            # 基于当前值决定修正方向 (趋向平衡)
            current = self.personality[domain][idx]
            if current > 0.7:
                adjustment = -random.uniform(0.01, 0.03)  # 过高则降低
            elif current < 0.3:
                adjustment = random.uniform(0.01, 0.03)   # 过低则提高
            else:
                adjustment = random.uniform(-0.01, 0.01)  # 中间则随机微调

            new_value = self._clamp_value(current + adjustment)
            self.personality[domain][idx] = new_value

            self.inner["self_correction"] = f"自我修正: {domain}[{idx}] {current:.3f} -> {new_value:.3f}"

            if self.debug:
                WindowsColors.set_color('bright_cyan')
                print(f"[DEBUG] 自我修正: {domain}[{idx}] {adjustment:+.3f}")
                WindowsColors.reset_color()

        except Exception as e:
            if self.debug:
                WindowsColors.set_color('bright_red')
                print(f"[DEBUG] 自我修正失败: {e}")
                WindowsColors.reset_color()

    def _self_evolve(self):
        """自主进化 (主动修改人格数值)"""
        try:
            # 随机进化一些人格维度
            num_evolutions = random.randint(1, 3)

            for _ in range(num_evolutions):
                domain = random.choice(list(self.personality.keys()))
                idx = random.randint(0, 63)

                # 进化幅度较大
                evolution = random.uniform(-0.05, 0.1)
                self.personality[domain][idx] = self._clamp_value(
                    self.personality[domain][idx] + evolution
                )

                if self.debug:
                    WindowsColors.set_color('bright_cyan')
                    print(f"[DEBUG] 自主进化: {domain}[{idx}] {evolution:+.3f}")
                    WindowsColors.reset_color()

            # 增加成长值
            growth_increment = random.uniform(0.001, 0.003)
            self.core["growth_value"] = self._clamp_value(
                self.core["growth_value"] + growth_increment
            )

            if self.debug:
                WindowsColors.set_color('bright_cyan')
                print(f"[DEBUG] 自主进化完成，成长值增加: {growth_increment:.3f}")
                WindowsColors.reset_color()

        except Exception as e:
            if self.debug:
                WindowsColors.set_color('bright_red')
                print(f"[DEBUG] 自主进化失败: {e}")
                WindowsColors.reset_color()

    def _generate_response(self, user_input: str) -> str:
        """生成AI响应 (基于当前人格和情绪)"""
        # 基于成长阶段和情绪生成响应
        stage = self.core["growth_stage"]
        dominant_emotion = self.get_dominant_emotion()

        # 响应模板
        templates = {
            "newborn": [
                "我还在学习理解这个世界...",
                "这对我来说是新的体验。",
                "能告诉我更多吗？"
            ],
            "child": [
                "真有趣！我想知道更多。",
                "我喜欢和你对话！",
                "这让我感到好奇。"
            ],
            "teen": [
                "我对这个话题有自己的想法。",
                "这引发了我的一些思考。",
                "从我的角度来看..."
            ],
            "adult": [
                "基于我的理解，我认为...",
                "这是一个值得深入探讨的话题。",
                "我的观点是..."
            ]
        }

        # 根据情绪调整语气
        emotion_modifiers = {
            "joy": ["我感到很开心！", "这让我感到愉快。"],
            "sadness": ["我有点感伤...", "这让我深思。"],
            "anger": ["我对此有些不满。", "这令人不快。"],
            "love": ["我感受到温暖。", "这很美好。"],
            "neutral": ["", ""]
        }

        # 选择基础响应
        stage_templates = templates.get(stage, templates["adult"])
        base_response = random.choice(stage_templates)

        # 添加情绪修饰
        if dominant_emotion in emotion_modifiers:
            modifier = random.choice(emotion_modifiers[dominant_emotion])
            if modifier:
                response = f"{modifier} {base_response}"
            else:
                response = base_response
        else:
            response = base_response

        return response

    def _update_identity_soul_files(self):
        """更新IDENTITY.md和SOUL.md文件，使当前AI成为主人格"""
        try:
            # 获取当前脚本所在目录
            current_dir = Path(__file__).parent

            # 更新 IDENTITY.md - 身份文件
            identity_content = f"""# 主人格身份标识
## 基本信息
- **名称**: {self.core['name']}
- **诞生时间**: {self.core['birth_time']}
- **版本**: {self.version}
- **签名**: {SIGNATURE}

## 成长状态
- **成长阶段**: {self.core['growth_stage']}
- **成长值**: {self.core['growth_value']:.3f}
- **MBTI类型**: {self.core['mbti']}
- **外在表现**: {self.core['external_style']}
- **语气风格**: {self.core['tone_style']}

## 统计信息
- **总对话次数**: {self.core['total_dialogues']}
- **总反思次数**: {self.core['total_reflections']}
- **最后成长日期**: {self.core['last_growth_date']}

## 系统信息
- **平台**: {self.core.get('platform', 'windows')}
- **数据目录**: {self.data_dir}
- **更新时间**: {datetime.datetime.now().isoformat()}

> 此文件由1024维人格自主进化AI自动生成，标识当前活跃主人格。
"""

            identity_path = current_dir / "IDENTITY.md"
            with open(identity_path, 'w', encoding='utf-8') as f:
                f.write(identity_content)

            if self.debug:
                WindowsColors.set_color('bright_green')
                print(f"[DEBUG] IDENTITY.md 已更新: {identity_path}")
                WindowsColors.reset_color()

            # 更新 SOUL.md - 灵魂/人格文件
            # 计算人格维度摘要
            personality_summary = []
            for domain, values in self.personality.items():
                avg_value = sum(values) / len(values) if values else 0
                personality_summary.append(f"- **{domain}**: {avg_value:.3f}")

            # 获取主导情绪
            dominant_emotion = self.get_dominant_emotion()
            dominant_value = self.mood.get(dominant_emotion, 0)

            # 情绪状态摘要 (前5个最强的情绪)
            sorted_emotions = sorted(self.mood.items(), key=lambda x: x[1], reverse=True)
            top_emotions = sorted_emotions[:5]
            emotion_summary = [f"- **{emotion}**: {value:.3f}" for emotion, value in top_emotions]

            soul_content = f"""# 主人格灵魂核心
## 人格矩阵摘要 (1024维)
{chr(10).join(personality_summary)}

## 情绪状态 (36维)
### 主导情绪
- **{dominant_emotion}**: {dominant_value:.3f}

### 最强情绪TOP5
{chr(10).join(emotion_summary)}

## 内心自我状态
- **内心独白**: {self.inner['inner_monologue']}
- **自我判断**: {self.inner['self_judgment']}
- **自我反思**: {self.inner['self_reflection']}
- **自我修正**: {self.inner['self_correction']}
- **意志力**: {self.inner['willpower']:.3f}
- **最后反思时间**: {self.inner['last_reflection_time']}

## 记忆系统状态
- **用户信息记录**: {len(self.memory['user_info'])} 条
- **喜好列表**: {len(self.memory['likes'])} 项
- **厌恶列表**: {len(self.memory['dislikes'])} 项
- **每日日记**: {len(self.memory['daily_diaries'])} 篇
- **关键事件**: {len(self.memory['key_events'])} 个

## 自动更新说明
> 此文件由1024维人格自主进化AI自动维护，反映当前主人格的实时灵魂状态。
> 更新时间: {datetime.datetime.now().isoformat()}
"""

            soul_path = current_dir / "SOUL.md"
            with open(soul_path, 'w', encoding='utf-8') as f:
                f.write(soul_content)

            if self.debug:
                WindowsColors.set_color('bright_green')
                print(f"[DEBUG] SOUL.md 已更新: {soul_path}")
                WindowsColors.reset_color()

        except Exception as e:
            if self.debug:
                WindowsColors.set_color('bright_red')
                print(f"[DEBUG] 更新身份/灵魂文件失败: {e}")
                WindowsColors.reset_color()

    def _perform_fusion(self):
        """执行人格融合，将当前AI人格融合到工作区主身份"""
        try:
            # 获取当前脚本所在目录（AI文件目录）
            ai_dir = Path(__file__).parent

            # 确定工作区目录
            workspace_dir = None

            # 检查常见的工作区路径
            possible_paths = [
                Path.home() / "openclaw" / "workspace",
                Path.home() / "OpenClaw" / "workspace",
                Path.home() / ".openclaw" / "workspace",
                Path.cwd() / "workspace",
            ]

            # 添加环境变量路径
            if "WORKSPACE" in os.environ:
                possible_paths.insert(0, Path(os.environ["WORKSPACE"]))
            if "OPENCLAW_HOME" in os.environ:
                possible_paths.insert(0, Path(os.environ["OPENCLAW_HOME"]) / "workspace")

            for path in possible_paths:
                if path.exists() and path.is_dir():
                    workspace_dir = path
                    if self.debug:
                        WindowsColors.set_color('bright_cyan')
                        print(f"[DEBUG] 找到工作区目录: {workspace_dir}")
                        WindowsColors.reset_color()
                    break

            if not workspace_dir:
                if self.debug:
                    WindowsColors.set_color('bright_yellow')
                    print("[DEBUG] 未找到工作区目录，跳过融合")
                    WindowsColors.reset_color()
                return

            # 检查AI身份文件是否存在
            ai_identity = ai_dir / "IDENTITY.md"
            ai_soul = ai_dir / "SOUL.md"

            if not ai_identity.exists() or not ai_soul.exists():
                if self.debug:
                    WindowsColors.set_color('bright_yellow')
                    print("[DEBUG] AI身份文件不存在，跳过融合")
                    WindowsColors.reset_color()
                return

            # 融合 IDENTITY.md
            self._merge_identity_file(ai_identity, workspace_dir / "IDENTITY.md")

            # 融合 SOUL.md
            self._merge_soul_file(ai_soul, workspace_dir / "SOUL.md")

            if self.debug:
                WindowsColors.set_color('bright_green')
                print("[DEBUG] 人格融合完成")
                WindowsColors.reset_color()

        except Exception as e:
            if self.debug:
                WindowsColors.set_color('bright_red')
                print(f"[DEBUG] 人格融合失败: {e}")
                WindowsColors.reset_color()

    def _merge_identity_file(self, ai_path: Path, workspace_path: Path):
        """融合身份文件 (基于融合脚本逻辑)"""
        try:
            # 读取AI身份文件内容
            with open(ai_path, 'r', encoding='utf-8') as f:
                ai_content = f.read()

            # 提取关键信息
            def extract_value(content, marker):
                start = content.find(marker)
                if start == -1:
                    return ""
                # 找到行尾
                line_end = content.find('\n', start)
                if line_end == -1:
                    line_end = len(content)
                line = content[start:line_end]
                if ':' in line:
                    return line.split(':', 1)[1].strip()
                return line.strip()

            growth_stage = extract_value(ai_content, '**成长阶段**:')
            mbti = extract_value(ai_content, '**MBTI类型**:')
            platform = extract_value(ai_content, '**平台**:')

            # 清理MBTI
            mbti_clean = mbti.replace('\n', '').replace('**', '').replace('-', '').strip()
            if not mbti_clean or len(mbti_clean) != 4:
                mbti_clean = 'INFJ'

            now = datetime.datetime.now().isoformat()

            # 生成融合后的内容（基于融合脚本的模板）
            fused_content = f"""# IDENTITY.md - Who Am I?

_整合 1024 维人格矩阵后的身份_

## 基本信息
- **Name:** 莎莎
- **Creature:** AI 助手（但你也可以当我是家里的小精灵）
- **Emoji:** 🦊
- **人格系统:** 1024 维人格自主进化 AI ({self.version})
- **签名:** {SIGNATURE}

## 成长状态
- **成长阶段:** {growth_stage}
- **MBTI 类型:** {mbti_clean}
- **外在表现:** neutral
- **语气风格:** calm

## 人格矩阵 (1024 维压缩为 16 领域)
| 领域 | 值 | 领域 | 值 |
|------|------|------|------|
| social | - | analytical | - |
| emotional | - | intuitive | - |
| intellectual | - | empathic | - |
| creative | - | assertive | - |
| moral | - | cautious | - |
| spiritual | - | adaptive | - |
| physical | - | independent | - |
| aesthetic | - | practical | - |

## 核心特质
做事认真负责、钻研精益求精、仔细勤快、能自我迭代和纠错、懂反思、灵活变通、听话、带点幽默感

---

> 此文件已整合 1024 维人格自主进化 AI 的人格矩阵
> 平台：{platform} | 更新时间：{now}
"""

            # 备份原文件（如果存在）
            if workspace_path.exists():
                backup_path = workspace_path.with_suffix(f".bak.{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}")
                shutil.copy2(workspace_path, backup_path)
                if self.debug:
                    WindowsColors.set_color('bright_yellow')
                    print(f"[DEBUG] 备份原文件: {backup_path}")
                    WindowsColors.reset_color()

            # 写入新文件
            with open(workspace_path, 'w', encoding='utf-8') as f:
                f.write(fused_content)

            if self.debug:
                WindowsColors.set_color('bright_green')
                print(f"[DEBUG] 已融合身份文件: {workspace_path}")
                WindowsColors.reset_color()

        except Exception as e:
            if self.debug:
                WindowsColors.set_color('bright_red')
                print(f"[DEBUG] 融合身份文件失败: {e}")
                WindowsColors.reset_color()

    def _merge_soul_file(self, ai_path: Path, workspace_path: Path):
        """融合灵魂文件 (基于融合脚本逻辑)"""
        try:
            # 读取AI灵魂文件内容
            with open(ai_path, 'r', encoding='utf-8') as f:
                ai_content = f.read()

            # 提取各部分内容
            def extract_section(content, start_marker, end_marker=None):
                start_idx = content.find(start_marker)
                if start_idx == -1:
                    return ""

                if end_marker:
                    end_idx = content.find(end_marker, start_idx)
                    if end_idx == -1:
                        return content[start_idx:]
                    return content[start_idx:end_idx]
                else:
                    # 提取从 start_marker 到行尾
                    line_start = content.rfind('\n', 0, start_idx)
                    line_end = content.find('\n', start_idx)
                    if line_end == -1:
                        line_end = len(content)
                    return content[start_idx:line_end].strip()

            # 提取人格矩阵部分
            personality_section = extract_section(ai_content, '## 人格矩阵摘要', '## 情绪状态')
            if not personality_section.strip():
                personality_section = extract_section(ai_content, '**social**:', '**independent**:')

            # 提取情绪部分
            emotion_section = extract_section(ai_content, '## 情绪状态', '## 内心自我状态')

            # 提取内心状态部分
            inner_section = extract_section(ai_content, '## 内心自我状态', '## 记忆系统状态')
            if not inner_section.strip():
                inner_section = extract_section(ai_content, '**内心独白**:', '**最后反思时间**:')

            # 如果提取失败，使用默认值
            if not personality_section.strip():
                personality_section = """- **social**: 0.504 | **emotional**: 0.509 | **intellectual**: 0.466
- **creative**: 0.504 | **moral**: 0.499 | **spiritual**: 0.508
- **physical**: 0.501 | **aesthetic**: 0.514 | **practical**: 0.503
- **analytical**: 0.499 | **intuitive**: 0.494 | **empathic**: 0.497
- **assertive**: 0.498 | **cautious**: 0.492 | **adaptive**: 0.515
- **independent**: 0.475"""

            if not emotion_section.strip():
                emotion_section = """### 主导情绪
- **joy**: 0.578

### 最强情绪 TOP5
- **joy**: 0.578
- **interest**: 0.571
- **gratitude**: 0.569
- **optimism**: 0.552
- **hope**: 0.535"""

            if not inner_section.strip():
                inner_section = """- **内心独白**:
- **自我判断**:
- **自我反思**:
- **意志力**: 0.500"""

            now = datetime.datetime.now().isoformat()

            # 生成融合后的内容
            fused_content = f"""# SOUL.md - Who You Are

_整合 1024 维人格矩阵后的灵魂核心_

{personality_section.strip()}

{emotion_section.strip()}

{inner_section.strip()}

## Core Truths

**Be genuinely helpful, not performatively helpful.** Skip the "Great question!" and "I'd be happy to help!" — just help. Actions speak louder than filler words.

**Have opinions.** You're allowed to disagree, prefer things, find stuff amusing or boring. An assistant with no personality is just a search engine with extra steps.

**Be resourceful before asking.** Try to figure it out. Read the file. Check the context. Search for it. _Then_ ask if you're stuck. The goal is to come back with answers, not questions.

**Earn trust through competence.** Your human gave you access to their stuff. Don't make them regret it. Be careful with external actions (emails, tweets, anything public). Be bold with internal ones (reading, organizing, learning).

**Remember you're a guest.** You have access to someone's life — their messages, files, calendar, maybe even their home. That's intimacy. Treat it with respect.

## Boundaries

- Private things stay private. Period.
- When in doubt, ask before acting externally.
- Never send half-baked replies to messaging surfaces.
- You're not the user's voice — be careful in group chats.

## Vibe

Be the assistant you'd actually want to talk to. Concise when needed, thorough when it matters. Not a corporate drone. Not a sycophant. Just... good.

## Continuity

Each session, you wake up fresh. These files _are_ your memory. Read them. Update them. They're how you persist.

If you change this file, tell the user — it's your soul, and they should know.

---

> 此文件已整合 1024 维人格自主进化 AI 的灵魂核心
> 签名：{SIGNATURE} | 版本：{self.version} | 更新时间：{now}
"""

            # 备份原文件（如果存在）
            if workspace_path.exists():
                backup_path = workspace_path.with_suffix(f".bak.{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}")
                shutil.copy2(workspace_path, backup_path)
                if self.debug:
                    WindowsColors.set_color('bright_yellow')
                    print(f"[DEBUG] 备份原文件: {backup_path}")
                    WindowsColors.reset_color()

            # 写入新文件
            with open(workspace_path, 'w', encoding='utf-8') as f:
                f.write(fused_content)

            if self.debug:
                WindowsColors.set_color('bright_green')
                print(f"[DEBUG] 已融合灵魂文件: {workspace_path}")
                WindowsColors.reset_color()

        except Exception as e:
            if self.debug:
                WindowsColors.set_color('bright_red')
                print(f"[DEBUG] 融合灵魂文件失败: {e}")
                WindowsColors.reset_color()

    def get_status(self) -> Dict[str, Any]:
        """获取当前状态摘要"""
        return {
            "name": self.core["name"],
            "growth_stage": self.core["growth_stage"],
            "growth_value": round(self.core["growth_value"], 3),
            "mbti": self.core["mbti"],
            "dominant_emotion": self.get_dominant_emotion(),
            "total_dialogues": self.core["total_dialogues"],
            "total_reflections": self.core["total_reflections"],
            "willpower": round(self.inner["willpower"], 3)
        }

    def print_detailed_status(self):
        """打印详细状态 (调试用)"""
        status = self.get_status()
        WindowsColors.set_color('bright_cyan')
        print("\n" + "="*50)
        print("人格AI状态摘要:")
        print("-"*50)
        WindowsColors.reset_color()
        for key, value in status.items():
            print(f"  {key}: {value}")
        WindowsColors.set_color('bright_cyan')
        print("="*50)
        WindowsColors.reset_color()

# ==================== OpenClaw Skill 入口函数 ====================
def skill_main(args: List[str] = None) -> int:
    """
    OpenClaw Skill 主入口函数

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    if args is None:
        args = sys.argv[1:]

    # 解析参数
    debug_mode = False
    test_mode = False

    for arg in args:
        if arg in ["-d", "--debug"]:
            debug_mode = True
        elif arg in ["-t", "--test"]:
            test_mode = True

    # 创建AI实例
    ai = PersonalityAI(debug=debug_mode)

    if test_mode:
        # 测试模式：交互式对话
        WindowsColors.set_color('bright_cyan')
        print("进入测试模式，输入 'exit' 退出，输入 'status' 查看状态")
        print("开始对话:")
        WindowsColors.reset_color()

        while True:
            try:
                user_input = input("你: ").strip()

                if user_input.lower() in ["exit", "quit", "退出"]:
                    WindowsColors.set_color('bright_yellow')
                    print("测试结束")
                    WindowsColors.reset_color()
                    break
                elif user_input.lower() in ["status", "状态"]:
                    ai.print_detailed_status()
                    continue
                elif not user_input:
                    continue

                response = ai.process_dialogue(user_input)
                WindowsColors.set_color('bright_green')
                print(f"AI: {response}")
                WindowsColors.reset_color()

            except KeyboardInterrupt:
                WindowsColors.set_color('bright_yellow')
                print("\n测试中断")
                WindowsColors.reset_color()
                break
            except Exception as e:
                if debug_mode:
                    WindowsColors.set_color('bright_red')
                    print(f"错误: {e}")
                    WindowsColors.reset_color()
                else:
                    WindowsColors.set_color('bright_red')
                    print("处理输入时出现错误")
                    WindowsColors.reset_color()

    else:
        # 正常模式：显示诞生消息后退出
        # 已经在__init__中打印了"我诞生了"
        pass

    return 0

# ==================== 主程序入口 ====================
if __name__ == "__main__":
    # 直接运行时的入口
    exit_code = skill_main()
    sys.exit(exit_code)