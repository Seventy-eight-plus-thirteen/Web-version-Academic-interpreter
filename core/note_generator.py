"""笔记生成模块（优化版中文Wiki风格）"""
from typing import List
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.paper import Paper, Section
from llm.factory import LLMProviderFactory


class NoteGenerator:
    """笔记生成器 - 优化版中文Wiki风格"""
    
    def __init__(self, llm_config):
        self.llm = LLMProviderFactory.create(llm_config)
    
    def generate(self, paper: Paper) -> str:
        """生成优化版中文Wiki风格的完整Markdown笔记
        
        Args:
            paper: 论文对象
            
        Returns:
            str: 优化后的中文Markdown笔记
        """
        print(f"开始生成优化版中文笔记: {paper.title}")
        
        # 构建优化prompt
        prompt = self._build_optimization_prompt(paper)
        
        try:
            messages = [
                {"role": "system", "content": "你是一位专业的学术论文分析专家，擅长将英文论文转换为结构清晰、内容丰富的中文Wiki笔记。"},
                {"role": "user", "content": prompt}
            ]
            
            note = self.llm.chat(messages, max_tokens=6000, temperature=0.3)
            print("笔记生成完成")
            
            # 后处理优化
            note = self._post_optimize(note)
            
            return note
        except Exception as e:
            print(f"笔记生成失败: {e}")
            import traceback
            traceback.print_exc()
            return self._generate_fallback_note(paper)
    
    def _build_optimization_prompt(self, paper: Paper) -> str:
        """构建笔记优化prompt - 改进版"""
        
        # 收集论文内容
        sections_text = ""
        for i, section in enumerate(paper.sections[:10], 1):
            content = section.content or ""
            if len(content) > 2500:
                content = content[:2500] + "..."
            sections_text += f"\n\n## 章节{i}: {section.title}\n{content}"
        
        prompt = f"""【角色】
你是一位专业的学术论文翻译和整理专家，擅长将英文论文转化为结构清晰、内容准确的中文学习笔记。

【任务】
请将以下英文论文内容整理成一份高质量的中文学习笔记。

【论文信息】
**标题**: {paper.title}
**作者**: {', '.join(paper.authors[:5]) if paper.authors else '未知'}
**摘要**: {paper.abstract[:3000] if paper.abstract else '无摘要'}

【论文章节】
{sections_text}

【输出格式】
请严格按照以下结构输出中文笔记：

# [论文中文标题]

## 论文概览
### 基本信息
- **原文标题**: {paper.title}
- **作者**: {', '.join(paper.authors[:5]) if paper.authors else '未知'}
- **发表**: [根据内容推断或留空]

### 一句话总结
> 用1-2句话总结这篇论文的核心内容和贡献

---

## 核心内容
### 研究背景
**为什么要做这项研究？**
- [用中文解释研究动机和背景]
- [现有方法存在什么问题]

### 主要贡献
**这篇论文解决了什么问题？**
1. [贡献一的详细说明]
2. [贡献二的详细说明]
3. [贡献三的详细说明（如果有）]

### 关键方法
**核心技术点是什么？**
- [方法一：详细解释]
- [方法二：详细解释]

### 主要结果
**取得了什么效果？**
- [关键发现一：包含具体数值]
- [关键发现二：包含具体数值]

---

## 章节详解
### 1. 引言
[用中文整理引言部分的核心内容]

### 2. 方法
[用中文详细描述方法部分]

### 3. 实验
[用中文总结实验设计和主要结果]

### 4. 结论
[用中文总结论文的结论]

---

## 学习要点
### 关键术语
| 术语 | 中文解释 |
|------|----------|
| [术语1] | [清晰解释] |
| [术语2] | [清晰解释] |

### 启发与思考
- [这篇论文给我们的启示]
- [可以改进的方向]

---

【质量要求】
✅ **语言**: 
   - 除了专有名词（如Transformer、BLEU）外，全部使用中文
   - 专业、准确、流畅的中文表达
   - 不要直接复制大段英文原文

✅ **内容**:
   - 基于论文内容，不要编造信息
   - 每个部分都要有实质性内容
   - 不要使用"[待补充]"、"[详细描述]"等占位符
   - 解释要清晰，让读者能理解

✅ **结构**:
   - 严格遵循上述Markdown结构
   - 标题层级清晰
   - 使用表格整理术语

❌ **避免的错误**:
   - 不要输出大段英文原文
   - 不要留空的章节
   - 不要使用无意义的占位符
   - 不要过于简略，要有足够的细节

【思维引导】
1. 先通读论文，理解核心思想
2. 提取关键信息（背景、方法、结果、贡献）
3. 用中文重新组织和表达
4. 确保内容准确、易懂

现在，请开始生成中文笔记："""
        
        return prompt
    
    def _post_optimize(self, note: str) -> str:
        """笔记后处理优化 - 只删除真正空的章节"""
        print("开始笔记后处理优化...")
        
        lines = note.split('\n')
        optimized_lines = []
        
        # 跟踪状态
        seen_sections = set()
        current_section_buffer = []
        current_section_content = []
        
        skip_patterns = [
            "[详细描述]",
            "[具体实现]",
            "[在此插入",
            "[待补充]",
            "[公式将在此处插入",
            "[图表将在此处插入",
            "[关键数据将在此处插入",
            "[局限性将在此处插入",
            "内容概述",
            "### 内容概述",
        ]
        
        i = 0
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            
            # 跳过包含跳过模式的行
            should_skip = False
            for pattern in skip_patterns:
                if pattern in stripped:
                    should_skip = True
                    break
            
            if should_skip:
                i += 1
                continue
            
            # 检测章节标题（只检测一级和二级标题）
            is_section_header = (stripped.startswith('# ') or stripped.startswith('## ')) and not stripped.startswith('## 标签')
            
            if is_section_header:
                # 处理之前的章节
                if current_section_buffer:
                    # 检查是否为空章节（没有任何非空内容）
                    has_any_content = any(
                        l.strip() and not l.strip().startswith('- [[')
                        for l in current_section_content
                    )
                    
                    if has_any_content:
                        # 有内容，保留章节
                        section_key = current_section_buffer[0].strip().lower().replace('#', '').strip()[:30]
                        if section_key not in seen_sections:
                            seen_sections.add(section_key)
                            optimized_lines.extend(current_section_buffer)
                            optimized_lines.extend(current_section_content)
                    else:
                        # 真正空的章节，删除
                        print(f"  删除空章节: {current_section_buffer[0].strip()[:50]}")
                
                current_section_buffer = [line]
                current_section_content = []
                i += 1
                continue
            
            # 收集内容
            if current_section_buffer:
                current_section_content.append(line)
            else:
                optimized_lines.append(line)
            
            i += 1
        
        # 处理最后一个章节
        if current_section_buffer:
            has_any_content = any(
                l.strip() and not l.strip().startswith('- [[')
                for l in current_section_content
            )
            
            if has_any_content:
                optimized_lines.extend(current_section_buffer)
                optimized_lines.extend(current_section_content)
            else:
                print(f"  删除空章节: {current_section_buffer[0].strip()[:50]}")
        
        # 最终清理
        optimized_note = '\n'.join(optimized_lines)
        
        # 删除多余的空行
        while '\n\n\n' in optimized_note:
            optimized_note = optimized_note.replace('\n\n\n', '\n\n')
        
        # 删除文档末尾的空内容
        lines = optimized_note.split('\n')
        while lines and (not lines[-1].strip() or lines[-1].strip().startswith('#') or lines[-1].strip().startswith('- [[')):
            lines.pop()
        
        optimized_note = '\n'.join(lines)
        
        print(f"后处理完成，原始行数: {len(note.split(chr(10)))}, 优化后行数: {len(optimized_note.split(chr(10)))}")
        return optimized_note
    
    def _generate_fallback_note(self, paper: Paper) -> str:
        """生成备用笔记（当LLM失败时使用）"""
        note = f"# {paper.title}\n\n"
        note += "## 论文基本信息\n\n"
        note += f"- **标题**: {paper.title}\n"
        if paper.authors:
            note += f"- **作者**: {', '.join(paper.authors)}\n"
        if paper.abstract:
            note += f"\n## 摘要\n\n{paper.abstract}\n"
        
        note += "\n## 主要内容\n\n"
        for section in paper.sections:
            note += f"\n### {section.title}\n\n"
            note += f"{section.content[:500]}\n"
        
        return note
