#!/usr/bin/env python3
"""微信聊天记录解析器（bf-skill 版）

与 ex-skill 版的区别：
- 新增 --self 参数，提取用户自己的消息用于风格分析
- 同时输出双方互动模式和共同记忆
- 新增"近况提取"（最近 30 天）

Usage:
    python3 wechat_parser.py --file <path> --self <your_name> --target <gf_name> --output <output_path> [--format auto]
"""

import argparse
import json
import re
import os
import sys
from datetime import datetime, timedelta
from typing import Optional
from pathlib import Path


def detect_format(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()

    if ext == '.json':
        return 'liuhen'
    elif ext == '.csv':
        return 'wechatmsg_csv'
    elif ext == '.html' or ext == '.htm':
        return 'wechatmsg_html'
    elif ext == '.db' or ext == '.sqlite':
        return 'pywxdump'
    elif ext == '.txt':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            first_lines = f.read(2000)
        if re.search(r'\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}', first_lines):
            return 'wechatmsg_txt'
        return 'plaintext'
    else:
        return 'plaintext'


def parse_wechatmsg_txt(file_path: str, self_name: str, target_name: str) -> dict:
    """解析 WeChatMsg 导出的 txt 格式"""
    messages = []
    current_msg = None

    msg_pattern = re.compile(r'^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+(.+)$')

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            line = line.rstrip('\n')
            match = msg_pattern.match(line)
            if match:
                if current_msg:
                    messages.append(current_msg)
                timestamp, sender = match.groups()
                current_msg = {
                    'timestamp': timestamp,
                    'sender': sender.strip(),
                    'content': ''
                }
            elif current_msg and line.strip():
                if current_msg['content']:
                    current_msg['content'] += '\n'
                current_msg['content'] += line

    if current_msg:
        messages.append(current_msg)

    return analyze_messages(messages, self_name, target_name)


def parse_liuhen_json(file_path: str, self_name: str, target_name: str) -> dict:
    """解析留痕导出的 JSON 格式"""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    messages = []
    msg_list = data if isinstance(data, list) else data.get('messages', data.get('data', []))

    for msg in msg_list:
        messages.append({
            'timestamp': msg.get('time', msg.get('timestamp', '')),
            'sender': msg.get('sender', msg.get('nickname', msg.get('from', ''))),
            'content': msg.get('content', msg.get('message', msg.get('text', '')))
        })

    return analyze_messages(messages, self_name, target_name)


def parse_plaintext(file_path: str, self_name: str, target_name: str) -> dict:
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    return {
        'raw_text': content,
        'self_name': self_name,
        'target_name': target_name,
        'format': 'plaintext',
        'message_count': 0,
        'analysis': {
            'note': '纯文本格式，需要人工辅助分析'
        }
    }


def is_self_message(sender: str, self_name: str) -> bool:
    """判断是否是用户自己的消息"""
    if not sender or not self_name:
        return False
    return self_name in sender or sender in ['我', 'Me', 'me']


def is_target_message(sender: str, target_name: str) -> bool:
    """判断是否是女朋友的消息"""
    if not sender or not target_name:
        return False
    return target_name in sender


def analyze_text_style(messages: list) -> dict:
    """分析消息文本风格"""
    all_text = ' '.join([m['content'] for m in messages if m.get('content')])

    # 语气词
    particles = re.findall(r'[哈嗯哦噢嘿唉呜啊呀吧嘛呢吗么]+', all_text)
    particle_freq = {}
    for p in particles:
        particle_freq[p] = particle_freq.get(p, 0) + 1
    top_particles = sorted(particle_freq.items(), key=lambda x: -x[1])[:15]

    # emoji
    emoji_pattern = re.compile(
        r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF'
        r'\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF'
        r'\U00002702-\U000027B0\U0000FE00-\U0000FE0F'
        r'\U0001F900-\U0001F9FF]+', re.UNICODE
    )
    emojis = emoji_pattern.findall(all_text)
    emoji_freq = {}
    for e in emojis:
        emoji_freq[e] = emoji_freq.get(e, 0) + 1
    top_emojis = sorted(emoji_freq.items(), key=lambda x: -x[1])[:10]

    # 消息长度
    msg_lengths = [len(m['content']) for m in messages if m.get('content')]
    avg_length = sum(msg_lengths) / len(msg_lengths) if msg_lengths else 0

    # 标点
    punctuation_counts = {
        '句号': all_text.count('。'),
        '感叹号': all_text.count('！') + all_text.count('!'),
        '问号': all_text.count('？') + all_text.count('?'),
        '省略号': all_text.count('...') + all_text.count('…'),
        '波浪号': all_text.count('～') + all_text.count('~'),
    }

    # 口头禅（高频短语，2-4字）
    words = re.findall(r'[一-鿿]{2,4}', all_text)
    word_freq = {}
    for w in words:
        word_freq[w] = word_freq.get(w, 0) + 1
    top_phrases = sorted(word_freq.items(), key=lambda x: -x[1])[:20]

    return {
        'top_particles': top_particles,
        'top_emojis': top_emojis,
        'avg_message_length': round(avg_length, 1),
        'punctuation_habits': punctuation_counts,
        'message_style': 'short_burst' if avg_length < 20 else 'long_form',
        'top_phrases': top_phrases,
    }


def analyze_messages(messages: list, self_name: str, target_name: str) -> dict:
    """分析消息列表"""
    self_msgs = [m for m in messages if is_self_message(m.get('sender', ''), self_name)]
    target_msgs = [m for m in messages if is_target_message(m.get('sender', ''), target_name)]

    # 分析用户自己的风格
    self_style = analyze_text_style(self_msgs)

    # 分析女朋友的风格（用于理解她）
    target_style = analyze_text_style(target_msgs)

    # 提取近况（最近 30 天的消息）
    recent_msgs = []
    try:
        cutoff = datetime.now() - timedelta(days=30)
        for m in messages:
            ts = m.get('timestamp', '')
            if ts:
                try:
                    msg_time = datetime.strptime(ts[:19], '%Y-%m-%d %H:%M:%S')
                    if msg_time > cutoff:
                        recent_msgs.append(m)
                except (ValueError, TypeError):
                    pass
    except Exception:
        pass

    # 互动模式分析
    interaction = analyze_interaction(messages, self_name, target_name)

    return {
        'self_name': self_name,
        'target_name': target_name,
        'total_messages': len(messages),
        'self_messages': len(self_msgs),
        'target_messages': len(target_msgs),
        'self_style': self_style,
        'target_style': target_style,
        'interaction': interaction,
        'recent_messages_count': len(recent_msgs),
        'self_sample_messages': [m['content'] for m in self_msgs[:80] if m.get('content')],
        'conversation_samples': extract_conversation_samples(messages, self_name, target_name),
    }


def analyze_interaction(messages: list, self_name: str, target_name: str) -> dict:
    """分析互动模式"""
    self_initiated = 0
    target_initiated = 0
    last_sender = None

    for m in messages:
        sender = m.get('sender', '')
        if is_self_message(sender, self_name):
            if last_sender is None or is_target_message(last_sender, target_name):
                self_initiated += 1
            last_sender = 'self'
        elif is_target_message(sender, target_name):
            if last_sender is None or is_self_message(last_sender, self_name):
                target_initiated += 1
            last_sender = 'target'

    return {
        'self_initiated_conversations': self_initiated,
        'target_initiated_conversations': target_initiated,
        'who_initiates_more': 'self' if self_initiated > target_initiated else 'target',
    }


def extract_conversation_samples(messages: list, self_name: str, target_name: str, max_samples: int = 20) -> list:
    """提取对话片段样本（含上下文）"""
    samples = []
    i = 0
    while i < len(messages) and len(samples) < max_samples:
        m = messages[i]
        if is_self_message(m.get('sender', ''), self_name) and m.get('content'):
            context_start = max(0, i - 2)
            context_end = min(len(messages), i + 3)
            sample = []
            for j in range(context_start, context_end):
                msg = messages[j]
                sender = msg.get('sender', '')
                if is_self_message(sender, self_name):
                    role = '他'
                elif is_target_message(sender, target_name):
                    role = '她'
                else:
                    role = sender
                sample.append(f"{role}：{msg.get('content', '')}")
            samples.append('\n'.join(sample))
            i = context_end
        else:
            i += 1

    return samples


def main():
    parser = argparse.ArgumentParser(description='微信聊天记录解析器（bf-skill 版）')
    parser.add_argument('--file', required=True, help='输入文件路径')
    parser.add_argument('--self', required=True, help='你的名字/昵称（用于识别你的消息）')
    parser.add_argument('--target', required=True, help='女朋友的名字/昵称')
    parser.add_argument('--output', required=True, help='输出文件路径')
    parser.add_argument('--format', default='auto', help='文件格式 (auto/wechatmsg_txt/liuhen/pywxdump/plaintext)')

    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"错误：文件不存在 {args.file}", file=sys.stderr)
        sys.exit(1)

    fmt = args.format
    if fmt == 'auto':
        fmt = detect_format(args.file)
        print(f"自动检测格式：{fmt}")

    self_name = getattr(args, 'self')
    target_name = args.target

    parsers = {
        'wechatmsg_txt': parse_wechatmsg_txt,
        'liuhen': parse_liuhen_json,
        'plaintext': parse_plaintext,
    }

    parse_func = parsers.get(fmt, parse_plaintext)
    result = parse_func(args.file, self_name, target_name)

    # 输出分析结果
    os.makedirs(os.path.dirname(args.output) or '.', exist_ok=True)

    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(f"# 聊天记录分析 — {self_name} & {target_name}\n\n")
        f.write(f"来源文件：{args.file}\n")
        f.write(f"检测格式：{fmt}\n")
        f.write(f"总消息数：{result.get('total_messages', 'N/A')}\n")
        f.write(f"你的消息数：{result.get('self_messages', 'N/A')}\n")
        f.write(f"她的消息数：{result.get('target_messages', 'N/A')}\n")
        f.write(f"近 30 天消息数：{result.get('recent_messages_count', 'N/A')}\n\n")

        # 用户自己的风格分析
        self_style = result.get('self_style', {})
        f.write("---\n\n")
        f.write("# 你的说话风格分析\n\n")

        if self_style.get('top_particles'):
            f.write("## 高频语气词\n")
            for word, count in self_style['top_particles']:
                f.write(f"- {word}: {count}次\n")
            f.write("\n")

        if self_style.get('top_emojis'):
            f.write("## 高频 Emoji\n")
            for emoji, count in self_style['top_emojis']:
                f.write(f"- {emoji}: {count}次\n")
            f.write("\n")

        if self_style.get('punctuation_habits'):
            f.write("## 标点习惯\n")
            for punct, count in self_style['punctuation_habits'].items():
                f.write(f"- {punct}: {count}次\n")
            f.write("\n")

        f.write("## 消息风格\n")
        f.write(f"- 平均消息长度：{self_style.get('avg_message_length', 'N/A')} 字\n")
        f.write(f"- 风格：{'短句连发型' if self_style.get('message_style') == 'short_burst' else '长段落型'}\n\n")

        if self_style.get('top_phrases'):
            f.write("## 高频短语（可能的口头禅）\n")
            for phrase, count in self_style['top_phrases'][:10]:
                f.write(f"- {phrase}: {count}次\n")
            f.write("\n")

        # 互动分析
        interaction = result.get('interaction', {})
        f.write("---\n\n")
        f.write("# 互动模式\n\n")
        f.write(f"- 你主动发起对话次数：{interaction.get('self_initiated_conversations', 'N/A')}\n")
        f.write(f"- 她主动发起对话次数：{interaction.get('target_initiated_conversations', 'N/A')}\n")
        f.write(f"- 谁更主动：{'你' if interaction.get('who_initiates_more') == 'self' else '她'}\n\n")

        # 对话样本
        samples = result.get('conversation_samples', [])
        if samples:
            f.write("---\n\n")
            f.write("# 对话样本（含上下文）\n\n")
            for i, sample in enumerate(samples[:20], 1):
                f.write(f"### 样本 {i}\n```\n{sample}\n```\n\n")

        # 用户消息样本
        self_samples = result.get('self_sample_messages', [])
        if self_samples:
            f.write("---\n\n")
            f.write("# 你的消息样本（前80条）\n\n")
            for i, msg in enumerate(self_samples, 1):
                f.write(f"{i}. {msg}\n")

    print(f"分析完成，结果已写入 {args.output}")


if __name__ == '__main__':
    main()
