#!/bin/bash
# Paper-to-PPT 服务器启动脚本
# 功能：
# 1. 释放端口8001
# 2. 启动服务器
# 3. 显示服务器状态
# 4. 提供访问地址

# 定义颜色
GREEN="\033[0;32m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
NC="\033[0m" # No Color

echo -e "${GREEN}🚀 Paper-to-PPT 服务器启动脚本${NC}"
echo -e "${GREEN}================================${NC}"

# 1. 释放端口 8001
echo -e "${YELLOW}🔧 释放端口 8001...${NC}"
lsof -ti :8001 | xargs kill -9 2>/dev/null

# 验证端口是否已释放
if lsof -ti :8001 > /dev/null; then
    echo -e "${RED}❌ 端口释放失败${NC}"
    exit 1
else
    echo -e "${GREEN}✅ 端口已成功释放${NC}"
fi

# 2. 检查前端构建
if [ ! -d "static" ] || [ -z "$(ls -A static)" ]; then
    echo -e "${YELLOW}🔧 前端未构建，正在构建...${NC}"
    if [ -d "frontend" ]; then
        cd frontend && npm run build && cp -r dist/* ../static/ && cd ..
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✅ 前端构建成功${NC}"
        else
            echo -e "${RED}❌ 前端构建失败${NC}"
        fi
    else
        echo -e "${YELLOW}⚠️  前端目录不存在，跳过构建${NC}"
    fi
else
    echo -e "${GREEN}✅ 前端已构建${NC}"
fi

# 3. 启动服务器
echo -e "${YELLOW}🚀 启动服务器...${NC}"

# 启动服务器并将输出重定向到日志文件
python3 main.py > server.log 2>&1 &
SERVER_PID=$!

echo -e "${GREEN}✅ 服务器已启动（PID: ${SERVER_PID}）${NC}"

# 4. 等待服务器启动
echo -e "${YELLOW}⏳ 等待服务器启动...${NC}"
sleep 3

# 5. 检查服务器状态
echo -e "${YELLOW}🔍 检查服务器状态...${NC}"
if curl -s -L -o /dev/null -w "%{http_code}" http://localhost:8001/api/config | grep -q "200"; then
    echo -e "${GREEN}✅ 服务器状态正常${NC}"
else
    echo -e "${RED}❌ 服务器启动失败${NC}"
    echo -e "${YELLOW}📋 查看日志: tail -f server.log${NC}"
fi

# 6. 显示访问地址
echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}🌐 访问地址:${NC}"
echo -e "${YELLOW}📱 前端页面: ${GREEN}http://localhost:8001${NC}"
echo -e "${YELLOW}📊 RAG问答: ${GREEN}http://localhost:8001/rag${NC}"
echo -e "${YELLOW}🔄 处理页面: ${GREEN}http://localhost:8001/process${NC}"
echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}🎉 服务器启动完成！${NC}"
echo -e "${YELLOW}💡 提示: ${NC}使用 Ctrl+C 停止脚本，服务器将在后台继续运行"

# 7. 监控服务器状态
echo -e "${YELLOW}📋 服务器日志: ${GREEN}tail -f server.log${NC}"
echo -e "${YELLOW}💡 停止服务器: ${GREEN}lsof -ti :8001 | xargs kill -9${NC}"
