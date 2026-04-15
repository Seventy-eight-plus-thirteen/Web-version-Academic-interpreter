#!/usr/bin/env python3
"""增强版思维导图生成器 - 融合 ModelScope Markmap 功能"""

import sys
from pathlib import Path
import json
import subprocess
import tempfile
import base64
from typing import Dict, Optional

from models.paper import Paper
from llm.factory import LLMProviderFactory
from utils.helpers import sanitize_filename


class EnhancedMindMapGenerator:
    """增强版思维导图生成器 - 融合 ModelScope Markmap 功能"""
    
    def __init__(self, llm_config=None):
        """初始化增强版思维导图生成器
        
        Args:
            llm_config: LLM配置对象
        """
        print(f"[DEBUG] EnhancedMindMapGenerator 初始化, llm_config={llm_config}")
        self.llm = None
        if llm_config:
            try:
                self.llm = LLMProviderFactory.create(llm_config)
                print(f"[DEBUG] LLM 创建成功: {self.llm}")
            except Exception as e:
                print(f"[DEBUG] LLM 创建失败: {e}")
                self.llm = None
        
        # 检查是否安装了必要的依赖
        self._check_dependencies()
    
    def _check_dependencies(self):
        """检查必要的依赖"""
        try:
            # 检查 markmap 相关依赖
            import markmap
            print("[DEBUG] markmap 库已安装")
        except ImportError:
            print("[DEBUG] markmap 库未安装，将使用基于CDN的实现")
    
    def generate(self, paper: Paper, note: str = None, use_markmap: bool = True, 
                 export_formats: list = None) -> Dict:
        """生成思维导图并支持多种格式导出
        
        Args:
            paper: 论文对象
            note: 论文笔记（可选）
            use_markmap: 是否使用markmap格式
            export_formats: 导出格式列表，支持 ['png', 'jpg', 'svg', 'html']
            
        Returns:
            Dict: 包含生成结果的字典
        """
        print(f"[DEBUG] EnhancedMindMapGenerator.generate called, use_markmap={use_markmap}")
        
        if not export_formats:
            export_formats = ['html']
        
        results = {
            'success': False,
            'formats': {},
            'message': ''
        }
        
        # 1. 优化笔记内容
        if self.llm and note:
            print("[DEBUG] 使用LLM优化笔记内容...")
            optimized_note = self._optimize_note_for_mindmap(note, paper.title)
        else:
            print(f"[DEBUG] 跳过LLM优化, llm={self.llm is not None}, note={note is not None}")
            optimized_note = note or paper.abstract or paper.title
        
        # 2. 清理笔记内容
        cleaned_note = self._clean_markdown_for_markmap(optimized_note)
        
        # 3. 生成思维导图
        if use_markmap:
            print(f"开始生成Markmap思维导图: {paper.title}")
            
            # 生成HTML格式
            if 'html' in export_formats:
                html_output = self._generate_markmap_html(cleaned_note, paper.title)
                results['formats']['html'] = html_output
            
            # 生成其他格式
            if any(fmt in export_formats for fmt in ['png', 'jpg', 'svg']):
                export_results = self._export_mindmap(cleaned_note, paper.title, 
                                                   export_formats)
                results['formats'].update(export_results)
        else:
            print(f"开始生成Pretext思维导图: {paper.title}")
            # 保留原有的Pretext格式支持
            from core.mindmap_generator import MindMapGeneratorV2
            pretext_generator = MindMapGeneratorV2(self.llm)
            pretext_output = pretext_generator.generate(paper, optimized_note, 
                                                     use_markmap=False)
            results['formats']['html'] = pretext_output
        
        results['success'] = True
        results['message'] = f"思维导图生成成功，支持格式: {list(results['formats'].keys())}"
        
        return results
    
    def _optimize_note_for_mindmap(self, note: str, title: str) -> str:
        """使用LLM优化笔记内容，使其更适合思维导图展示
        
        Args:
            note: 原始笔记内容
            title: 论文标题
            
        Returns:
            str: 优化后的Markdown内容
        """
        print("使用LLM优化笔记内容用于思维导图...")
        
        prompt = f"""请将以下学术论文笔记转换为适合思维导图展示的Markdown格式。

要求：
1. 保持原有的层级结构（# ## ###）
2. 精简每个要点的内容，保留核心信息
3. 使用简洁的关键词和短句
4. 确保逻辑清晰，层次分明
5. 不要添加新的内容，只优化现有内容的呈现方式
6. 总字数控制在2000字以内

原始笔记：
{note[:3000]}

请直接输出优化后的Markdown内容，不需要任何解释。"""

        try:
            messages = [{"role": "user", "content": prompt}]
            optimized = self.llm.chat(messages, max_tokens=2000, temperature=0.3)
            print("笔记优化完成")
            return optimized
        except Exception as e:
            print(f"笔记优化失败，使用原始内容: {e}")
            return note
    
    def _clean_markdown_for_markmap(self, note: str) -> str:
        """清理Markdown内容，使其适合markmap显示
        
        Args:
            note: 原始笔记内容
            
        Returns:
            str: 清理后的Markdown
        """
        if not note:
            return "# 暂无内容\n\n- 等待生成笔记..."
        
        lines = note.split('\n')
        cleaned_lines = []
        
        for line in lines:
            stripped = line.strip()
            
            # 跳过空行但保留一个
            if not stripped:
                if cleaned_lines and cleaned_lines[-1] != '':
                    cleaned_lines.append('')
                continue
            
            # 跳过Obsidian链接
            if stripped.startswith('- [[') or stripped.startswith('[[#'):
                continue
            
            # 跳过标签行
            if stripped.startswith('## 标签') or stripped.startswith('# Tags'):
                continue
            
            # 跳过相关链接行
            if stripped.startswith('## 相关链接') or stripped.startswith('# Links'):
                continue
            
            # 跳过模板化内容
            skip_patterns = [
                "由于缺少具体论文内容",
                "[详细描述]",
                "[具体实现]",
                "[对论文的贡献]",
                "[在此插入",
                "[待补充]",
            ]
            should_skip = False
            for pattern in skip_patterns:
                if pattern in stripped:
                    should_skip = True
                    break
            if should_skip:
                continue
            
            cleaned_lines.append(line)
        
        # 移除末尾的空行
        while cleaned_lines and cleaned_lines[-1] == '':
            cleaned_lines.pop()
        
        result = '\n'.join(cleaned_lines)
        
        # 确保内容以标题开头
        if not result.strip().startswith('#'):
            result = "# 论文笔记\n\n" + result
        
        return result
    
    def _generate_markmap_html(self, note: str, title: str) -> str:
        """使用markmap生成思维导图HTML
        
        Args:
            note: Markdown格式的笔记内容
            title: 论文标题
            
        Returns:
            str: HTML文件路径
        """
        safe_title = sanitize_filename(title[:50])
        
        output_dir = Path("outputs/mindmaps")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_file = output_dir / f"{safe_title}_enhanced_markmap.html"
        print(f"[DEBUG] 生成增强版markmap文件: {output_file}")
        
        # 生成增强版HTML，融合ModelScope Markmap的功能
        # 先处理note内容，确保正确的转义
        escaped_note = note.replace('\\', '\\\\').replace('\n', '\\n').replace("'", "\\'")
        
        # 使用三重引号构建HTML内容
        html_content = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Enhanced Markmap - ''' + title + '''</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Microsoft YaHei', 'Noto Sans SC', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        
        #header {
            background: rgba(255, 255, 255, 0.95);
            padding: 15px 25px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        #header h1 {
            margin: 0;
            font-size: 1.3em;
            color: #2c3e50;
        }
        
        #header p {
            margin: 5px 0 0 0;
            font-size: 0.85em;
            color: #7f8c8d;
        }
        
        #header .actions {
            display: flex;
            gap: 10px;
        }
        
        #header .actions button {
            padding: 8px 16px;
            border: none;
            border-radius: 6px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            font-size: 12px;
            cursor: pointer;
            transition: all 0.2s ease;
        }
        
        #header .actions button:hover {
            transform: scale(1.05);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        }
        
        #markmap-container {
            width: 100%;
            height: calc(100vh - 80px);
            background: white;
            position: relative;
            overflow: hidden;
        }
        
        #markmap-content {
            width: 100%;
            height: 100%;
            transform-origin: center center;
            transition: transform 0.3s ease;
        }
        
        #markmap-content svg {
            width: 100%;
            height: 100%;
        }
        
        #zoom-controls {
            position: absolute;
            bottom: 20px;
            right: 20px;
            background: rgba(255, 255, 255, 0.95);
            padding: 10px;
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            display: flex;
            flex-direction: column;
            gap: 8px;
            z-index: 1000;
        }
        
        #zoom-controls button {
            width: 40px;
            height: 40px;
            border: none;
            border-radius: 6px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            font-size: 18px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.2s ease;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        #zoom-controls button:hover {
            transform: scale(1.1);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        }
        
        #zoom-controls button:active {
            transform: scale(0.95);
        }
        
        #zoom-level {
            text-align: center;
            font-size: 12px;
            color: #666;
            font-weight: 500;
            padding: 5px 0;
        }
        
        #fit-screen-btn {
            width: auto !important;
            padding: 8px 12px !important;
            font-size: 12px !important;
            white-space: nowrap;
        }
        
        #export-panel {
            position: absolute;
            top: 100px;
            right: 20px;
            background: rgba(255, 255, 255, 0.95);
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            display: none;
            flex-direction: column;
            gap: 10px;
            z-index: 1001;
        }
        
        #export-panel h3 {
            margin: 0 0 10px 0;
            color: #2c3e50;
            font-size: 14px;
        }
        
        #export-panel button {
            padding: 8px 16px;
            border: none;
            border-radius: 6px;
            background: #f0f0f0;
            color: #333;
            font-size: 12px;
            cursor: pointer;
            transition: all 0.2s ease;
        }
        
        #export-panel button:hover {
            background: #e0e0e0;
        }
        
        #export-panel button.primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        
        #export-panel button.primary:hover {
            background: linear-gradient(135deg, #5a6fd8 0%, #65418f 100%);
        }
        
        .tooltip {
            position: absolute;
            background: rgba(0, 0, 0, 0.8);
            color: white;
            padding: 8px 12px;
            border-radius: 4px;
            font-size: 12px;
            pointer-events: none;
            z-index: 1002;
            display: none;
        }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/katex@0.16.10/dist/katex.min.js"></script>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.10/dist/katex.min.css">
    <script src="https://cdn.jsdelivr.net/npm/markmap-lib@0.16.2/dist/browser/index.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/markmap-view@0.15.4/dist/browser/index.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/canvg@4.0.1/dist/browser/canvg.min.js"></script>
</head>
<body>
    <div id="header">
        <div>
            <h1>🧠 Enhanced Markmap 思维导图</h1>
            <p>''' + title + '''</p>
        </div>
        <div class="actions">
            <button onclick="showExportPanel()" title="导出">📤 导出</button>
            <button onclick="copyMarkdown()" title="复制Markdown">📋 复制</button>
            <button onclick="openMarkmapRepl()" title="打开Markmap REPL">🔗 REPL</button>
        </div>
    </div>
    
    <div id="markmap-container">
        <div id="markmap-content">
        </div>
        
        <div id="zoom-controls">
            <button onclick="zoomIn()" title="放大">+</button>
            <div id="zoom-level">100%</div>
            <button onclick="zoomOut()" title="缩小">−</button>
            <button id="fit-screen-btn" onclick="fitToScreen()" title="适应屏幕">适应</button>
            <button onclick="resetZoom()" title="重置">⟲</button>
        </div>
        
        <div id="export-panel">
            <h3>导出格式</h3>
            <button onclick="exportAs('png')">PNG 图片</button>
            <button onclick="exportAs('jpg')">JPG 图片</button>
            <button onclick="exportAs('svg')">SVG 矢量图</button>
            <button onclick="exportAs('html')">HTML 文件</button>
            <button onclick="closeExportPanel()" class="primary">关闭</button>
        </div>
        
        <div class="tooltip" id="tooltip"></div>
    </div>
    
    <script>
        let currentZoom = 1;
        const minZoom = 0.3;
        const maxZoom = 3;
        const zoomStep = 0.2;
        
        // 原始Markdown内容
        const originalMarkdown = '"' + escaped_note + '"';
        
        // 初始化KaTeX支持
        function renderMathInElement(element) {
            if (!element) return;
            
            // 查找所有包含数学公式的元素
            const mathElements = element.querySelectorAll('text');
            mathElements.forEach(textElement => {
                const text = textElement.textContent;
                
                // 匹配LaTeX公式：$...$ 或 $$...$$
                const inlineMathRegex = /\\$(.*?)\\$/g;
                const displayMathRegex = /\\$\\$(.*?)\\$\\$/g;
                
                // 处理行内公式
                let hasMath = false;
                let processedText = text;
                
                // 先处理块级公式
                processedText = processedText.replace(displayMathRegex, (match, formula) => {
                    hasMath = true;
                    const containerId = 'math-' + Math.random().toString(36).substr(2, 9);
                    return '<span id="' + containerId + '"></span>';
                });
                
                // 再处理行内公式
                processedText = processedText.replace(inlineMathRegex, (match, formula) => {
                    hasMath = true;
                    const containerId = 'math-' + Math.random().toString(36).substr(2, 9);
                    return '<span id="' + containerId + '"></span>';
                });
                
                if (hasMath) {
                    textElement.innerHTML = processedText;
                    
                    // 渲染所有公式
                    mathElements.forEach(el => {
                        el.querySelectorAll('span[id^="math-"]').forEach(span => {
                            try {
                                // 从原始文本中提取公式
                                const originalText = text;
                                const spanId = span.id;
                                
                                // 查找对应的公式
                                let formula = '';
                                let match;
                                
                                // 先查找块级公式
                                const displayMatch = displayMathRegex.exec(originalText);
                                if (displayMatch) {
                                    formula = displayMatch[1];
                                } else {
                                    // 再查找行内公式
                                    const inlineMatch = inlineMathRegex.exec(originalText);
                                    if (inlineMatch) {
                                        formula = inlineMatch[1];
                                    }
                                }
                                
                                if (formula) {
                                    katex.render(formula, span, {
                                        throwOnError: false,
                                        displayMode: formula.includes('\\begin') || formula.includes('\\end')
                                    });
                                }
                            } catch (e) {
                                console.error('KaTeX渲染失败:', e);
                            }
                        });
                    });
                }
            });
        }
        
        function updateZoom() {
            const markmapContent = document.getElementById('markmap-content');
            markmapContent.style.transform = "scale(" + currentZoom + ")";
            document.getElementById('zoom-level').textContent = Math.round(currentZoom * 100) + '%';
        }
        
        function zoomIn() {
            if (currentZoom < maxZoom) {
                currentZoom += zoomStep;
                updateZoom();
            }
        }
        
        function zoomOut() {
            if (currentZoom > minZoom) {
                currentZoom -= zoomStep;
                updateZoom();
            }
        }
        
        function resetZoom() {
            currentZoom = 1;
            updateZoom();
        }
        
        function fitToScreen() {
            // 计算适合的缩放比例
            const container = document.getElementById('markmap-container');
            const content = document.getElementById('markmap-content');
            const svg = content.querySelector('svg');
            
            if (svg) {
                const containerWidth = container.clientWidth - 100; // 留边距
                const containerHeight = container.clientHeight - 100;
                const svgWidth = svg.clientWidth || svg.getBoundingClientRect().width;
                const svgHeight = svg.clientHeight || svg.getBoundingClientRect().height;
                
                if (svgWidth > 0 && svgHeight > 0) {
                    const scaleX = containerWidth / svgWidth;
                    const scaleY = containerHeight / svgHeight;
                    currentZoom = Math.min(scaleX, scaleY, 1); // 不超过100%
                    currentZoom = Math.max(currentZoom, minZoom);
                    updateZoom();
                }
            }
        }
        
        // 鼠标滚轮缩放
        document.getElementById('markmap-container').addEventListener('wheel', function(e) {
            if (e.ctrlKey || e.metaKey) {
                e.preventDefault();
                if (e.deltaY < 0) {
                    zoomIn();
                } else {
                    zoomOut();
                }
            }
        });
        
        // 键盘快捷键
        document.addEventListener('keydown', function(e) {
            if (e.ctrlKey || e.metaKey) {
                switch(e.key) {
                    case '=':
                    case '+':
                        e.preventDefault();
                        zoomIn();
                        break;
                    case '-':
                        e.preventDefault();
                        zoomOut();
                        break;
                    case '0':
                        e.preventDefault();
                        resetZoom();
                        break;
                }
            }
        });
        
        // 导出功能
        function showExportPanel() {
            document.getElementById('export-panel').style.display = 'flex';
        }
        
        function closeExportPanel() {
            document.getElementById('export-panel').style.display = 'none';
        }
        
        function exportAs(format) {
            const container = document.getElementById('markmap-container');
            const content = document.getElementById('markmap-content');
            const svg = content.querySelector('svg');
            
            if (format === 'svg' && svg) {
                // 导出SVG
                const svgData = new XMLSerializer().serializeToString(svg);
                const blob = new Blob([svgData], {type: 'image/svg+xml;charset=utf-8'});
                const url = URL.createObjectURL(blob);
                const link = document.createElement('a');
                link.href = url;
                link.download = "''' + safe_title + '''_mindmap.svg";
                link.click();
                URL.revokeObjectURL(url);
            } else if (format === 'png' || format === 'jpg') {
                // 导出PNG/JPG
                html2canvas(container, {
                    scale: 2,
                    useCORS: true,
                    logging: false
                }).then(canvas => {
                    const link = document.createElement('a');
                    link.download = "''' + safe_title + '''_mindmap." + format;
                    link.href = canvas.toDataURL('image/' + format);
                    link.click();
                });
            } else if (format === 'html') {
                // 导出HTML
                const htmlContent = document.documentElement.outerHTML;
                const blob = new Blob([htmlContent], {type: 'text/html;charset=utf-8'});
                const url = URL.createObjectURL(blob);
                const link = document.createElement('a');
                link.href = url;
                link.download = "''' + safe_title + '''_mindmap.html";
                link.click();
                URL.revokeObjectURL(url);
            }
            
            showTooltip('已导出为 ' + format.toUpperCase() + ' 格式');
        }
        
        // 复制Markdown
        function copyMarkdown() {
            navigator.clipboard.writeText(originalMarkdown)
                .then(() => {
                    showTooltip('Markdown内容已复制到剪贴板');
                })
                .catch(err => {
                    console.error('复制失败:', err);
                    showTooltip('复制失败，请手动复制');
                });
        }
        
        // 打开Markmap REPL
        function openMarkmapRepl() {
            // 编码Markdown内容
            const encodedMarkdown = encodeURIComponent(originalMarkdown);
            const url = 'https://markmap.js.org/repl#' + encodedMarkdown;
            window.open(url, '_blank');
            showTooltip('已打开Markmap REPL');
        }
        
        // 显示提示
        function showTooltip(message) {
            const tooltip = document.getElementById('tooltip');
            tooltip.textContent = message;
            tooltip.style.display = 'block';
            tooltip.style.left = '50%';
            tooltip.style.top = '50%';
            tooltip.style.transform = 'translate(-50%, -50%)';
            
            setTimeout(() => {
                tooltip.style.display = 'none';
            }, 2000);
        }
        
        // 手动初始化markmap，确保数学公式支持
        window.addEventListener('load', function() {
            console.log('Enhanced Markmap loaded successfully');
            
            // 创建markmap
            const { Transformer } = markmap;
            const { Markmap } = markmap;
            
            // 转换Markdown为markmap数据
            const transformer = new Transformer();
            const data = transformer.transform(originalMarkdown);
            
            // 创建SVG容器
            const container = document.getElementById('markmap-content');
            container.innerHTML = '<svg id="mindmap-svg"></svg>';
            const svg = document.getElementById('mindmap-svg');
            
            // 初始化markmap
            const mm = Markmap.create(svg, null, data);
            
            // 延迟渲染数学公式，等待markmap渲染完成
            setTimeout(() => {
                renderMathInElement(svg);
                fitToScreen();
            }, 500);
            
            // 监听markmap更新，重新渲染公式
            const observer = new MutationObserver(() => {
                setTimeout(() => {
                    renderMathInElement(svg);
                }, 100);
            });
            
            observer.observe(svg, {
                childList: true,
                subtree: true
            });
        });
    </script>
</body>
</html>
'''

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return str(output_file)
    
    def _export_mindmap(self, note: str, title: str, export_formats: list) -> Dict:
        """导出思维导图为多种格式
        
        Args:
            note: Markdown内容
            title: 论文标题
            export_formats: 导出格式列表
            
        Returns:
            Dict: 导出结果
        """
        results = {}
        safe_title = sanitize_filename(title[:50])
        output_dir = Path("outputs/mindmaps")
        
        # 生成HTML文件作为基础
        html_file = self._generate_markmap_html(note, title)
        
        # 这里可以添加更多导出格式的支持
        # 例如使用Selenium或其他工具进行截图
        
        return results
    
    def generate_from_file(self, note_file: str, title: str = None) -> Dict:
        """从文件生成思维导图
        
        Args:
            note_file: 笔记文件路径
            title: 论文标题（可选）
            
        Returns:
            Dict: 生成结果
        """
        try:
            # 读取笔记文件
            with open(note_file, 'r', encoding='utf-8') as f:
                note = f.read()
            
            # 如果没有提供标题，从文件名提取
            if not title:
                title = Path(note_file).stem.replace('_notes', '')
            
            # 创建虚拟论文对象
            from models.paper import Paper
            paper = Paper(
                title=title,
                authors=[],
                abstract="",
                sections=[]
            )
            
            # 生成思维导图
            return self.generate(paper, note)
            
        except Exception as e:
            print(f"从文件生成思维导图失败: {e}")
            return {
                'success': False,
                'message': f"生成失败: {str(e)}"
            }
