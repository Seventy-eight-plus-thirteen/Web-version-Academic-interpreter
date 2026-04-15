"""Kimi风格笔记生成模块"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from typing import List
from models.paper import Paper, Section
from llm.factory import LLMProviderFactory


class KimiStyleNoteGenerator:
    """Kimi风格笔记生成器 - 严格按照论文精读笔记指南_Kimi风格.md"""
    
    def __init__(self, llm_config):
        self.llm = LLMProviderFactory.create(llm_config)
    
    def generate(self, paper: Paper) -> str:
        """生成Kimi风格的完整Markdown笔记
        
        Args:
            paper: 论文对象
            
        Returns:
            str: Kimi风格的中文Markdown笔记
        """
        print(f"开始生成Kimi风格笔记: {paper.title}")
        
        # 构建Kimi风格prompt
        prompt = self._build_kimi_prompt(paper)
        
        try:
            messages = [
                {
                    "role": "system", 
                    "content": """你是一位专业的学术论文分析专家，擅长将英文论文转换为结构清晰、内容丰富的中文Kimi风格笔记。
                    
                    你的任务是：
                    1. 严格按照Kimi风格指南生成笔记
                    2. 使用中文撰写，保持学术严谨性
                    3. 深入分析每个章节的核心内容
                    4. 提供批判性思考和延伸讨论
                    5. 使用清晰的层级结构和丰富的格式
                    """
                },
                {"role": "user", "content": prompt}
            ]
            
            note = self.llm.chat(messages, max_tokens=8000, temperature=0.3)
            print("Kimi风格笔记生成完成")
            
            # 后处理优化
            note = self._post_process(note, paper)
            
            return note
        except Exception as e:
            print(f"Kimi风格笔记生成失败: {e}")
            return self._generate_fallback_note(paper)
    
    def _build_kimi_prompt(self, paper: Paper) -> str:
        """构建Kimi风格笔记生成prompt - 优化版"""
        
        # 收集论文内容 - 更仔细地处理
        sections_text = ""
        for i, section in enumerate(paper.sections[:10], 1):
            content = section.content or ""
            if len(content) > 3000:
                content = content[:3000] + "..."
            sections_text += f"\n\n## 章节{i}: {section.title}\n{content}"
        
        # 准备论文内容摘要
        paper_content_summary = f"""
标题: {paper.title}
作者: {', '.join(paper.authors) if paper.authors else '未知'}

【摘要】
{paper.abstract[:4000] if paper.abstract else '无摘要'}

【主要章节】
{sections_text}
"""

        prompt = f"""【角色定位】
你是一位世界级的学术论文深度分析专家，擅长将复杂的英文学术论文转化为结构清晰、内容丰富、分析深入的中文精读笔记。

【核心任务】
请基于提供的英文论文内容，生成一份高质量的Kimi风格中文精读笔记。

【输入论文内容】
{paper_content_summary}

【输出格式 - 严格遵循】
请严格按照以下Markdown结构输出：

# [论文中文标题]

## 元信息
### 基本信息
- **标题**: {paper.title}
- **作者**: {', '.join(paper.authors[:5]) if paper.authors else '未知'}
- **发表**: [根据内容推断或留空]

### 核心贡献速览
> 一句话总结这篇论文最核心的贡献

---

## Abstract深度解析
### 研究背景
**领域现状**: [用中文描述该领域的发展现状，2-3句话]
**存在问题**: [论文试图解决的核心问题，1-2句话]

### 核心创新点
1. **创新点一**: [具体创新描述]
   - 解决了什么问题: [清晰说明]
   - 技术关键: [核心技术点]

2. **创新点二**: [具体创新描述]
   - 解决了什么问题: [清晰说明]
   - 技术关键: [核心技术点]

### 关键结果
- **主要发现**: [用中文总结最关键的实验结果，包含具体数值]
- **性能提升**: [相比之前方法的提升幅度]

---

## 1. 引言精读
### 1.1 研究背景
**为什么要做这项研究**:
- [用中文解释研究动机]
- [现有方法的局限性]

### 1.2 本文贡献
**这篇论文的核心贡献**:
1. [贡献一的详细说明]
2. [贡献二的详细说明]
3. [贡献三的详细说明（如果有）]

---

## 2. 方法详解
### 2.1 整体思路
**核心思想**: [用中文简洁描述方法的整体思路]

**系统架构**:
```
[输入] → [处理步骤1] → [处理步骤2] → [输出]
```

### 2.2 关键技术
#### 技术点1: [具体技术名称]
- **原理**: [详细解释技术原理]
- **为什么有效**: [分析优势]

#### 技术点2: [具体技术名称]
- **原理**: [详细解释技术原理]
- **为什么有效**: [分析优势]

---

## 3. 实验分析
### 3.1 实验设置
**数据集**: [列出使用的数据集]
**评估指标**: [说明使用的评估方法]
**对比方法**: [列出对比的baseline]

### 3.2 主要结果
**关键发现**:
| 方法 | 数据集1 | 数据集2 | 说明 |
|------|---------|---------|------|
| Baseline | [数值] | [数值] | [说明] |
| 本文方法 | [数值] | [数值] | [说明] |

**结果分析**:
- [为什么本文方法表现更好]
- [有什么值得注意的发现]

---

## 4. 深度思考
### 4.1 方法优势
**这篇论文好在哪里**:
1. [优势一]
2. [优势二]

### 4.2 局限性
**还有什么可以改进**:
- [局限一]
- [局限二]

### 4.3 启发
**这篇论文给我们的启示**:
- [对研究的启发]
- [对实践的指导]

---

## 5. 核心术语解析
### [术语1]
**定义**: [用中文清晰解释]
**为什么重要**: [说明在论文中的作用]

### [术语2]
**定义**: [用中文清晰解释]
**为什么重要**: [说明在论文中的作用]

---

## 学习建议
### 快速理解（15分钟）
- 阅读【元信息】和【Abstract深度解析】
- 查看【主要结果】表格
- 理解【核心贡献速览】

### 深入理解（1-2小时）
- 精读【方法详解】
- 分析【实验分析】
- 思考【深度思考】部分

---

【质量要求 - 必须遵守】
✅ **语言要求**: 
   - 除了专有名词（如Transformer、BLEU、GPT）外，全部使用中文
   - 禁止大段英文原文直接复制
   - 专业、流畅的中文表达

✅ **内容要求**:
   - 每个部分都要有实质性内容，不要留空或使用占位符
   - 基于论文内容，不要编造信息
   - 分析要深入，不仅描述"是什么"，还要解释"为什么"

✅ **结构要求**:
   - 严格遵循上述Markdown结构
   - 标题层级清晰
   - 使用表格展示对比数据

✅ **避免的错误**:
   - ❌ 不要输出"[待补充]"、"[详细描述]"等占位符
   - ❌ 不要直接复制大段英文原文
   - ❌ 不要生成空的章节
   - ❌ 不要使用"要点1"、"内容2"等无意义的标题

【思维引导】
在生成笔记时，请按以下步骤思考：
1. 首先理解论文的核心贡献是什么
2. 然后分析方法的关键技术点
3. 接着解读实验结果的意义
4. 最后进行批判性思考

现在，请开始生成高质量的中文精读笔记："""
        
        return prompt
    
    def _post_process(self, note: str, paper: Paper) -> str:
        """后处理优化笔记"""
        print("开始Kimi风格笔记后处理...")
        
        # 清理和优化
        lines = note.split('\n')
        optimized_lines = []
        
        # 移除空标题和模板化内容
        skip_patterns = [
            "[详细描述]",
            "[具体实现]",
            "[在此插入",
            "[待补充]",
            "内容概述",
            "### 内容概述",
            "相关链接",
            "# Tags",
            "## 标签"
        ]
        
        for line in lines:
            stripped = line.strip()
            
            # 跳过包含跳过模式的行
            should_skip = False
            for pattern in skip_patterns:
                if pattern in stripped:
                    should_skip = True
                    break
            
            if should_skip:
                continue
            
            optimized_lines.append(line)
        
        # 重新组合
        optimized_note = '\n'.join(optimized_lines)
        
        # 确保以标题开头
        if not optimized_note.strip().startswith('#'):
            optimized_note = f"# {paper.title}\n\n{optimized_note}"
        
        # 添加Obsidian兼容的双向链接
        optimized_note = self._add_obsidian_links(optimized_note, paper)
        
        print(f"Kimi风格笔记后处理完成，最终长度: {len(optimized_note)} 字符")
        return optimized_note
    
    def _add_obsidian_links(self, note: str, paper: Paper) -> str:
        """添加Obsidian兼容的双向链接"""
        
        # 添加页脚
        footer = f"""

---

## 相关链接
- **论文PDF**: [[{paper.title}]]
- **相关研究**: [[{paper.title} - 相关研究]]
- **技术实现**: [[{paper.title} - 技术实现]]
- **实验验证**: [[{paper.title} - 实验验证]]

## 标签
#学术论文 #深度学习 #机器学习 #人工智能 #{paper.title.replace(' ', '_')}

---

> 📌 **使用建议**: 将此笔记导入Obsidian，利用双向链接功能构建知识图谱
> 
> 🔄 **更新频率**: 建议每季度回顾和更新一次
> 
> 💡 **创新空间**: 在遵循基本结构的基础上，发挥个人理解和创造力
"""
        
        return note + footer
    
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
            note += f"{section.content[:800]}\n"
        
        note += """

## 学习指南

### 快速浏览（15分钟）
- [ ] 阅读标题和摘要
- [ ] 查看图表和实验结果
- [ ] 了解主要贡献

### 深度阅读（1-2小时）
- [ ] 详细阅读Introduction和Method
- [ ] 理解核心算法和实现
- [ ] 分析实验设计和结果

### 批判思考（30分钟）
- [ ] 评估方法的优缺点
- [ ] 思考改进方向
- [ ] 联系相关研究

---

> ⚠️ **注意**: 由于技术限制，此笔记为简化版本。建议使用完整版Kimi风格笔记获取更详细的分析。
"""
        
        return note