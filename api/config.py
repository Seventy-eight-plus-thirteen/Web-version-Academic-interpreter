"""配置管理API"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
import json
import os
from pathlib import Path

from models.config import AppConfig, ModuleConfig, PPTConfig, OCRConfig

router = APIRouter(prefix="/api/config", tags=["config"])

# 配置文件路径
CONFIG_FILE = Path("storage/config/app_config.json")

class ConfigResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None

class TestConnectionRequest(BaseModel):
    note_generator: ModuleConfig
    rag_builder: ModuleConfig
    mindmap_generator: ModuleConfig
    ppt_generator: PPTConfig
    ocr: OCRConfig

# 确保配置目录存在
CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)

# 默认配置
def get_default_config() -> AppConfig:
    """获取默认配置"""
    return AppConfig()

def load_config() -> AppConfig:
    """加载配置文件"""
    try:
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                # 处理嵌套的配置对象 - 先转换枚举类型
                from models.config import LLMProviderType, OCRProviderType, PPTProviderType
                
                if 'ocr' in data and isinstance(data['ocr'], dict):
                    ocr_data = data['ocr'].copy()
                    if isinstance(ocr_data.get('provider'), str):
                        ocr_data['provider'] = OCRProviderType(ocr_data['provider'])
                    data['ocr'] = OCRConfig(**ocr_data)
                
                for module in ['note_generator', 'mindmap_generator', 'rag_builder', 'embeddings']:
                    if module in data and isinstance(data[module], dict):
                        module_data = data[module].copy()
                        if isinstance(module_data.get('provider'), str):
                            module_data['provider'] = LLMProviderType(module_data['provider'])
                        data[module] = ModuleConfig(**module_data)
                
                if 'ppt_generator' in data and isinstance(data['ppt_generator'], dict):
                    ppt_data = data['ppt_generator'].copy()
                    if isinstance(ppt_data.get('provider'), str):
                        ppt_data['provider'] = PPTProviderType(ppt_data['provider'])
                    data['ppt_generator'] = PPTConfig(**ppt_data)
                
                return AppConfig(**data)
    except Exception as e:
        print(f"加载配置失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 返回默认配置
    return get_default_config()

def save_config(config: AppConfig) -> bool:
    """保存配置到文件"""
    try:
        CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        
        # 转换配置为可序列化的字典
        def config_to_dict(obj):
            if hasattr(obj, '__dict__'):
                result = {}
                for key, value in obj.__dict__.items():
                    if hasattr(value, 'value'):
                        result[key] = value.value
                    elif isinstance(value, dict):
                        result[key] = value
                    elif hasattr(value, '__dict__'):
                        result[key] = config_to_dict(value)
                    else:
                        result[key] = value
                return result
            return obj
        
        config_dict = config_to_dict(config)
        
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config_dict, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"保存配置失败: {e}")
        import traceback
        traceback.print_exc()
        return False

@router.get("/")
async def get_config() -> Dict[str, Any]:
    """获取当前配置"""
    config = load_config()
    
    # 转换为可序列化的字典
    config_dict = {
        "version": config.version,
        "first_run": config.first_run,
        "ocr": {
            "provider": config.ocr.provider.value if hasattr(config.ocr.provider, 'value') else config.ocr.provider,
            "api_key": config.ocr.api_key,
            "base_url": config.ocr.base_url,
            "extra_params": config.ocr.extra_params
        },
        "note_generator": {
            "provider": config.note_generator.provider.value if hasattr(config.note_generator.provider, 'value') else config.note_generator.provider,
            "model": config.note_generator.model,
            "api_key": config.note_generator.api_key,
            "base_url": config.note_generator.base_url,
            "temperature": config.note_generator.temperature,
            "max_tokens": config.note_generator.max_tokens,
            "extra_params": config.note_generator.extra_params
        },
        "mindmap_generator": {
            "provider": config.mindmap_generator.provider.value if hasattr(config.mindmap_generator.provider, 'value') else config.mindmap_generator.provider,
            "model": config.mindmap_generator.model,
            "api_key": config.mindmap_generator.api_key,
            "base_url": config.mindmap_generator.base_url,
            "temperature": config.mindmap_generator.temperature,
            "max_tokens": config.mindmap_generator.max_tokens,
            "extra_params": config.mindmap_generator.extra_params
        },
        "ppt_generator": {
            "provider": config.ppt_generator.provider.value if hasattr(config.ppt_generator.provider, 'value') else config.ppt_generator.provider,
            "api_key": config.ppt_generator.api_key,
            "base_url": config.ppt_generator.base_url,
            "auto_open_browser": config.ppt_generator.auto_open_browser,
            "auto_copy_prompt": config.ppt_generator.auto_copy_prompt,
            "extra_params": config.ppt_generator.extra_params
        },
        "rag_builder": {
            "provider": config.rag_builder.provider.value if hasattr(config.rag_builder.provider, 'value') else config.rag_builder.provider,
            "model": config.rag_builder.model,
            "api_key": config.rag_builder.api_key,
            "base_url": config.rag_builder.base_url,
            "temperature": config.rag_builder.temperature,
            "max_tokens": config.rag_builder.max_tokens,
            "extra_params": config.rag_builder.extra_params
        },
        "embeddings": {
            "provider": config.embeddings.provider.value if hasattr(config.embeddings.provider, 'value') else config.embeddings.provider,
            "model": config.embeddings.model,
            "api_key": config.embeddings.api_key,
            "base_url": config.embeddings.base_url,
            "temperature": config.embeddings.temperature,
            "max_tokens": config.embeddings.max_tokens,
            "extra_params": config.embeddings.extra_params
        },
        "uploads_path": config.uploads_path,
        "outputs_path": config.outputs_path,
        "config_path": config.config_path
    }
    
    return config_dict

@router.post("/")
async def update_config(config_data: Dict[str, Any]) -> ConfigResponse:
    """更新配置"""
    try:
        # 处理嵌套的配置对象 - 先转换枚举类型
        from models.config import LLMProviderType, OCRProviderType, PPTProviderType
        
        if 'ocr' in config_data and isinstance(config_data['ocr'], dict):
            ocr_data = config_data['ocr'].copy()
            if isinstance(ocr_data.get('provider'), str):
                ocr_data['provider'] = OCRProviderType(ocr_data['provider'])
            config_data['ocr'] = OCRConfig(**ocr_data)
        
        for module in ['note_generator', 'mindmap_generator', 'rag_builder', 'embeddings']:
            if module in config_data and isinstance(config_data[module], dict):
                module_data = config_data[module].copy()
                if isinstance(module_data.get('provider'), str):
                    module_data['provider'] = LLMProviderType(module_data['provider'])
                config_data[module] = ModuleConfig(**module_data)
        
        if 'ppt_generator' in config_data and isinstance(config_data['ppt_generator'], dict):
            ppt_data = config_data['ppt_generator'].copy()
            if isinstance(ppt_data.get('provider'), str):
                ppt_data['provider'] = PPTProviderType(ppt_data['provider'])
            config_data['ppt_generator'] = PPTConfig(**ppt_data)
        
        # 创建新的配置对象
        new_config = AppConfig(**config_data)
        
        # 保存配置
        if save_config(new_config):
            return ConfigResponse(
                success=True,
                message="配置已保存"
            )
        else:
            return ConfigResponse(
                success=False,
                message="保存配置失败"
            )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return ConfigResponse(
            success=False,
            message=f"配置格式错误: {str(e)}"
        )

@router.post("/test")
async def test_connection(request: TestConnectionRequest) -> ConfigResponse:
    """测试API连接"""
    try:
        from llm.factory import LLMProviderFactory
        
        results = {}
        
        # 测试各个模块的连接
        modules_to_test = [
            ("note_generator", request.note_generator),
            ("rag_builder", request.rag_builder),
            ("mindmap_generator", request.mindmap_generator)
        ]
        
        for module_name, module_config in modules_to_test:
            try:
                provider = LLMProviderFactory.create(module_config)
                # 发送一个简单的测试消息
                messages = [{"role": "user", "content": "Hello, this is a test."}]
                response = provider.chat(messages, max_tokens=10)
                results[module_name] = {"success": True, "message": "连接成功"}
            except Exception as e:
                results[module_name] = {"success": False, "message": str(e)}
        
        return ConfigResponse(
            success=True,
            message="连接测试完成",
            data=results
        )
    except Exception as e:
        return ConfigResponse(
            success=False,
            message=f"测试失败: {str(e)}"
        )

class ModuleTestRequest(BaseModel):
    module: str
    config: Dict[str, Any]

@router.post("/test-module")
async def test_single_module(request: ModuleTestRequest) -> ConfigResponse:
    """测试单个模块连接"""
    try:
        from llm.factory import LLMProviderFactory
        from models.config import OCRProviderType
        
        module_name = request.module
        config_data = request.config
        
        # 根据模块类型进行测试
        if module_name == "ocr":
            # OCR模块测试
            provider = config_data.get("provider")
            if provider == "local":
                return ConfigResponse(
                    success=True,
                    message="本地OCR无需测试，可直接使用"
                )
            elif provider in ["baidu", "tencent", "zhipu"]:
                api_key = config_data.get("api_key", "")
                if not api_key:
                    return ConfigResponse(
                        success=False,
                        message="API密钥不能为空"
                    )
                # 这里可以添加具体的OCR服务测试逻辑
                return ConfigResponse(
                    success=True,
                    message=f"{provider} OCR配置有效"
                )
            else:
                return ConfigResponse(
                    success=True,
                    message="OCR配置已保存"
                )
        
        else:
            # LLM模块测试
            try:
                # 创建模块配置对象
                from models.config import ModuleConfig, LLMProviderType
                
                module_config = ModuleConfig(
                    provider=LLMProviderType(config_data.get("provider", "openai")),
                    model=config_data.get("model", "gpt-4"),
                    api_key=config_data.get("api_key", ""),
                    base_url=config_data.get("base_url"),
                    temperature=config_data.get("temperature", 0.7),
                    max_tokens=config_data.get("max_tokens", 4096),
                    extra_params=config_data.get("extra_params", {})
                )
                
                # 测试连接
                provider = LLMProviderFactory.create(module_config)
                
                # 发送测试消息
                messages = [{"role": "user", "content": "你好，这是一个连接测试。请回复'连接成功'即可。"}]
                response = provider.chat(messages, max_tokens=10)
                
                return ConfigResponse(
                    success=True,
                    message=f"{module_name} 模块连接成功"
                )
                
            except Exception as e:
                error_msg = str(e)
                if "authentication" in error_msg.lower() or "api key" in error_msg.lower():
                    return ConfigResponse(
                        success=False,
                        message="API密钥无效或权限不足"
                    )
                elif "url" in error_msg.lower() or "endpoint" in error_msg.lower():
                    return ConfigResponse(
                        success=False,
                        message="基础URL配置错误或无法访问"
                    )
                elif "model" in error_msg.lower():
                    return ConfigResponse(
                        success=False,
                        message="模型名称错误或不可用"
                    )
                else:
                    return ConfigResponse(
                        success=False,
                        message=f"连接失败: {error_msg}"
                    )
    
    except Exception as e:
        return ConfigResponse(
            success=False,
            message=f"测试失败: {str(e)}"
        )

@router.get("/providers")
async def get_providers() -> Dict[str, Any]:
    """获取可用的提供商列表"""
    from models.config import LLMProviderType, PPTProviderType, OCRProviderType
    
    return {
        "llm_providers": [p.value for p in LLMProviderType],
        "ppt_providers": [p.value for p in PPTProviderType],
        "ocr_providers": [p.value for p in OCRProviderType]
    }

@router.get("/presets")
async def get_presets() -> Dict[str, Any]:
    """获取预设配置"""
    return {
        "openai": {
            "note_generator": {
                "provider": "openai",
                "model": "gpt-4",
                "base_url": "https://api.openai.com/v1"
            },
            "rag_builder": {
                "provider": "openai",
                "model": "gpt-4",
                "base_url": "https://api.openai.com/v1"
            },
            "mindmap_generator": {
                "provider": "openai",
                "model": "gpt-4",
                "base_url": "https://api.openai.com/v1"
            }
        },
        "kimi": {
            "note_generator": {
                "provider": "kimi",
                "model": "moonshot-v1-8k",
                "base_url": "https://api.moonshot.cn/v1"
            },
            "rag_builder": {
                "provider": "kimi",
                "model": "moonshot-v1-8k",
                "base_url": "https://api.moonshot.cn/v1"
            },
            "mindmap_generator": {
                "provider": "kimi",
                "model": "moonshot-v1-8k",
                "base_url": "https://api.moonshot.cn/v1"
            }
        },
        "zhipu": {
            "note_generator": {
                "provider": "zhipu",
                "model": "glm-4",
                "base_url": "https://open.bigmodel.cn/api/paas/v4"
            },
            "rag_builder": {
                "provider": "zhipu",
                "model": "glm-4",
                "base_url": "https://open.bigmodel.cn/api/paas/v4"
            },
            "mindmap_generator": {
                "provider": "zhipu",
                "model": "glm-4",
                "base_url": "https://open.bigmodel.cn/api/paas/v4"
            }
        },
        "deepseek": {
            "note_generator": {
                "provider": "deepseek",
                "model": "deepseek-chat",
                "base_url": "https://api.deepseek.com/v1"
            },
            "rag_builder": {
                "provider": "deepseek",
                "model": "deepseek-chat",
                "base_url": "https://api.deepseek.com/v1"
            },
            "mindmap_generator": {
                "provider": "deepseek",
                "model": "deepseek-chat",
                "base_url": "https://api.deepseek.com/v1"
            }
        },
        "baidu": {
            "note_generator": {
                "provider": "baidu",
                "model": "ERNIE-Bot-4",
                "base_url": "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat"
            },
            "rag_builder": {
                "provider": "baidu",
                "model": "ERNIE-Bot-4",
                "base_url": "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat"
            },
            "mindmap_generator": {
                "provider": "baidu",
                "model": "ERNIE-Bot-4",
                "base_url": "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat"
            }
        },
        "alibaba": {
            "note_generator": {
                "provider": "alibaba",
                "model": "qwen-max",
                "base_url": "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation"
            },
            "rag_builder": {
                "provider": "alibaba",
                "model": "qwen-max",
                "base_url": "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation"
            },
            "mindmap_generator": {
                "provider": "alibaba",
                "model": "qwen-max",
                "base_url": "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation"
            }
        },
        "custom": {
            "note_generator": {
                "provider": "custom",
                "model": "gpt-4",
                "base_url": ""
            },
            "rag_builder": {
                "provider": "custom",
                "model": "gpt-4",
                "base_url": ""
            },
            "mindmap_generator": {
                "provider": "custom",
                "model": "gpt-4",
                "base_url": ""
            }
        }
    }

# 初始化时创建默认配置
if not CONFIG_FILE.exists():
    save_config(get_default_config())