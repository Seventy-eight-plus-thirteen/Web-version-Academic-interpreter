"""Markmap模板渲染类"""
from pathlib import Path


class MarkmapTemplate:
    """Markmap思维导图模板渲染器"""
    
    def __init__(self):
        self.template_path = Path(__file__).parent / "markmap_template.html"
    
    def render(self, title: str, content: str) -> str:
        """渲染Markmap模板
        
        Args:
            title: 思维导图标题
            content: Markdown内容
            
        Returns:
            str: 渲染后的HTML内容
        """
        template = self._load_template()
        return template.format(title=title, content=content)
    
    def _load_template(self) -> str:
        """加载模板文件"""
        template_path = Path(__file__).parent / "markmap_template.html"
        if template_path.exists():
            return template_path.read_text(encoding='utf-8')
        else:
            return self._get_default_template()
    
    def _get_default_template(self) -> str:
        """获取默认模板"""
        return '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Markmap - {title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Microsoft YaHei', 'Noto Sans SC', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        
        #header {{
            background: rgba(255, 255, 255, 0.95);
            padding: 15px 25px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        #header h1 {{
            margin: 0;
            font-size: 1.3em;
            color: #2c3e50;
        }}
        
        #header p {{
            margin: 5px 0 0 0;
            font-size: 0.85em;
            color: #7f8c8d;
        }}
        
        #markmap-container {{
            width: 100%;
            height: calc(100vh - 80px);
            background: white;
            position: relative;
            overflow: hidden;
        }}
        
        .markmap {{
            width: 100%;
            height: 100%;
            transform-origin: center center;
            transition: transform 0.3s ease;
        }}
        
        .markmap svg {{
            width: 100%;
            height: 100%;
        }}
        
        #zoom-controls {{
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
        }}
        
        #zoom-controls button {{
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
        }}
        
        #zoom-controls button:hover {{
            transform: scale(1.1);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        }}
        
        #zoom-controls button:active {{
            transform: scale(0.95);
        }}
        
        #zoom-level {{
            text-align: center;
            font-size: 12px;
            color: #666;
            font-weight: 500;
            padding: 5px 0;
        }}
        
        #fit-screen-btn {{
            width: auto !important;
            padding: 8px 12px !important;
            font-size: 12px !important;
            white-space: nowrap;
        }}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/markmap-autoloader@0.17.2"></script>
</head>
<body>
    <div id="header">
        <h1>🧠 Markmap 思维导图</h1>
        <p>{title}</p>
    </div>
    
    <div id="markmap-container">
        <div class="markmap" id="markmap-content">
{content}
        </div>
        
        <div id="zoom-controls">
            <button onclick="zoomIn()" title="放大">+</button>
            <div id="zoom-level">100%</div>
            <button onclick="zoomOut()" title="缩小">−</button>
            <button id="fit-screen-btn" onclick="fitToScreen()" title="适应屏幕">适应</button>
            <button onclick="resetZoom()" title="重置">⟲</button>
        </div>
    </div>
    
    <script>
        let currentZoom = 1;
        const minZoom = 0.3;
        const maxZoom = 3;
        const zoomStep = 0.2;
        
        function updateZoom() {{
            const markmapContent = document.getElementById('markmap-content');
            markmapContent.style.transform = `scale(${currentZoom})`;
            document.getElementById('zoom-level').textContent = Math.round(currentZoom * 100) + '%';
        }}
        
        function zoomIn() {{
            if (currentZoom < maxZoom) {{
                currentZoom += zoomStep;
                updateZoom();
            }}
        }}
        
        function zoomOut() {{
            if (currentZoom > minZoom) {{
                currentZoom -= zoomStep;
                updateZoom();
            }}
        }}
        
        function resetZoom() {{
            currentZoom = 1;
            updateZoom();
        }}
        
        function fitToScreen() {{
            const container = document.getElementById('markmap-container');
            const content = document.getElementById('markmap-content');
            const svg = content.querySelector('svg');
            
            if (svg) {{
                const containerWidth = container.clientWidth - 100;
                const containerHeight = container.clientHeight - 100;
                const svgWidth = svg.clientWidth || svg.getBoundingClientRect().width;
                const svgHeight = svg.clientHeight || svg.getBoundingClientRect().height;
                
                if (svgWidth > 0 && svgHeight > 0) {{
                    const scaleX = containerWidth / svgWidth;
                    const scaleY = containerHeight / svgHeight;
                    currentZoom = Math.min(scaleX, scaleY, 1);
                    currentZoom = Math.max(currentZoom, minZoom);
                    updateZoom();
                }}
            }}
        }}
        
        document.getElementById('markmap-container').addEventListener('wheel', function(e) {{
            if (e.ctrlKey || e.metaKey) {{
                e.preventDefault();
                if (e.deltaY < 0) {{
                    zoomIn();
                }} else {{
                    zoomOut();
                }}
            }}
        }});
        
        document.addEventListener('keydown', function(e) {{
            if (e.ctrlKey || e.metaKey) {{
                switch(e.key) {{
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
                }}
            }}
        }});
        
        window.addEventListener('load', function() {{
            console.log('Markmap loaded successfully');
            setTimeout(fitToScreen, 500);
        }});
    </script>
</body>
</html>''