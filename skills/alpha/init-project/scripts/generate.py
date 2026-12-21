#!/usr/bin/env python3
"""
Project Init Generator - 生成脚本

用于生成 AI 项目指令文件：
- AGENTS.md（跨平台通用项目指令 - Single Source of Truth）
- CLAUDE.md（Claude Code 特定适配 - 通过 @./AGENTS.md 引用）
- README.md（项目介绍与使用方法 - 可选）
- CHANGELOG.md（项目变更记录 - 强制性）
并在完整初始化时补齐标准项目目录：
- docs/
- docs/plans/

支持语言检测、模板变量替换、自定义配置和自动项目分析。

注意：版本号以 config.yaml:skill_info.version 为准
"""

import os
import sys
import platform
import subprocess
import re
import importlib.util
import json
import shlex
import shutil
import stat
import tempfile
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional


class _UnicodeSafeTextStream:
    """Retry only Unicode encoding failures; propagate every other write error."""

    def __init__(self, stream):
        self._stream = stream

    def write(self, text):
        try:
            return self._stream.write(text)
        except UnicodeEncodeError:
            encoding = getattr(self._stream, "encoding", None) or "ascii"
            escaped = text.encode(encoding, errors="backslashreplace").decode(encoding)
            return self._stream.write(escaped)

    def writelines(self, lines):
        for line in lines:
            self.write(line)

    def __getattr__(self, name):
        return getattr(self._stream, name)


def _configure_console_streams() -> None:
    """Keep the host encoding while preventing decorative Unicode from aborting the CLI."""

    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream is None or isinstance(stream, _UnicodeSafeTextStream):
            continue

        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(errors="backslashreplace")
                continue
            except (AttributeError, TypeError, ValueError):
                pass

        setattr(sys, stream_name, _UnicodeSafeTextStream(stream))


_configure_console_streams()

try:
    import yaml
except ImportError:
    yaml = None


class ProjectAnalyzer:
    """项目结构分析器"""

    # 项目类型识别规则
    PROJECT_PATTERNS = {
        "python": {
            "indicators": ["pyproject.toml", "requirements.txt", "setup.py", "setup.cfg", "__init__.py"],
            "default_dirs": ["src/", "tests/", "docs/", "notebooks/", "scripts/"],
            "name": "Python 项目"
        },
        "web": {
            "indicators": ["package.json", "yarn.lock", "pnpm-lock.yaml", "webpack.config.js"],
            "default_dirs": ["src/", "public/", "tests/", "docs/", "config/"],
            "name": "Web 项目"
        },
        "rust": {
            "indicators": ["Cargo.toml", "Cargo.lock"],
            "default_dirs": ["src/", "tests/", "benches/", "examples/"],
            "name": "Rust 项目"
        },
        "go": {
            "indicators": ["go.mod", "go.sum"],
            "default_dirs": ["cmd/", "pkg/", "internal/", "api/"],
            "name": "Go 项目"
        },
        "java": {
            "indicators": ["pom.xml", "build.gradle", "build.gradle.kts"],
            "default_dirs": ["src/main/", "src/test/", "docs/"],
            "name": "Java 项目"
        },
        "data-science": {
            "indicators": ["*.ipynb", "*.R", "requirements.txt", "environment.yml"],
            "default_dirs": ["data/", "notebooks/", "src/", "models/", "reports/"],
            "name": "数据科学项目"
        },
        "docs": {
            "indicators": ["docs/", "_docs/", "mkdocs.yml", "docusaurus.config.js"],
            "default_dirs": ["docs/", "assets/", "static/"],
            "name": "文档项目"
        },
    }

    @classmethod
    def analyze_project(cls, root_dir: Path) -> Dict:
        """
        分析项目目录结构，推断项目类型和用途

        Args:
            root_dir: 项目根目录

        Returns:
            包含项目信息的字典
        """
        result = {
            "name": None,
            "type": "通用",
            "description": None,
            "directory_tree": None,
            "detected_dirs": [],
        }

        # 1. 尝试从 README 获取项目名称和描述
        readme_files = ["README.md", "README.txt", "README.rst", "readme.md"]
        for readme_name in readme_files:
            readme_path = root_dir / readme_name
            if readme_path.exists():
                name, desc = cls._parse_readme(readme_path)
                if name:
                    result["name"] = name
                if desc:
                    result["description"] = desc
                break

        # 2. 从目录名推断项目名称
        if not result["name"]:
            result["name"] = cls._sanitize_name(root_dir.name)

        # 3. 检测项目类型
        project_type, type_info = cls._detect_project_type(root_dir)
        result["type"] = project_type
        result["type_info"] = type_info

        # 4. 生成目录树
        result["directory_tree"] = cls._generate_tree(root_dir, max_depth=2)

        return result

    @classmethod
    def _parse_readme(cls, readme_path: Path) -> Tuple[Optional[str], Optional[str]]:
        """
        解析 README 文件，提取项目名称和描述

        Returns:
            (项目名称, 项目描述)
        """
        try:
            with open(readme_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 提取标题（# 标题）
            title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            name = title_match.group(1).strip() if title_match else None

            # 提取第一段作为描述
            paragraphs = re.split(r'\n\n+', content)
            desc = None
            for para in paragraphs:
                # 跳过标题
                if para.startswith('#'):
                    continue
                # 获取第一个非空段落
                clean_para = para.strip()
                if clean_para and len(clean_para) > 10:
                    desc = clean_para[:200]  # 限制长度
                    break

            return name, desc
        except Exception:
            return None, None

    @classmethod
    def _detect_project_type(cls, root_dir: Path) -> Tuple[str, Dict]:
        """
        检测项目类型

        Returns:
            (类型键名, 类型信息字典)
        """
        all_files = []
        all_dirs = []

        # 收集所有文件和目录
        for item in root_dir.iterdir():
            if item.is_file() and not item.name.startswith('.'):
                all_files.append(item.name)
            elif item.is_dir() and not item.name.startswith('.'):
                all_dirs.append(item.name)

        # 检查每种项目类型
        for type_key, type_info in cls.PROJECT_PATTERNS.items():
            for indicator in type_info["indicators"]:
                # 检查文件（支持通配符）
                if '*' in indicator:
                    pattern = indicator.replace('*', '.*')
                    if any(re.match(pattern, f) for f in all_files):
                        return type_key, type_info
                # 检查精确文件名
                elif indicator in all_files:
                    return type_key, type_info
                # 检查目录
                elif indicator.endswith('/') and indicator[:-1] in all_dirs:
                    return type_key, type_info

        # 默认返回通用类型
        return "generic", {
            "name": "通用项目",
            "default_dirs": ["src/", "docs/", "tests/"]
        }

    @classmethod
    def _generate_tree(cls, root_dir: Path, max_depth: int = 2) -> str:
        """
        生成目录树字符串

        Args:
            root_dir: 根目录
            max_depth: 最大深度

        Returns:
            目录树字符串
        """
        lines = []
        ignore = {'.git', '.DS_Store', '__pycache__', 'node_modules', '.venv', 'venv', '.env', 'dist', 'build'}

        def _add_tree(path: Path, prefix: str, depth: int):
            if depth > max_depth:
                return

            try:
                items = sorted(path.iterdir(), key=lambda x: (not x.is_dir(), x.name))
            except PermissionError:
                return

            # 过滤忽略项
            items = [i for i in items if i.name not in ignore and not i.name.startswith('.')]

            for i, item in enumerate(items):
                is_last = i == len(items) - 1
                connector = "└── " if is_last else "├── "
                lines.append(f"{prefix}{connector}{item.name}")

                if item.is_dir() and depth < max_depth:
                    extension = "    " if is_last else "│   "
                    _add_tree(item, prefix + extension, depth + 1)

        lines.append(root_dir.name + "/")
        _add_tree(root_dir, "", 0)

        return "\n".join(lines)

    @classmethod
    def _sanitize_name(cls, name: str) -> str:
        """清理项目名称"""
        # 移除特殊字符，替换空格和连字符
        clean = re.sub(r'[^\w\s-]', '', name)
        clean = re.sub(r'[-\s]+', '-', clean)
        return clean.strip("-")


class ProjectInitGenerator:
    """项目初始化文档生成器"""

    DEFAULT_BAC_CONFIG = {
        "enabled_by_default": True,
        "default_bac_file": "docs/contribution.bac",
        "install_spec": "git+https://github.com/huangwb8/bensz-auto-contribution.git",
        "min_python_version": "3.10",
        "project_url": "https://github.com/huangwb8/bensz-auto-contribution",
        "input_capture_enabled_by_default": True,
        "input_capture_mode": "auto",
        "native_hosts": ["codex", "claude-code"],
        "private_bac_file": ".bac-private/contribution.bac",
        "run_capture_smoke_test": True,
    }

    def __init__(self, config_path: str = None):
        """
        初始化生成器

        Args:
            config_path: 配置文件路径（默认使用项目内 config.yaml）
        """
        # 获取脚本所在目录
        script_dir = Path(__file__).resolve().parents[1]
        self.config_path = config_path or script_dir / "config.yaml"
        self.template_dir = script_dir / "templates"

        # 加载配置（支持优雅降级）
        self.config = self._load_config()

    def _load_config(self) -> dict:
        """
        加载配置文件，支持优雅降级

        Returns:
            配置字典
        """
        # 默认配置（当配置文件不存在或损坏时使用）
        default_config = {
            'language_mapping': {'default': '简体中文'},
            'language_detection_commands': {
                'darwin': ['locale | grep LANG'],
                'linux': ['echo $LANG'],
                'windows': ['echo $LANG']
            },
        }

        try:
            if not self.config_path.exists():
                print(f"⚠️  配置文件 {self.config_path} 不存在，使用默认配置")
                return default_config
            if yaml is None:
                print("⚠️  未安装 PyYAML，使用默认配置")
                return default_config

            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f) or {}

            # 合并默认配置（确保关键字段存在）
            for key, value in default_config.items():
                if key not in config:
                    config[key] = value

            return config
        except getattr(yaml, "YAMLError", Exception) as e:
            print(f"⚠️  配置文件格式错误: {e}，使用默认配置")
            return default_config
        except Exception as e:
            print(f"⚠️  加载配置失败: {e}，使用默认配置")
            return default_config

    @staticmethod
    def validate_output_dir(output_dir: Path) -> Tuple[bool, Optional[str]]:
        """
        验证输出目录是否安全

        安全边界：
        - 只允许在当前工作目录（或其子目录）内操作
        - 禁止修改父目录或其它项目目录
        - 禁止修改系统敏感目录

        Args:
            output_dir: 输出目录路径

        Returns:
            (是否安全, 错误信息)
        """
        # 解析绝对路径
        resolved = output_dir.resolve()
        current_dir = Path.cwd().resolve()

        # 1. 检查是否在当前工作目录内（最重要的安全检查）
        try:
            # 如果 resolved 是 current_dir 的子目录或就是 current_dir 本身，则安全
            resolved.relative_to(current_dir)
        except ValueError:
            # 如果抛出 ValueError，说明 resolved 不在 current_dir 内
            return False, (
                f"🚫 安全警告：禁止在当前工作目录之外创建文件\n"
                f"   当前工作目录: {current_dir}\n"
                f"   尝试访问目录: {resolved}\n"
                f"   本技能仅允许在当前项目目录内操作，以防止意外修改其它项目或系统文件"
            )

        # 2. 检查是否为系统敏感目录（额外的安全层）
        sensitive_dirs = {
            "/", "/etc", "/root", "/home", "/usr", "/bin", "/sbin",
            "/var", "/sys", "/proc", "/dev", "/lib", "/lib64", "/opt"
        }

        resolved_str = str(resolved)
        for sensitive in sensitive_dirs:
            if resolved_str == sensitive:
                return False, f"🚫 安全警告：禁止在系统目录 '{sensitive}' 中创建文件"

        # 3. 检查目录是否存在
        if not output_dir.exists():
            return False, f"错误: 目录 {output_dir} 不存在"

        # 4. 检查是否为有效目录
        if not output_dir.is_dir():
            return False, f"错误: {output_dir} 不是有效目录"

        return True, None

    def detect_language(self) -> str:
        """
        检测操作系统默认语言

        Returns:
            语言描述（如：简体中文、English）
        """
        system = platform.system().lower()
        lang_code = None

        # 根据系统选择检测命令
        commands = self.config.get('language_detection_commands', {}).get(system, [])
        if not commands:
            commands = ["echo $LANG"]

        for cmd in commands:
            try:
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0 and result.stdout.strip():
                    # 提取语言代码
                    output = result.stdout.strip()
                    if "=" in output:
                        lang_code = output.split("=")[1].split(".")[0]
                    else:
                        lang_code = output.split()[0].split(".")[0]
                    break
            except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
                continue

        # 映射到对话语言
        mapping = self.config.get('language_mapping', {})
        return mapping.get(lang_code, mapping.get('default', '简体中文'))

    def load_template(self, template_name: str) -> str:
        """
        加载模板文件

        Args:
            template_name: 模板文件名（如 AGENTS.md.template）

        Returns:
            模板内容
        """
        template_path = self.template_dir / template_name
        with open(template_path, 'r', encoding='utf-8') as f:
            return f.read()

    def replace_placeholders(self, template: str, variables: dict) -> str:
        """
        替换模板中的占位符

        Args:
            template: 模板内容
            variables: 变量字典

        Returns:
            替换后的内容
        """
        result = template
        for key, value in variables.items():
            placeholder = "{" + key + "}"
            result = result.replace(placeholder, value or f"[待填写: {key}]")

        # 检查是否有未替换的占位符（排除代码块中的占位符）
        # 使用简单的启发式方法：检查非代码块区域的占位符
        remaining = re.findall(r'\{([^}\s]+)\}', result)
        # 过滤掉常见的代码模式（如 {key}、{value} 等在代码示例中）
        code_patterns = {'key', 'value', 'year', 'month', 'day', 'hour', 'minute', 'version', '时间戳'}
        real_remaining = [p for p in remaining if p not in code_patterns and not p.startswith('项目')]
        if real_remaining:
            print(f"⚠️  以下占位符可能未被替换: {set(real_remaining)}")

        return result

    def generate_agents_md(self, variables: dict) -> str:
        """
        生成 AGENTS.md 内容

        Args:
            variables: 模板变量字典

        Returns:
            AGENTS.md 内容
        """
        template = self.load_template("AGENTS.md.template")
        return self.replace_placeholders(template, variables)

    def generate_claude_md(self, variables: dict) -> str:
        """
        生成 CLAUDE.md 内容

        Args:
            variables: 模板变量字典

        Returns:
            CLAUDE.md 内容
        """
        template = self.load_template("CLAUDE.md.template")
        return self.replace_placeholders(template, variables)

    def generate_readme_md(self, variables: dict) -> str:
        """
        生成 README.md 内容

        Args:
            variables: 模板变量字典

        Returns:
            README.md 内容
        """
        template = self.load_template("README.md.template")
        return self.replace_placeholders(template, variables)

    def generate_changelog_md(self, variables: dict) -> str:
        """
        生成 CHANGELOG.md 内容

        Args:
            variables: 模板变量字典

        Returns:
            CHANGELOG.md 内容
        """
        template = self.load_template("CHANGELOG.md.template")
        return self.replace_placeholders(template, variables)

    def ensure_project_structure(self, output_dir: Path) -> List[Path]:
        """
        确保项目具备标准 docs 目录结构。

        会创建：
        - docs/
        - docs/plans/

        如果目录已存在，则静默跳过。
        """
        docs_dir = output_dir / "docs"
        plans_dir = docs_dir / "plans"
        created_dirs = []

        for directory in [docs_dir, plans_dir]:
            if directory.exists():
                if not directory.is_dir():
                    raise ValueError(f"{directory} 已存在但不是目录，无法初始化标准项目结构")
                continue

            directory.mkdir(parents=True, exist_ok=True)
            created_dirs.append(directory)

        return created_dirs

    def ensure_docs_structure(self, output_dir: Path) -> List[Path]:
        """向后兼容的别名；同时初始化标准项目目录。"""
        return self.ensure_project_structure(output_dir)

    def get_bac_config(self) -> dict:
        """读取 BAC 贡献记录配置。"""
        config = dict(self.DEFAULT_BAC_CONFIG)
        config.update(self.config.get("bac_contribution", {}) or {})
        return config

    @staticmethod
    def _parse_version(version: str) -> Tuple[int, ...]:
        parts = []
        for item in version.split("."):
            try:
                parts.append(int(item))
            except ValueError:
                break
        return tuple(parts) or (0,)

    @staticmethod
    def _is_bac_importable() -> bool:
        return importlib.util.find_spec("bac") is not None

    def ensure_bac_dependency(self) -> bool:
        """确保当前 Python 环境可调用 bac 包。"""
        bac_config = self.get_bac_config()
        min_version = self._parse_version(str(bac_config.get("min_python_version", "3.10")))

        if sys.version_info[: len(min_version)] < min_version:
            print(
                "❌ BAC 贡献记录需要 Python "
                f"{bac_config.get('min_python_version', '3.10')}+；当前为 "
                f"{platform.python_version()}。如需跳过，请使用 --disable-bac。"
            )
            return False

        if self._is_bac_importable():
            print("✅ 已检测到 bac 包")
            return True

        install_spec = str(bac_config.get("install_spec", self.DEFAULT_BAC_CONFIG["install_spec"]))
        print("📦 未检测到 bac 包，正在安装强制依赖：")
        print(f"   {sys.executable} -m pip install {install_spec}")

        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", install_spec],
                text=True,
                timeout=300,
            )
        except (subprocess.TimeoutExpired, FileNotFoundError) as e:
            print(f"❌ bac 包安装失败：{e}")
            print("   如项目决定暂不启用贡献记录，可使用 --disable-bac 显式关闭。")
            return False

        if result.returncode != 0:
            print("❌ bac 包安装失败")
            print("   如项目决定暂不启用贡献记录，可使用 --disable-bac 显式关闭。")
            return False

        importlib.invalidate_caches()
        if not self._is_bac_importable():
            print("❌ bac 包安装后仍不可导入")
            return False

        print("✅ bac 包已安装")
        return True

    @staticmethod
    def resolve_bac_file(output_dir: Path, bac_file: str) -> Optional[Path]:
        """解析并验证 BAC 文件路径，防止写出项目目录。"""
        candidate = Path(bac_file)
        if not candidate.is_absolute():
            candidate = output_dir / candidate

        resolved = candidate.resolve()
        try:
            resolved.relative_to(output_dir.resolve())
        except ValueError:
            print("🚫 安全警告：BAC 贡献记录文件必须位于目标项目目录内")
            print(f"   目标项目目录: {output_dir.resolve()}")
            print(f"   尝试写入位置: {resolved}")
            return None

        return resolved

    @staticmethod
    def _bac_command() -> List[str]:
        """返回当前环境可复用的 BAC 入口。"""
        if shutil.which("bac"):
            return ["bac"]
        return [sys.executable, "-m", "bac"]

    @staticmethod
    def _capture_mode(config: dict, requested: Optional[str], enabled: bool, disable: bool = False) -> str:
        """解析输入捕获模式，BAC 关闭时强制返回 off。"""
        if not enabled or disable:
            return "off"
        mode = requested or config.get("input_capture_mode", "auto")
        if mode not in {"auto", "manual", "off"}:
            raise ValueError("BAC 输入捕获模式必须是 auto、manual 或 off")
        if mode == "auto" and not config.get("input_capture_enabled_by_default", True) and requested is None:
            return "manual"
        return mode

    @staticmethod
    def _native_hook_path(output_dir: Path, host: str) -> Path:
        paths = {
            "codex": output_dir / ".codex" / "hooks.json",
            "claude-code": output_dir / ".claude" / "settings.json",
        }
        if host not in paths:
            raise ValueError(f"不支持自动配置的原生宿主：{host}")
        return paths[host]

    def _hook_command(self, output_dir: Path, bac_file: str, host: str) -> str:
        """构造项目级 hook 命令，所有路径均限定为项目内相对路径。"""
        bac_path = self.resolve_bac_file(output_dir, bac_file)
        if bac_path is None:
            raise ValueError("BAC 文件路径越出项目目录")
        relative_bac = bac_path.relative_to(output_dir.resolve()).as_posix()
        command = [*self._bac_command(), "--root", ".", "--bac-file", relative_bac,
                   "input", "hook", "--host", host]
        return " ".join(shlex.quote(part) for part in command)

    @staticmethod
    def _write_json_atomic(path: Path, payload: dict) -> None:
        """在同目录临时文件中写 JSON，再原子替换，保留已有权限。"""
        path.parent.mkdir(parents=True, exist_ok=True)
        mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else None
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.",
                suffix=".tmp", delete=False
            ) as handle:
                temporary = Path(handle.name)
                json.dump(payload, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            if mode is not None:
                os.chmod(temporary, mode)
            os.replace(temporary, path)
        finally:
            if temporary and temporary.exists():
                temporary.unlink()

    def merge_native_hook(self, output_dir: Path, host: str, bac_file: str) -> dict:
        """安全、幂等地追加一个 UserPromptSubmit BAC hook。"""
        path = self._native_hook_path(output_dir, host)
        command = self._hook_command(output_dir, bac_file, host)
        if path.exists():
            try:
                with path.open("r", encoding="utf-8") as handle:
                    config = json.load(handle)
            except (OSError, json.JSONDecodeError) as exc:
                raise ValueError(f"宿主配置无法解析，未修改 {path.relative_to(output_dir)}：{exc}") from exc
            if not isinstance(config, dict):
                raise ValueError(f"宿主配置必须是 JSON 对象，未修改 {path.relative_to(output_dir)}")
        else:
            config = {}

        hooks = config.setdefault("hooks", {})
        if not isinstance(hooks, dict):
            raise ValueError(f"宿主配置的 hooks 必须是对象，未修改 {path.relative_to(output_dir)}")
        prompts = hooks.setdefault("UserPromptSubmit", [])
        if not isinstance(prompts, list):
            raise ValueError(f"宿主配置的 UserPromptSubmit 必须是数组，未修改 {path.relative_to(output_dir)}")

        for entry in prompts:
            if not isinstance(entry, dict):
                raise ValueError(f"宿主配置的 UserPromptSubmit 含无效条目，未修改 {path.relative_to(output_dir)}")
            for hook in entry.get("hooks", []) if isinstance(entry.get("hooks", []), list) else []:
                if isinstance(hook, dict) and hook.get("type") == "command":
                    existing = str(hook.get("command", ""))
                    if existing == command or (
                        "input" in existing and "hook" in existing
                        and f"--host {host}" in existing
                        and f"--bac-file {shlex.quote(Path(bac_file).as_posix())}" in existing
                    ):
                        return {"path": path, "status": "already_configured", "command": existing}

        prompts.append({"hooks": [{"type": "command", "command": command, "timeout": 15}]})
        self._write_json_atomic(path, config)
        return {"path": path, "status": "configured", "command": command}

    def run_capture_smoke_test(self, output_dir: Path, bac_file: str) -> dict:
        """在临时项目中验证原文保存、幂等重试与账本校验。"""
        message = "init-project BAC capture smoke test\n第二行"
        try:
            with tempfile.TemporaryDirectory(prefix="init-project-bac-smoke-") as temporary:
                root = Path(temporary)
                relative_bac = "docs/contribution.bac"
                prompt_file = root / "prompt.txt"
                prompt_file.write_bytes(message.encode("utf-8"))
                init = subprocess.run(
                    [*self._bac_command(), "--root", str(root), "--bac-file", relative_bac, "init", "--mode", "local", "--json"],
                    text=True, capture_output=True, timeout=60,
                )
                if init.returncode != 0:
                    return {"status": "failed", "reason": "bac_init_failed"}
                record_args = [
                    *self._bac_command(), "--root", str(root), "--bac-file", relative_bac,
                    "input", "record", "--host", "init-project", "--session-id", "smoke",
                    "--message-index", "1", "--message-file", str(prompt_file), "--json",
                ]
                first = subprocess.run(record_args, text=True, capture_output=True, timeout=60)
                if first.returncode != 0:
                    return {"status": "failed", "reason": "input_record_failed"}
                receipt = json.loads(first.stdout)
                if receipt.get("recorded_full_text") is not True or not receipt.get("input_event_hash"):
                    return {"status": "failed", "reason": "recorded_full_text_missing"}
                retry = subprocess.run(record_args, text=True, capture_output=True, timeout=60)
                if retry.returncode != 0:
                    return {"status": "failed", "reason": "input_retry_failed"}
                retry_receipt = json.loads(retry.stdout)
                if retry_receipt.get("status") != "skipped" or retry_receipt.get("input_event_hash") != receipt["input_event_hash"]:
                    return {"status": "failed", "reason": "retry_not_idempotent"}
                verify = subprocess.run(
                    [*self._bac_command(), "--root", str(root), "--bac-file", relative_bac, "verify", "--json"],
                    text=True, capture_output=True, timeout=60,
                )
                if verify.returncode != 0:
                    return {"status": "failed", "reason": "bac_verify_failed"}
        except (OSError, subprocess.SubprocessError, json.JSONDecodeError, ValueError) as exc:
            return {"status": "failed", "reason": type(exc).__name__}
        return {"status": "passed", "recorded_full_text": True, "retry": "idempotent"}

    def configure_input_capture(self, output_dir: Path, bac_file: str, mode: str) -> dict:
        """配置原生 hook，并执行本地 doctor/smoke test。"""
        if mode == "off":
            return {"mode": mode, "status": "disabled", "hosts": [], "smoke_test": "skipped", "doctor": "local"}
        config = self.get_bac_config()
        private_bac_file = config.get("private_bac_file")
        if private_bac_file:
            if self.resolve_bac_file(output_dir, str(private_bac_file)) is None:
                return {
                    "mode": mode,
                    "status": "failed",
                    "hosts": [],
                    "smoke_test": "skipped",
                    "doctor": "local",
                    "error": "private_bac_file must remain inside the project",
                }
        configured_hosts = config.get("native_hosts", ["codex", "claude-code"])
        if not isinstance(configured_hosts, list):
            raise ValueError("bac_contribution.native_hosts 必须是数组")
        hosts = []
        if mode == "auto":
            for host in configured_hosts:
                path = self._native_hook_path(output_dir, str(host))
                if path.exists():
                    try:
                        with path.open("r", encoding="utf-8") as handle:
                            existing = json.load(handle)
                        if not isinstance(existing, dict) or (
                            "hooks" in existing and not isinstance(existing.get("hooks"), dict)
                        ):
                            raise ValueError("hooks 必须是对象")
                    except (OSError, json.JSONDecodeError, ValueError) as exc:
                        return {
                            "mode": mode,
                            "status": "failed",
                            "hosts": [{"id": str(host), "status": "failed", "reason": str(exc)}],
                            "smoke_test": "skipped",
                            "doctor": "local",
                        }
            smoke_test = "skipped"
            if config.get("run_capture_smoke_test", True):
                smoke_test = self.run_capture_smoke_test(output_dir, bac_file)["status"]
            if smoke_test == "failed":
                return {"mode": mode, "status": "failed", "hosts": [], "smoke_test": smoke_test, "doctor": "local"}
            for host in configured_hosts:
                try:
                    result = self.merge_native_hook(output_dir, str(host), bac_file)
                    hosts.append({
                        "id": str(host),
                        "status": "configured" if result["status"] == "already_configured" else result["status"],
                        "path": str(result["path"].relative_to(output_dir)),
                    })
                except (OSError, ValueError) as exc:
                    hosts.append({"id": str(host), "status": "failed", "reason": str(exc)})
        else:
            hosts = [{"id": str(host), "status": "manual_required"} for host in configured_hosts]

        failed = any(item["status"] == "failed" for item in hosts)
        if mode != "auto":
            smoke_test = "skipped"
        status = "failed" if failed or smoke_test == "failed" else ("capture_ready" if mode == "auto" else "manual_required")
        return {"mode": mode, "status": status, "hosts": hosts, "smoke_test": smoke_test, "doctor": "local"}

    def validate_native_hook_files(self, output_dir: Path, mode: str) -> Optional[str]:
        """在写入账本或文档前检查已有原生 hook JSON。"""
        private_bac_file = self.get_bac_config().get("private_bac_file")
        if private_bac_file and self.resolve_bac_file(output_dir, str(private_bac_file)) is None:
            return "private_bac_file 必须位于项目目录内"
        if mode != "auto":
            return None
        for host in self.get_bac_config().get("native_hosts", ["codex", "claude-code"]):
            path = self._native_hook_path(output_dir, str(host))
            if not path.exists():
                continue
            try:
                with path.open("r", encoding="utf-8") as handle:
                    config = json.load(handle)
                if not isinstance(config, dict) or (
                    "hooks" in config and not isinstance(config.get("hooks"), dict)
                ):
                    raise ValueError("hooks 必须是对象")
            except (OSError, json.JSONDecodeError, ValueError) as exc:
                return f"{path.relative_to(output_dir)}：{exc}"
        return None

    def setup_bac_contribution(self, output_dir: Path, bac_file: str) -> Tuple[bool, Optional[Path], bool]:
        """
        初始化或验证 BAC 贡献记录文件。

        Returns:
            (是否成功, BAC 文件路径, 是否新建)
        """
        bac_path = self.resolve_bac_file(output_dir, bac_file)
        if bac_path is None:
            return False, None, False

        if not self.ensure_bac_dependency():
            return False, bac_path, False

        relative_bac_file = str(bac_path.relative_to(output_dir.resolve()))
        bac_path.parent.mkdir(parents=True, exist_ok=True)

        created = not bac_path.exists()

        if not created:
            print(f"ℹ️  已存在 BAC 贡献记录文件：{relative_bac_file}")
            command = [
                sys.executable,
                "-m",
                "bac",
                "--root",
                str(output_dir),
                "--bac-file",
                relative_bac_file,
                "verify",
                "--json",
            ]
        else:
            print(f"🧾 正在初始化 BAC 贡献记录文件：{relative_bac_file}")
            command = [
                sys.executable,
                "-m",
                "bac",
                "--root",
                str(output_dir),
                "--bac-file",
                relative_bac_file,
                "init",
                "--json",
            ]

        result = subprocess.run(command, text=True)
        if result.returncode != 0:
            print("❌ BAC 贡献记录初始化/验证失败")
            print("   如项目决定暂不启用贡献记录，可使用 --disable-bac 显式关闭。")
            return False, bac_path, False

        print("✅ BAC 贡献记录已启用")
        print("   可随时通过 --disable-bac 显式关闭 init-project 的 BAC 初始化步骤。")
        return True, bac_path, created

    def _load_gitignore_config(self) -> dict:
        """
        加载 .gitignore 配置模板

        从 templates/gitignore.yaml 读取配置，支持优雅降级

        Returns:
            gitignore 配置字典（包含 common 和 by_type）
        """
        gitignore_config_path = self.template_dir / "gitignore.yaml"

        # 默认配置（当配置文件不存在或损坏时使用）
        default_config = {
            'common': [
                '.DS_Store', '.idea/', '.vscode/', '*.log', '*.tmp',
                '.env', '.env.local', '*.pem', '*.key', 'secrets/', '.secrets/',
                '/tests/', '/plans/', '/reviews/', '/suggestions/', '/tmp/run_*/',
                '.auto-test-code-run.json', '.awesome-code/', '.bensz-api/', '/.bensz-api/',
                '.bensz-skills/', '.bensz-skills-backup/', '.check-review-alignment/',
                '.compact-bensz-skills/', '.complete_example/', '.download-fulltext-pdf/',
                '.draw-plot/', '.dudu-optimize-prompt/', '.explain-figures/',
                '.explain-results/', '.find-best-skill/', '.git-pr-review/',
                '.install-bensz-skills/', '.latex-cache/', '.make-research-plan/',
                '.make_latex_model/', '.md-to-word/', '.mirror/', '.nsfc-budget/',
                '.nsfc-code/', '.nsfc-length-aligner/', '.nsfc-qc/', '*.nsfc-qc/',
                '.nsfc-ref-alignment/', '.nsfc-reviewers/', '.nsfc-roadmap/',
                '.nsfc-schematic/', '.paper-explain-figures/',
                '.paper-know-journal/', '.paper-select-journal/',
                '.paper-write-sci/', '.parallel-vibe/', '.parallel_vibe/',
                '.research-idea/', '.systematic-literature-review/',
                '.write-paper-sci/', '.write-paper/'
            ],
            'by_type': {}
        }

        try:
            if not gitignore_config_path.exists():
                print(f"⚠️  gitignore 配置文件 {gitignore_config_path} 不存在，使用默认配置")
                return default_config
            if yaml is None:
                print("⚠️  未安装 PyYAML，.gitignore 使用默认配置")
                return default_config

            with open(gitignore_config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f) or {}

            # 合并默认配置
            for key, value in default_config.items():
                if key not in config:
                    config[key] = value

            return config
        except getattr(yaml, "YAMLError", Exception) as e:
            print(f"⚠️  gitignore 配置文件格式错误: {e}，使用默认配置")
            return default_config
        except Exception as e:
            print(f"⚠️  加载 gitignore 配置失败: {e}，使用默认配置")
            return default_config

    def generate_gitignore(self, project_type: str) -> str:
        """
        生成 .gitignore 内容

        根据项目类型生成合适的 .gitignore 文件，包括：
        1. 共性设置：所有项目通用的忽略规则
        2. 个性化设置：根据项目类型添加特定规则

        Args:
            project_type: 项目类型键名（如 python、web、rust 等）

        Returns:
            .gitignore 内容
        """
        # 从 templates/gitignore.yaml 加载配置
        gitignore_config = self._load_gitignore_config()

        lines = ["# .gitignore - 自动生成", ""]
        lines.append("# ========================================注意========================================")
        lines.append("# 此文件由 init-project 自动生成，包含共性设置和项目特定规则。")
        lines.append("# 如需添加自定义规则，请在文件末尾的「自定义规则」部分添加。")
        lines.append("# ===================================================================================")
        lines.append("")

        # 1. 添加共性忽略规则
        lines.append("# === 共性设置（所有项目通用）===")
        lines.append("")
        common_rules = gitignore_config.get('common', [])
        for rule in common_rules:
            lines.append(rule)
        lines.append("")

        # 2. 添加项目类型特定的忽略规则
        type_mapping = {
            "python": "python",
            "web": "web",
            "rust": "rust",
            "go": "go",
            "java": "java",
            "data-science": "data-science",
            "docs": "docs",
            "generic": "python",  # 通用项目默认使用 python 规则作为基础
        }

        config_type = type_mapping.get(project_type, "python")
        type_rules = gitignore_config.get('by_type', {}).get(config_type, [])

        if type_rules:
            type_names = {
                "python": "Python",
                "web": "Web / Node.js",
                "rust": "Rust",
                "go": "Go",
                "java": "Java",
                "data-science": "数据科学",
                "docs": "文档项目",
            }
            lines.append(f"# === {type_names.get(config_type, '项目特定')} 设置 ===")
            lines.append("")
            for rule in type_rules:
                lines.append(rule)
            lines.append("")

        # 3. 添加自定义规则区域
        lines.append("# === 自定义规则（在下方添加项目特定的忽略规则）===")
        lines.append("")
        lines.append("# 示例：")
        lines.append("# local-config.yml")
        lines.append("# *.backup")
        lines.append("")

        return "\n".join(lines)

    def merge_gitignore(self, existing_path: Path, new_content: str) -> str:
        """
        智能合并现有 .gitignore 和新内容

        策略：
        1. 保留现有文件中的自定义规则（非自动生成的部分）
        2. 更新共性设置和项目类型特定规则

        Args:
            existing_path: 现有 .gitignore 文件路径
            new_content: 新生成的 .gitignore 内容

        Returns:
            合并后的内容
        """
        try:
            with open(existing_path, 'r', encoding='utf-8') as f:
                existing_content = f.read()
        except Exception:
            return new_content

        # 检查是否是自动生成的文件
        if "# .gitignore - 自动生成" not in existing_content:
            # 非自动生成的文件，保留原内容并在末尾添加提示
            if "# === 自定义规则（由 init-project 保留）===" not in existing_content:
                return existing_content + "\n\n# === 自定义规则（由 init-project 保留）===\n# 以上内容为用户自定义，以下为新生成的规则\n\n" + new_content
            return existing_content

        # 提取现有自定义规则
        custom_marker = "# === 自定义规则"
        if custom_marker in existing_content:
            # 找到自定义规则部分
            parts = existing_content.split(custom_marker)
            if len(parts) > 1:
                custom_content = parts[1]
                # 提取非空的自定义规则行
                custom_lines = []
                in_custom_section = False
                for line in custom_content.split('\n'):
                    if line.strip() and not line.strip().startswith('# 示例'):
                        in_custom_section = True
                    if in_custom_section and line.strip():
                        custom_lines.append(line)

                # 如果有自定义规则，追加到新内容
                if custom_lines:
                    # 移除新内容末尾的示例部分
                    new_lines = new_content.split('\n')
                    result_lines = []
                    in_example = False
                    for line in new_lines:
                        if "# 示例：" in line:
                            in_example = True
                        if not in_example:
                            result_lines.append(line)
                        if in_example and not line.strip():
                            in_example = False

                    # 添加自定义规则
                    result_lines.append("# === 自定义规则（用户添加）===")
                    result_lines.append("")
                    result_lines.extend(custom_lines)
                    return '\n'.join(result_lines)

        return new_content

    def append_changelog_entry(self, changelog_path: Path, entry: str) -> bool:
        """
        向 CHANGELOG.md 追加新条目

        Args:
            changelog_path: CHANGELOG.md 文件路径
            entry: 要追加的条目内容

        Returns:
            是否成功
        """
        try:
            with open(changelog_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 在 [Unreleased] 部分后面追加
            if "## [Unreleased]" in content:
                parts = content.split("## [Unreleased]")
                new_content = parts[0] + "## [Unreleased]\n\n" + entry + "\n" + parts[1]
            else:
                # 如果没有 Unreleased 部分，在文件末尾追加
                new_content = content + "\n" + entry

            with open(changelog_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True
        except Exception as e:
            print(f"⚠️  追加 CHANGELOG 条目失败: {e}")
            return False

    def write_file(self, path: Path, content: str, overwrite: bool = False, merge: bool = False) -> bool:
        """
        写入文件

        Args:
            path: 文件路径
            content: 文件内容
            overwrite: 是否覆盖已存在的文件
            merge: 是否智能合并已存在的文件（仅用于 CLAUDE.md 和 AGENTS.md）

        Returns:
            是否成功写入

        注意：
            智能合并使用正则表达式解析 Markdown 章节，可能存在边缘情况处理不当。
            如果合并结果不符合预期，建议使用 --overwrite 参数完全覆盖。
        """
        if path.exists() and not overwrite:
            if merge:
                # 智能合并模式：保留用户自定义内容，更新标准模板结构
                print(f"⚠️  正在智能合并 {path.name}（保留自定义内容，更新标准部分）")
                print(f"   提示：如果合并结果不符合预期，请使用 --overwrite 参数完全覆盖")
                content = self.merge_existing_file(path, content, path.name)
            else:
                return False

        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True

    def merge_existing_file(self, existing_path: Path, new_content: str, file_type: str) -> str:
        """
        智能合并现有文件和新内容

        策略：
        1. 读取现有文件，识别用户自定义的章节
        2. 保留以下用户自定义章节（如果存在）：
           - ## 项目目标 下的自定义描述
           - ## 核心工作流 下的自定义工作流
           - ## 变更边界 下的自定义规则
           - 用户添加的自定义章节（不在标准模板中的章节）
        3. 更新标准化章节：
           - ## 工程原则（更新为最新标准）
           - ## 默认语言（更新为检测值）
           - ## 目录结构（仅 CLAUDE.md：更新为最新目录树；AGENTS.md 已不再包含该章节）
           - 平台特定说明（Claude Code / Codex CLI 特定部分）

        Args:
            existing_path: 现有文件路径
            new_content: 新生成的内容
            file_type: 文件类型（"CLAUDE.md" 或 "AGENTS.md"）

        Returns:
            合并后的内容
        """
        try:
            with open(existing_path, 'r', encoding='utf-8') as f:
                existing_content = f.read()
        except Exception:
            # 如果读取失败，返回新内容
            return new_content

        # 解析现有文件，提取需要保留的自定义内容
        preserved_sections = {}
        custom_sections = []

        # 1. 提取需要保留的自定义章节
        section_patterns = {
            "项目目标": r"## 项目目标\s*\n+(.*?)(?=\n##|\Z)",
            "核心工作流": r"## 核心工作流\s*\n+(.*?)(?=\n##|\Z)",
            "变更边界": r"## 变更边界\s*\n+(.*?)(?=\n##|\Z)",
        }

        for section_name, pattern in section_patterns.items():
            match = re.search(pattern, existing_content, re.DOTALL)
            if match:
                section_content = match.group(1).strip()
                # 检查是否是默认模板内容（通过特征判断）
                default_indicators = ["待填写", "请根据实际情况", "[项目类型]", "[待补充"]
                if not any(indicator in section_content for indicator in default_indicators):
                    # 这是用户自定义的内容，保留它
                    preserved_sections[section_name] = section_content

        # 2. 提取用户添加的自定义章节（不在标准模板中的）
        standard_sections = {
            "CLAUDE.md": ["项目目标", "核心工作流", "工程原则", "默认语言", "目录结构",
                          "Claude Code 特定说明", "文件引用规范", "验证要点", "变更边界",
                          "有机更新原则"],
            # 说明：AGENTS.md 不再包含「目录结构」章节；为兼容旧文件，合并时会主动丢弃旧的该章节。
            "AGENTS.md": ["项目目标", "核心工作流", "工程原则", "默认语言",
                          "联网与搜索", "贡献记录", "代码优化与修改",
                          "Codex CLI 特定说明", "文件与输出", "编辑原则", "变更边界",
                          "变更记录规范", "版本号管理规范", "变更记录与版本",
                          "与 CLAUDE.md 的关系", "有机更新原则"]
        }

        legacy_drop_sections = {
            "AGENTS.md": {"目录结构"},
        }

        # 找出所有章节标题
        all_sections = re.findall(r"^##\s+(.+)$", existing_content, re.MULTILINE)
        for section in all_sections:
            # 丢弃历史遗留但已废弃的标准章节（避免被当作“自定义章节”回填到新文件里）
            if section in legacy_drop_sections.get(file_type, set()):
                continue
            if section not in standard_sections.get(file_type, []):
                # 这是一个自定义章节，提取它的内容
                pattern = rf"## {re.escape(section)}\s*\n+(.*?)(?=\n##|\Z)"
                match = re.search(pattern, existing_content, re.DOTALL)
                if match:
                    custom_sections.append((section, match.group(1).strip()))

        # 3. 在新内容中应用保留的自定义内容
        merged_content = new_content

        # 替换保留的章节
        for section_name, section_content in preserved_sections.items():
            pattern = rf"(## {re.escape(section_name)}\s*\n+)(.*?)(?=\n##|\Z)"
            if re.search(pattern, merged_content, re.DOTALL):
                merged_content = re.sub(pattern, rf"\1{section_content}\n", merged_content, count=1, flags=re.DOTALL)
            elif section_name == "变更边界":
                merged_content = re.sub(
                    r"(### 编辑原则\s*\n+)(.*?)(?=\n##|\Z)",
                    rf"\1\2\n{section_content}\n",
                    merged_content,
                    count=1,
                    flags=re.DOTALL,
                )

        # 添加自定义章节到文件末尾（在有机更新原则之前）
        if custom_sections:
            for section_name, section_content in custom_sections:
                # 检查新内容中是否已经有这个章节
                if f"## {section_name}" not in merged_content:
                    # 在有机更新原则之前插入
                    merged_content = merged_content.replace(
                        "## 有机更新原则",
                        f"## {section_name}\n\n{section_content}\n\n## 有机更新原则"
                    )

        return merged_content

    def check_consistency_reminder(self, claude_path: Path, agents_path: Path) -> None:
        """
        提醒用户新的维护工作流

        Args:
            claude_path: CLAUDE.md 文件路径
            agents_path: AGENTS.md 文件路径
        """
        both_exist = claude_path.exists() and agents_path.exists()

        if both_exist:
            print("\n" + "="*60)
            print("💡 AGENTS.md 与 CLAUDE.md 的关系")
            print("="*60)
            print("\n📋 推荐维护工作流：")
            print("   1. 修改 AGENTS.md（唯一需要手动维护的文件）")
            print("   2. CLAUDE.md 通过 @./AGENTS.md 自动引用")
            print("   3. 无需运行任何同步命令")
            print("\n📌 架构说明：")
            print("   - AGENTS.md：跨平台通用项目指令（Single Source of Truth）")
            print("   - CLAUDE.md：Claude Code 特定适配（自动引用 AGENTS.md）")
            print("   - 修改 AGENTS.md 后，CLAUDE.md 会自动生效")
            print("\n🔧 参考文档：")
            print("   - AGENTS.md 标准：https://agents.md/")
            print("   - Claude Code @ 引用语法：https://github.com/anthropics/claude-code/issues/990")
            print("="*60 + "\n")

    def generate_auto(
        self,
        output_dir: Path = None,
        overwrite: bool = False,
        skip_readme: bool = False,
        skip_changelog: bool = False,
        skip_gitignore: bool = False,
        only_readme: bool = False,
        only_changelog: bool = False,
        enable_bac: Optional[bool] = None,
        bac_file: str = None,
        capture_mode: Optional[str] = None,
        disable_bac_input_capture: bool = False,
    ) -> bool:
        """
        完全自动生成：分析当前目录并生成文档

        Args:
            output_dir: 输出目录（默认当前目录）
            overwrite: 是否覆盖已存在的文件
            skip_readme: 跳过 README.md 生成
            skip_changelog: 跳过 CHANGELOG.md 生成
            skip_gitignore: 跳过 .gitignore 生成
            only_readme: 仅生成 README.md
            only_changelog: 仅生成 CHANGELOG.md

        Returns:
            是否成功
        """
        output_dir = output_dir or Path.cwd()

        # 验证输出目录（使用统一的安全验证方法）
        is_safe, error_msg = self.validate_output_dir(output_dir)
        if not is_safe:
            print(error_msg)
            return False

        # 分析项目
        analysis = ProjectAnalyzer.analyze_project(output_dir)

        # 检测语言
        language = self.detect_language()

        # 准备变量
        bac_config = self.get_bac_config()
        bac_file = bac_file or bac_config.get("default_bac_file", "docs/contribution.bac")
        if enable_bac is None:
            enable_bac = bool(bac_config.get("enabled_by_default", True))
        try:
            resolved_capture_mode = self._capture_mode(
                bac_config, capture_mode, bool(enable_bac), disable_bac_input_capture
            )
        except ValueError as exc:
            print(f"❌ {exc}")
            return False

        capture_state = {"mode": resolved_capture_mode, "status": "pending", "hosts": [], "smoke_test": "pending"}
        if not enable_bac:
            capture_state = {"mode": "off", "status": "disabled", "hosts": [], "smoke_test": "skipped"}
        variables = self._prepare_variables(
            analysis, language, output_dir, bac_file, enable_bac, capture_state
        )

        success = True
        generated_files = []
        created_dirs = []

        # 定义文件路径
        claude_path = output_dir / "CLAUDE.md"
        agents_path = output_dir / "AGENTS.md"
        readme_path = output_dir / "README.md"
        changelog_path = output_dir / "CHANGELOG.md"

        # 如果是仅生成特定文件模式
        if only_readme:
            readme_content = self.generate_readme_md(variables)
            if self.write_file(readme_path, readme_content, overwrite):
                generated_files.append(readme_path)
            else:
                print(f"⚠️  {readme_path.name} 已存在，使用 --overwrite 覆盖")
                success = False
        elif only_changelog:
            changelog_content = self.generate_changelog_md(variables)
            if self.write_file(changelog_path, changelog_content, overwrite):
                generated_files.append(changelog_path)
            else:
                print(f"⚠️  {changelog_path.name} 已存在，使用 --overwrite 覆盖")
                success = False
        else:
            # 完整初始化时补齐标准 docs 目录，但不让其影响项目类型检测结果
            try:
                created_dirs = self.ensure_project_structure(output_dir)
            except ValueError as e:
                print(f"❌ {e}")
                return False

            if created_dirs:
                analysis["directory_tree"] = ProjectAnalyzer._generate_tree(output_dir, max_depth=2)
                variables = self._prepare_variables(
                    analysis, language, output_dir, bac_file, enable_bac, capture_state
                )

            if enable_bac:
                hook_error = self.validate_native_hook_files(output_dir, resolved_capture_mode)
                if hook_error:
                    print(f"❌ BAC 输入捕获配置损坏，未写入账本或文档：{hook_error}")
                    return False
                bac_success, bac_path, bac_created = self.setup_bac_contribution(output_dir, bac_file)
                if not bac_success:
                    success = False
                elif bac_created and bac_path:
                    generated_files.append(bac_path)
                if bac_success:
                    try:
                        capture_state = self.configure_input_capture(output_dir, bac_file, resolved_capture_mode)
                    except (OSError, ValueError) as exc:
                        capture_state = {
                            "mode": resolved_capture_mode,
                            "status": "failed",
                            "hosts": [],
                            "smoke_test": "skipped",
                            "doctor": "local",
                            "error": str(exc),
                        }
                    if capture_state.get("status") == "failed":
                        success = False
            else:
                print("ℹ️  BAC 贡献记录已通过 --disable-bac 显式关闭；之后可移除该参数重新启用。")

            variables = self._prepare_variables(
                analysis, language, output_dir, bac_file, enable_bac, capture_state
            )

            # 完整生成模式
            # 1. 生成 AGENTS.md（跨平台通用项目指令 - Single Source of Truth）
            agents_content = self.generate_agents_md(variables)
            agents_was_merged = agents_path.exists() and not overwrite
            if self.write_file(agents_path, agents_content, overwrite, merge=True):
                generated_files.append(agents_path)
                if agents_was_merged:
                    print(f"🔄 {agents_path.name} 已智能更新（保留了自定义内容）")
            else:
                print(f"⚠️  {agents_path.name} 已存在，使用 --overwrite 覆盖")
                success = False

            # 2. 生成 CLAUDE.md（Claude Code 特定适配，使用 @./AGENTS.md 引用）
            claude_content = self.generate_claude_md(variables)
            claude_was_merged = claude_path.exists() and not overwrite
            if self.write_file(claude_path, claude_content, overwrite, merge=True):
                generated_files.append(claude_path)
                if claude_was_merged:
                    print(f"🔄 {claude_path.name} 已智能更新（保留了自定义内容）")
            else:
                print(f"⚠️  {claude_path.name} 已存在，使用 --overwrite 覆盖")
                success = False

            # 显示工作流提醒
            self.check_consistency_reminder(claude_path, agents_path)

            # 3. 生成 README.md（如果不存在或要求覆盖）
            if not skip_readme:
                if not readme_path.exists() or overwrite:
                    readme_content = self.generate_readme_md(variables)
                    if self.write_file(readme_path, readme_content, overwrite):
                        generated_files.append(readme_path)
                else:
                    print(f"ℹ️  {readme_path.name} 已存在，跳过生成（使用 --overwrite 覆盖）")

            # 4. 生成或更新 CHANGELOG.md
            if not skip_changelog:
                if not changelog_path.exists():
                    # 创建新的 CHANGELOG.md
                    changelog_content = self.generate_changelog_md(variables)
                    if self.write_file(changelog_path, changelog_content, True):
                        generated_files.append(changelog_path)
                elif overwrite:
                    # 如果要求覆盖，追加新条目
                    today = datetime.now().strftime("%Y-%m-%d")
                    entry = f"""## [1.0.0] - {today}

### Added（新增）

- 重新初始化 AI 项目指令文件
- 更新 `AGENTS.md`（跨平台通用项目指令）
- 更新 `CLAUDE.md`（Claude Code 特定适配）
"""
                    if self.append_changelog_entry(changelog_path, entry):
                        print(f"ℹ️  已更新 {changelog_path.name}")
                else:
                    print(f"ℹ️  {changelog_path.name} 已存在，跳过更新")

            # 5. 生成或更新 .gitignore
            gitignore_path = output_dir / ".gitignore"
            if not skip_gitignore:
                if not gitignore_path.exists():
                    # 创建新的 .gitignore
                    gitignore_content = self.generate_gitignore(analysis['type'])
                    if self.write_file(gitignore_path, gitignore_content, True):
                        generated_files.append(gitignore_path)
                        print(f"🔒 已生成 {gitignore_path.name}（包含安全和项目特定规则）")
                elif overwrite:
                    # 覆盖模式：智能合并
                    new_gitignore = self.generate_gitignore(analysis['type'])
                    merged_gitignore = self.merge_gitignore(gitignore_path, new_gitignore)
                    if self.write_file(gitignore_path, merged_gitignore, True):
                        generated_files.append(gitignore_path)
                        print(f"🔄 已更新 {gitignore_path.name}（保留自定义规则）")
                else:
                    print(f"ℹ️  {gitignore_path.name} 已存在，跳过更新（使用 --overwrite 更新）")

        # 输出结果
        if generated_files:
            print(f"✅ 已生成 AI 项目指令文档:")
            for f in generated_files:
                print(f"   - {f.name}")
            if created_dirs:
                print(f"\n📁 已初始化文档目录:")
                for directory in created_dirs:
                    print(f"   - {directory.relative_to(output_dir)}/")
            print(f"\n📊 项目分析结果:")
            print(f"   名称: {analysis['name']}")
            print(f"   类型: {analysis['type_info']['name']}")
            print(f"   语言: {language}")
            if enable_bac:
                print(f"   BAC 输入捕获: {capture_state.get('status')}（模式 {capture_state.get('mode')}，smoke test {capture_state.get('smoke_test')}）")
                hosts = capture_state.get("hosts", [])
                if hosts:
                    print("   宿主: " + ", ".join(f"{item.get('id')}={item.get('status')}" for item in hosts))

        return success

    def _bac_notes(self, bac_file: str, bac_enabled: bool, capture_state: Optional[dict] = None) -> dict:
        """按 BAC 启用状态生成贡献记录相关模板变量"""
        if bac_enabled:
            capture_state = capture_state or {
                "mode": "auto",
                "status": "pending",
                "hosts": [],
                "smoke_test": "pending",
            }
            host_summary = ", ".join(
                f"{item.get('id')}={item.get('status')}" for item in capture_state.get("hosts", [])
            ) or "未配置原生宿主"
            capture_disabled = capture_state.get("status") == "disabled"
            return {
                "贡献记录政策说明": (
                    "本项目默认且强制基于 "
                    "[bensz-auto-contribution](https://github.com/huangwb8/bensz-auto-contribution) "
                    f"使用 `bac` 工具，客观记录人类与 AI 的协作贡献边界；默认贡献托管文件为 `{bac_file}`"
                ),
                "贡献记录初始化说明": "初始化项目时必须检查 Python 环境、确认 `bac` 包可用；若环境未配置好，必须自动安装该 Python 依赖并初始化账本",
                "贡献记录开关说明": "BAC 是默认强制执行步骤；除非项目负责人明确要求使用脚本级 `--disable-bac` 逃生开关，否则不得跳过依赖检查、安装与账本初始化",
                "贡献记录README说明": f"默认使用 `{bac_file}` 记录人类与 AI 协作过程；输入捕获模式为 `{capture_state.get('mode')}`，状态为 `{capture_state.get('status')}`；如项目决定关闭，可在初始化时使用 `--disable-bac`",
                "贡献记录变更说明": f"初始化 BAC 贡献记录：默认托管文件为 `{bac_file}`，输入捕获状态为 `{capture_state.get('status')}`",
                "贡献记录输入捕获说明": (
                    f"输入捕获模式为 `{capture_state.get('mode')}`，当前状态为 `{capture_state.get('status')}`。"
                    + ("本次初始化未配置运行时输入捕获。" if capture_disabled else (
                        f"已检查宿主：{host_summary}；smoke test：`{capture_state.get('smoke_test')}`。"
                        "宿主收到用户消息后，先调用项目 hook 或 `bac input record` 保存原文，再用回执中的 `input_event_hash` 关联 AI 理解。"
                        "私有或敏感输入使用授权的私有 BAC 文件，公共账本只保存脱敏结果；普通 inspect 不导出原文。"
                    ))
                ),
                "贡献记录输入捕获状态": f"捕获状态：`{capture_state.get('status')}`（模式 `{capture_state.get('mode')}`，smoke test `{capture_state.get('smoke_test')}`）",
            }
        return {
            "贡献记录政策说明": (
                "本项目当前未启用 "
                "[bensz-auto-contribution](https://github.com/huangwb8/bensz-auto-contribution) "
                f"的 `bac` 贡献记录；如后续重新启用，贡献托管文件建议使用 `{bac_file}`"
            ),
            "贡献记录初始化说明": "本次初始化已显式关闭 BAC 自动安装与账本初始化，之后可移除关闭开关重新启用",
            "贡献记录开关说明": "贡献记录当前处于关闭状态；用户可以随时重新开启，例如运行初始化脚本时不要传入 `--disable-bac`",
            "贡献记录README说明": "本次初始化已显式关闭 BAC 贡献记录与运行时输入捕获，后续可重新启用",
            "贡献记录变更说明": "本次初始化显式关闭 BAC 贡献记录，未创建默认 `.bac` 文件",
            "贡献记录输入捕获说明": "本次初始化已关闭 BAC 输入捕获，不配置宿主 hook，也不要求运行时记录；重新启用 BAC 后再选择 auto 或 manual 模式。",
            "贡献记录输入捕获状态": "捕获状态：`disabled`（BAC 已关闭）",
        }

    def _prepare_variables(
        self,
        analysis: dict,
        language: str,
        output_dir: Path,
        bac_file: str = None,
        bac_enabled: bool = True,
        capture_state: Optional[dict] = None,
    ) -> dict:
        """准备模板变量"""
        project_type = analysis['type_info']['name']
        today = datetime.now().strftime("%Y-%m-%d")
        bac_file = bac_file or self.get_bac_config().get("default_bac_file", "docs/contribution.bac")
        bac_notes = self._bac_notes(bac_file, bac_enabled, capture_state)

        # 根据项目类型生成默认工作流描述
        workflow_templates = {
            "Python 项目": "代码开发 → 单元测试 → 文档更新 → 版本发布",
            "Web 项目": "功能开发 → 组件测试 → 构建部署 → 监控反馈",
            "数据科学项目": "数据获取 → 探索分析 → 模型训练 → 验证评估",
            "Rust 项目": "API 设计 → 实现 → 单元测试 → 文档 → 发布",
            "Go 项目": "需求分析 → API 设计 → 实现 → 集成测试 → 部署",
            "Java 项目": "需求分析 → 设计 → 编码 → 测试 → 构建 → 部署",
            "文档项目": "内容规划 → 撰写 → 审校 → 发布",
            "通用项目": "需求分析 → 设计 → 实现 → 验证 → 交付",
        }

        # 根据项目类型生成特性描述
        feature_templates = {
            "Python 项目": "- 基于 Python 开发\n- 遵循 PEP 8 代码规范\n- 支持单元测试和文档生成",
            "Web 项目": "- 现代 Web 应用架构\n- 组件化开发模式\n- 响应式设计支持",
            "数据科学项目": "- 数据处理与分析\n- 机器学习模型训练\n- 可视化报告生成",
            "Rust 项目": "- 高性能系统编程\n- 内存安全保证\n- 零成本抽象",
            "Go 项目": "- 简洁高效的语法\n- 原生并发支持\n- 快速编译部署",
            "Java 项目": "- 企业级应用开发\n- 强类型系统\n- 丰富的生态系统",
            "文档项目": "- 结构化文档管理\n- 多格式输出支持\n- 版本控制集成",
            "通用项目": "- 模块化设计\n- 可扩展架构\n- 完善的文档",
        }

        # 根据项目类型生成环境要求
        env_templates = {
            "Python 项目": "- Python 3.8+\n- pip 或 uv 包管理器",
            "Web 项目": "- Node.js 18+\n- npm 或 pnpm 包管理器",
            "数据科学项目": "- Python 3.8+\n- Jupyter Notebook\n- 常用数据科学库",
            "Rust 项目": "- Rust 1.70+\n- Cargo 包管理器",
            "Go 项目": "- Go 1.21+\n- Go modules 支持",
            "Java 项目": "- JDK 17+\n- Maven 或 Gradle 构建工具",
            "文档项目": "- Markdown 编辑器\n- 静态站点生成器（可选）",
            "通用项目": "- 根据项目需求配置",
        }

        # 根据项目类型生成安装步骤
        install_templates = {
            "Python 项目": "```bash\n# 创建虚拟环境（统一放入 BenszAPI 运行产物目录）\npython -m venv .bensz-api/.venv\nsource .bensz-api/.venv/bin/activate  # Windows: .bensz-api\\.venv\\Scripts\\activate\n\n# 安装依赖\npip install -r requirements.txt\n```",
            "Web 项目": "```bash\n# 安装依赖\nnpm install\n# 或使用 pnpm\npnpm install\n```",
            "数据科学项目": "```bash\n# 创建虚拟环境（统一放入 BenszAPI 运行产物目录）\npython -m venv .bensz-api/.venv\nsource .bensz-api/.venv/bin/activate\n\n# 安装依赖\npip install -r requirements.txt\n```",
            "Rust 项目": "```bash\n# 构建项目\ncargo build\n\n# 运行测试\ncargo test\n```",
            "Go 项目": "```bash\n# 下载依赖\ngo mod download\n\n# 构建项目\ngo build ./...\n```",
            "Java 项目": "```bash\n# Maven 构建\nmvn clean install\n\n# 或 Gradle 构建\n./gradlew build\n```",
            "文档项目": "```bash\n# 根据使用的文档工具进行安装\n# 例如 MkDocs:\npip install mkdocs\nmkdocs serve\n```",
            "通用项目": "```bash\n# 根据项目需求进行安装\n```",
        }

        # 根据项目类型生成使用示例
        usage_templates = {
            "Python 项目": "```bash\n# 运行主程序\npython main.py\n\n# 运行测试\npytest\n```",
            "Web 项目": "```bash\n# 开发模式\nnpm run dev\n\n# 构建生产版本\nnpm run build\n```",
            "数据科学项目": "```bash\n# 启动 Jupyter Notebook\njupyter notebook\n\n# 或运行分析脚本\npython analyze.py\n```",
            "Rust 项目": "```bash\n# 运行项目\ncargo run\n\n# 发布构建\ncargo build --release\n```",
            "Go 项目": "```bash\n# 运行项目\ngo run .\n\n# 测试\ngo test ./...\n```",
            "Java 项目": "```bash\n# Maven 运行\nmvn exec:java\n\n# 或直接运行 JAR\njava -jar target/app.jar\n```",
            "文档项目": "```bash\n# 本地预览\nmkdocs serve\n\n# 构建静态站点\nmkdocs build\n```",
            "通用项目": "```bash\n# 根据项目需求运行\n```",
        }

        return {
            "项目名称": analysis['name'],
            "项目描述": analysis['description'] or f"{project_type}，遵循工程最佳实践",
            "工作目录": "本项目",
            "默认语言": language,
            "项目用途": analysis['description'] or f"{project_type}开发与维护",
            "核心功能描述": analysis['description'] or f"{project_type}的核心功能开发与维护",
            "工作流描述": workflow_templates.get(project_type, workflow_templates["通用项目"]),
            "目录树": analysis['directory_tree'],
            "项目类型": project_type,
            **bac_notes,
            # README.md 专用变量
            "项目特性": feature_templates.get(project_type, feature_templates["通用项目"]),
            "环境要求": env_templates.get(project_type, env_templates["通用项目"]),
            "安装步骤": install_templates.get(project_type, install_templates["通用项目"]),
            "使用示例": usage_templates.get(project_type, usage_templates["通用项目"]),
            # CHANGELOG.md 专用变量
            "版本号": "1.0.0",
            "日期": today,
            "一句话概括项目的价值主张": analysis['description'] or f"提供 {project_type} 的核心功能",
        }


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(
        description="为项目生成 AI 项目指令文件（CLAUDE.md + AGENTS.md + README.md + CHANGELOG.md）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 完全自动生成（分析当前目录）
  python3 generate.py --auto

  # 自动生成并覆盖现有文件
  python3 generate.py --auto --overwrite

  # 显式关闭默认 BAC 贡献记录初始化
  python3 generate.py --auto --disable-bac

  # 仅生成 AGENTS.md 和 CLAUDE.md（跳过 README 和 CHANGELOG）
  python3 generate.py --auto --skip-readme --skip-changelog

  # 手动指定项目信息
  python3 generate.py --project-name my-project --project-description "数据科学项目"

  # 仅检测语言
  python3 generate.py --detect-language-only
        """
    )
    parser.add_argument(
        "--auto",
        action="store_true",
        help="完全自动模式：分析当前目录并生成文档"
    )
    parser.add_argument(
        "--project-name",
        help="项目名称（手动模式）"
    )
    parser.add_argument(
        "--project-description",
        help="项目描述（手动模式）"
    )
    parser.add_argument(
        "--workflow",
        help="核心工作流描述（手动模式）"
    )
    parser.add_argument(
        "--language",
        help="默认语言（留空则自动检测）"
    )
    parser.add_argument(
        "--output-dir",
        default=".",
        help="输出目录（默认当前目录）"
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="覆盖已存在的文件"
    )
    parser.add_argument(
        "--detect-language-only",
        action="store_true",
        help="仅检测并显示语言"
    )
    parser.add_argument(
        "--skip-readme",
        action="store_true",
        help="跳过 README.md 生成"
    )
    parser.add_argument(
        "--skip-changelog",
        action="store_true",
        help="跳过 CHANGELOG.md 生成"
    )
    parser.add_argument(
        "--skip-gitignore",
        action="store_true",
        help="跳过 .gitignore 生成"
    )
    parser.add_argument(
        "--only-readme",
        action="store_true",
        help="仅生成 README.md"
    )
    parser.add_argument(
        "--only-changelog",
        action="store_true",
        help="仅生成 CHANGELOG.md"
    )
    parser.add_argument(
        "--disable-bac",
        action="store_true",
        help="显式关闭默认启用的 BAC 贡献记录依赖检查与初始化"
    )
    parser.add_argument(
        "--bac-file",
        default=None,
        help="BAC 贡献记录文件路径（默认 docs/contribution.bac，必须位于目标项目目录内）"
    )
    parser.add_argument(
        "--bac-input-capture-mode",
        choices=["auto", "manual", "off"],
        default=None,
        help="BAC 输入捕获模式：auto 配置项目级原生 hook，manual 只生成接入协议，off 关闭捕获"
    )
    parser.add_argument(
        "--disable-bac-input-capture",
        action="store_true",
        help="关闭 BAC 输入捕获，但不影响账本初始化"
    )

    args = parser.parse_args()

    # 创建生成器
    generator = ProjectInitGenerator()

    # 确定输出目录
    output_dir = Path(args.output_dir).resolve()

    # 验证输出目录（使用统一的安全验证方法）
    is_safe, error_msg = ProjectInitGenerator.validate_output_dir(output_dir)
    if not is_safe:
        print(error_msg)
        return 1

    claude_path = output_dir / "CLAUDE.md"
    agents_path = output_dir / "AGENTS.md"

    # 仅检测语言
    if args.detect_language_only:
        lang = generator.detect_language()
        print(f"检测到的语言: {lang}")
        return 0

    # 完全自动模式
    if args.auto:
        success = generator.generate_auto(
            output_dir=output_dir,
            overwrite=args.overwrite,
            skip_readme=args.skip_readme,
            skip_changelog=args.skip_changelog,
            skip_gitignore=args.skip_gitignore,
            only_readme=args.only_readme,
            only_changelog=args.only_changelog,
            enable_bac=False if args.disable_bac else None,
            bac_file=args.bac_file,
            capture_mode=args.bac_input_capture_mode,
            disable_bac_input_capture=args.disable_bac_input_capture,
        )
        return 0 if success else 1

    # 手动模式（需要指定项目名称和描述）
    if not args.project_name or not args.project_description:
        parser.error("--project-name 和 --project-description 在手动模式下是必需的（或使用 --auto 自动模式）")

    # 检测语言（除非用户指定）
    language = args.language or generator.detect_language()

    # 准备变量
    bac_config = generator.get_bac_config()
    bac_file = args.bac_file or bac_config.get("default_bac_file", "docs/contribution.bac")
    bac_enabled = bool(bac_config.get("enabled_by_default", True)) and not args.disable_bac
    try:
        capture_mode = generator._capture_mode(
            bac_config, args.bac_input_capture_mode, bac_enabled, args.disable_bac_input_capture
        )
    except ValueError as exc:
        print(f"❌ {exc}")
        return 1
    capture_state = {"mode": capture_mode, "status": "pending", "hosts": [], "smoke_test": "pending"}
    if not bac_enabled:
        capture_state = {"mode": "off", "status": "disabled", "hosts": [], "smoke_test": "skipped"}

    variables = {
        "项目名称": args.project_name,
        "项目描述": args.project_description,
        "工作目录": os.path.relpath(args.output_dir) if args.output_dir != "." else "本项目",
        "默认语言": language,
        "项目用途": args.project_description,
        "核心功能描述": args.project_description,
        "工作流描述": args.workflow or "[待补充工作流描述]",
        "目录树": "[请根据实际项目结构补充]",
        "项目类型": "[项目类型，如：数据分析、Web开发等]",
        **generator._bac_notes(bac_file, bac_enabled, capture_state),
        "版本号": "1.0.0",
        "一句话概括项目的价值主张": args.project_description,
    }

    # 手动模式也补齐标准 docs 目录
    try:
        created_dirs = generator.ensure_project_structure(output_dir)
    except ValueError as e:
        print(f"错误: {e}")
        return 1

    if bac_enabled:
        hook_error = generator.validate_native_hook_files(output_dir, capture_mode)
        if hook_error:
            print(f"❌ BAC 输入捕获配置损坏，未写入账本或文档：{hook_error}")
            return 1
        bac_success, bac_path, bac_created = generator.setup_bac_contribution(output_dir, bac_file)
        if not bac_success:
            return 1
        try:
            capture_state = generator.configure_input_capture(output_dir, bac_file, capture_mode)
        except (OSError, ValueError) as exc:
            print(f"❌ BAC 输入捕获配置失败：{exc}")
            return 1
        if capture_state.get("status") == "failed":
            print(f"❌ BAC 输入捕获未就绪：{capture_state}")
            return 1
    else:
        print("ℹ️  BAC 贡献记录已通过 --disable-bac 显式关闭；之后可移除该参数重新启用。")

    variables.update(generator._bac_notes(bac_file, bac_enabled, capture_state))

    # 生成文件
    agents_content = generator.generate_agents_md(variables)
    claude_content = generator.generate_claude_md(variables)

    # 写入文件（使用前面定义的路径）
    # output_dir 和 claude_path/agents_path 已经在前面定义

    success = True

    # 使用智能合并模式
    agents_was_merged = agents_path.exists() and not args.overwrite
    if not generator.write_file(agents_path, agents_content, args.overwrite, merge=True):
        print(f"错误: {agents_path.name} 已存在，使用 --overwrite 覆盖")
        success = False
    elif agents_was_merged:
        print(f"🔄 {agents_path.name} 已智能更新（保留了自定义内容）")

    claude_was_merged = claude_path.exists() and not args.overwrite
    if not generator.write_file(claude_path, claude_content, args.overwrite, merge=True):
        print(f"错误: {claude_path.name} 已存在，使用 --overwrite 覆盖")
        success = False
    elif claude_was_merged:
        print(f"🔄 {claude_path.name} 已智能更新（保留了自定义内容）")

    if success:
        print(f"✅ 已生成:")
        print(f"   - {agents_path.name}")
        print(f"   - {claude_path.name}")
        if created_dirs:
            for directory in created_dirs:
                print(f"   - {directory.relative_to(output_dir)}/")
        print(f"\n默认语言: {language}")
        print(f"\n请根据实际情况编辑这些文件，填补 [待补充] 的内容")

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
