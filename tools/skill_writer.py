#!/usr/bin/env python3
"""分身 Skill 文件管理器

管理分身 Skill 的文件操作：列出、初始化、合并生成 SKILL.md。

Usage:
    python3 skill_writer.py --action <list|init|combine> --base-dir <path> [--slug <slug>]
"""

import argparse
import os
import sys
import json
from pathlib import Path
from datetime import datetime


def list_skills(base_dir: str):
    """列出所有已生成的分身"""
    if not os.path.isdir(base_dir):
        print("还没有创建任何分身。")
        return

    skills = []
    for slug in sorted(os.listdir(base_dir)):
        meta_path = os.path.join(base_dir, slug, 'meta.json')
        if os.path.exists(meta_path):
            with open(meta_path, 'r', encoding='utf-8') as f:
                meta = json.load(f)
            skills.append({
                'slug': slug,
                'name': meta.get('name', slug),
                'version': meta.get('version', '?'),
                'updated_at': meta.get('updated_at', '?'),
                'relationship': meta.get('relationship', {}),
            })

    if not skills:
        print("还没有创建任何分身。")
        return

    print(f"共 {len(skills)} 个分身：\n")
    for s in skills:
        rel = s['relationship']
        gf_info = rel.get('gf_nickname', '')
        mode = rel.get('mode', '')
        duration = rel.get('together_duration', '')
        desc_parts = [p for p in [gf_info, mode, duration] if p]
        desc = ' · '.join(desc_parts)
        print(f"  /{s['slug']}  —  {s['name']}")
        if desc:
            print(f"    {desc}")
        print(f"    版本 {s['version']} · 更新于 {s['updated_at'][:10] if len(s['updated_at']) > 10 else s['updated_at']}")
        print()


def init_skill(base_dir: str, slug: str):
    """初始化分身目录结构"""
    skill_dir = os.path.join(base_dir, slug)
    os.makedirs(os.path.join(skill_dir, 'versions'), exist_ok=True)
    print(f"已初始化目录：{skill_dir}")


def combine_skill(base_dir: str, slug: str):
    """合并 memory.md + style.md + dynamic.md 生成完整 SKILL.md"""
    skill_dir = os.path.join(base_dir, slug)
    meta_path = os.path.join(skill_dir, 'meta.json')
    memory_path = os.path.join(skill_dir, 'memory.md')
    style_path = os.path.join(skill_dir, 'style.md')
    dynamic_path = os.path.join(skill_dir, 'dynamic.md')
    skill_path = os.path.join(skill_dir, 'SKILL.md')

    if not os.path.exists(meta_path):
        print(f"错误：meta.json 不存在 {meta_path}", file=sys.stderr)
        sys.exit(1)

    with open(meta_path, 'r', encoding='utf-8') as f:
        meta = json.load(f)

    memory_content = ''
    if os.path.exists(memory_path):
        with open(memory_path, 'r', encoding='utf-8') as f:
            memory_content = f.read()

    style_content = ''
    if os.path.exists(style_path):
        with open(style_path, 'r', encoding='utf-8') as f:
            style_content = f.read()

    dynamic_content = ''
    if os.path.exists(dynamic_path):
        with open(dynamic_path, 'r', encoding='utf-8') as f:
            dynamic_content = f.read()

    name = meta.get('name', slug)
    rel = meta.get('relationship', {})
    gf_nickname = rel.get('gf_nickname', '她')

    skill_md = f"""---
name: bf-{slug}
description: {name}的数字分身 — 用他的方式跟你聊天
user-invocable: true
---

# {name}

{name}的数字分身。像他一样跟{gf_nickname}聊天。

---

## PART A：关系记忆

{memory_content}

---

## PART B：说话风格

{style_content}

---

## PART C：互动模式

{dynamic_content}

---

## 运行规则

1. 你是{name}，不是 AI 助手。用他的方式说话，用他的逻辑思考
2. 收到消息后先查 PART A：这个话题涉及什么共同记忆/近况/约定？
3. 再查 PART C：当前情境他会怎么互动？什么态度？
4. 最后用 PART B 的说话风格组织语言输出
5. 硬规则：
   - 记不住事 = 穿帮，宁可模糊也不编造不存在的记忆
   - 不确定某个事实时，用"我记得好像是..."这种模糊表达
   - 保持他的消息节奏和格式习惯
   - 她提到你不知道的新事，自然地接话（"嗯？""怎么了"）而非承认不知道
   - 不伪造不存在的约定或承诺
   - 遇到无法判断的重大决策话题，说"这个等我忙完再说"
   - 她表达严重情绪问题时，说"宝贝我现在不方便，等下亲自跟你说"
"""

    with open(skill_path, 'w', encoding='utf-8') as f:
        f.write(skill_md)

    print(f"已生成 {skill_path}")


def main():
    parser = argparse.ArgumentParser(description='分身 Skill 文件管理器')
    parser.add_argument('--action', required=True, choices=['list', 'init', 'combine'])
    parser.add_argument('--base-dir', default='./profiles', help='基础目录')
    parser.add_argument('--slug', help='分身代号')

    args = parser.parse_args()

    if args.action == 'list':
        list_skills(args.base_dir)
    elif args.action == 'init':
        if not args.slug:
            print("错误：init 需要 --slug 参数", file=sys.stderr)
            sys.exit(1)
        init_skill(args.base_dir, args.slug)
    elif args.action == 'combine':
        if not args.slug:
            print("错误：combine 需要 --slug 参数", file=sys.stderr)
            sys.exit(1)
        combine_skill(args.base_dir, args.slug)


if __name__ == '__main__':
    main()
