#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Yuanbao Search CLI.

Calls the official Tencent Yuanbao Search MCP endpoint (SearchPro) with a
WSA API KEY. Standard library only; no third-party dependencies.

Usage:
    python -X utf8 yuanbao_cli.py auth
    python -X utf8 yuanbao_cli.py search "广州 低空经济 政策" --cnt 10 --freshness m3
    python -X utf8 yuanbao_cli.py search "人工智能" --mode 2 --industry news --json
    python -X utf8 yuanbao_cli.py batch queries.json --json --out result.json
    python -X utf8 yuanbao_cli.py probe
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ENDPOINT = "https://api.wsa.cloud.tencent.com/Mcp"
KEY_ENV = "YUANBAO_WSA_API_KEY"
KEY_DIR = Path.home() / ".yuanbao-search"
KEY_FILE = KEY_DIR / "api_key"
USER_AGENT = "yuanbao-search-skill/1.0"
DEFAULT_TIMEOUT = 30
DEFAULT_CNT = "10"
MAX_BATCH = 20

EXIT_OK = 0
EXIT_CONFIG = 2
EXIT_API = 3
EXIT_NETWORK = 4


class ConfigError(RuntimeError):
    pass


class ApiError(RuntimeError):
    def __init__(self, code: str, message: str, request_id: str = "") -> None:
        self.code = code
        self.message = message
        self.request_id = request_id
        super().__init__(f"{code}: {message}" + (f" (RequestId: {request_id})" if request_id else ""))


class NetworkError(RuntimeError):
    pass


def setup_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def get_key() -> str:
    key = os.environ.get(KEY_ENV, "").strip()
    if key:
        return key
    if KEY_FILE.exists():
        key = KEY_FILE.read_text(encoding="utf-8").strip()
        if key:
            return key
    raise ConfigError(
        f"未找到 {KEY_ENV}。请先运行：\n"
        f"  python -X utf8 \"{Path(__file__).resolve()}\" auth\n"
        f"或在系统环境变量中设置 {KEY_ENV}。"
    )


def save_key() -> int:
    print("请输入元宝搜索控制台创建的 WSA API KEY。输入过程不回显，密钥不会写入日志。")
    print("在 PowerShell 中请用鼠标右键粘贴，不要按 Ctrl+V，Ctrl+V 可能只写入控制字符。")
    try:
        key = getpass.getpass("WSA API KEY: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\n已取消。", file=sys.stderr)
        return EXIT_CONFIG
    if not key:
        print("密钥为空，未保存。", file=sys.stderr)
        return EXIT_CONFIG
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in key):
        print("密钥包含控制字符，可能是 Ctrl+V 粘贴造成的。请重试，使用鼠标右键粘贴。", file=sys.stderr)
        return EXIT_CONFIG
    if any(ch.isspace() for ch in key):
        print("密钥包含空白字符，请检查是否复制了多余内容。", file=sys.stderr)
        return EXIT_CONFIG
    if len(key) < 16:
        print("密钥长度异常，未保存。请确认复制的是完整的 WSA API KEY。", file=sys.stderr)
        return EXIT_CONFIG
    KEY_DIR.mkdir(parents=True, exist_ok=True)
    KEY_FILE.write_text(key, encoding="utf-8")
    try:
        os.chmod(KEY_FILE, 0o600)
    except Exception:
        pass
    username = os.environ.get("USERNAME") or os.environ.get("USER")
    if username:
        try:
            subprocess.run(
                ["icacls", str(KEY_FILE), "/inheritance:r", "/grant:r", f"{username}:F"],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except Exception:
            pass
    print(f"已保存到 {KEY_FILE}")
    print("可以用下面的命令验证：")
    print(f'  python -X utf8 "{Path(__file__).resolve()}" search "广州天气" --cnt 10')
    return EXIT_OK


def build_arguments(args: argparse.Namespace) -> dict[str, Any]:
    arguments: dict[str, Any] = {"Query": args.query}
    if args.mode is not None:
        arguments["Mode"] = args.mode
    if args.site:
        arguments["Site"] = args.site
    if args.cnt is not None:
        arguments["Cnt"] = str(args.cnt)
    if args.industry:
        arguments["Industry"] = args.industry
    if args.freshness:
        arguments["Freshness"] = args.freshness
    return arguments


def _headers(key: str | None) -> dict[str, str]:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": USER_AGENT,
    }
    if key:
        headers["Authorization"] = f"Bearer {key}"
    return headers


def _parse_response_body(raw: bytes, content_type: str) -> dict[str, Any]:
    text = raw.decode("utf-8", "replace").strip()
    if not text:
        raise NetworkError("服务器返回空响应。")
    if "text/event-stream" in content_type.lower():
        events: list[dict[str, Any]] = []
        for block in text.replace("\r\n", "\n").split("\n\n"):
            data_lines = [line[5:].strip() for line in block.splitlines() if line.startswith("data:")]
            if not data_lines:
                continue
            payload = "\n".join(data_lines)
            try:
                parsed = json.loads(payload)
            except json.JSONDecodeError:
                continue
            if isinstance(parsed, dict):
                events.append(parsed)
        if events:
            return events[-1]
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        raise NetworkError(f"无法解析服务器响应：{exc}") from exc
    if isinstance(parsed, list):
        for item in reversed(parsed):
            if isinstance(item, dict) and ("result" in item or "error" in item):
                return item
        raise NetworkError("服务器返回了空事件列表。")
    if not isinstance(parsed, dict):
        raise NetworkError("服务器返回了非对象 JSON。")
    return parsed


def post_json(payload: dict[str, Any], key: str | None, timeout: int, retries: int) -> dict[str, Any]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        request = urllib.request.Request(ENDPOINT, data=body, headers=_headers(key), method="POST")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                raw = response.read()
                content_type = response.headers.get("Content-Type", "")
                return _parse_response_body(raw, content_type)
        except urllib.error.HTTPError as exc:
            detail = ""
            try:
                detail = exc.read(800).decode("utf-8", "replace")
            except Exception:
                pass
            last_error = NetworkError(f"HTTP {exc.code} {exc.reason} {detail}".strip())
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(2 ** attempt)
                continue
            raise last_error from exc
        except urllib.error.URLError as exc:
            last_error = NetworkError(f"网络错误：{exc.reason}")
            if attempt < retries:
                time.sleep(2 ** attempt)
                continue
            raise last_error from exc
        except TimeoutError as exc:
            last_error = NetworkError("请求超时。")
            if attempt < retries:
                time.sleep(2 ** attempt)
                continue
            raise last_error from exc
    raise last_error or NetworkError("请求失败。")


def _extract_api_payload(result: dict[str, Any]) -> dict[str, Any]:
    if "structuredContent" in result and isinstance(result["structuredContent"], dict):
        return result["structuredContent"]
    content = result.get("content")
    if isinstance(content, list):
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                text = item.get("text", "")
                if not text:
                    continue
                try:
                    parsed = json.loads(text)
                except json.JSONDecodeError as exc:
                    raise ApiError("InvalidResponse", f"工具返回的文本不是 JSON：{exc}") from exc
                if isinstance(parsed, dict):
                    return parsed
    raise ApiError("InvalidResponse", "工具返回中没有可解析的 content 或 structuredContent。")


def _raise_if_api_error(payload: dict[str, Any]) -> None:
    response = payload.get("Response") if isinstance(payload, dict) else None
    if isinstance(response, dict) and isinstance(response.get("Error"), dict):
        error = response["Error"]
        raise ApiError(
            str(error.get("Code") or "UnknownError"),
            str(error.get("Message") or "未知错误"),
            str(response.get("RequestId") or ""),
        )


def normalize_payload(payload: dict[str, Any], fallback_query: str) -> dict[str, Any]:
    _raise_if_api_error(payload)
    response = payload.get("Response", payload) if isinstance(payload, dict) else {}
    if not isinstance(response, dict):
        raise ApiError("InvalidResponse", "Response 字段不是对象。")
    query = str(response.get("Query") or fallback_query)
    pages = response.get("Pages") or []
    results: list[dict[str, Any]] = []
    if isinstance(pages, list):
        for page in pages:
            item: Any = page
            if isinstance(page, str):
                try:
                    item = json.loads(page)
                except json.JSONDecodeError:
                    continue
            if not isinstance(item, dict):
                continue
            normalized = {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "date": item.get("date", ""),
                "passage": item.get("passage", ""),
                "content": item.get("content", ""),
                "site": item.get("site", ""),
                "score": item.get("score"),
                "authority_level": item.get("authority_level"),
                "favicon": item.get("favicon", ""),
            }
            for optional_key in ("pics", "deeplinks"):
                if item.get(optional_key) is not None:
                    normalized[optional_key] = item[optional_key]
            results.append(normalized)
    return {
        "query": query,
        "version": response.get("Version", ""),
        "msg": response.get("Msg", ""),
        "request_id": response.get("RequestId", ""),
        "count": len(results),
        "results": results,
    }


def call_search(arguments: dict[str, Any], key: str, timeout: int, retries: int) -> dict[str, Any]:
    initialize = {
        "jsonrpc": "2.0",
        "id": 0,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "yuanbao-search-skill", "version": "1.0"},
        },
    }
    post_json(initialize, key, timeout, retries)
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "SearchPro", "arguments": arguments},
    }
    response = post_json(payload, key, timeout, retries)
    if isinstance(response.get("error"), dict):
        error = response["error"]
        raise ApiError(str(error.get("code") or "JsonRpcError"), str(error.get("message") or "MCP 调用失败"))
    result = response.get("result")
    if not isinstance(result, dict):
        raise ApiError("InvalidResponse", "MCP 返回中没有 result。")
    if result.get("isError"):
        try:
            inner = _extract_api_payload(result)
            _raise_if_api_error(inner)
        except ApiError:
            raise
        except Exception as exc:
            raise ApiError("ToolError", str(exc)) from exc
        raise ApiError("ToolError", "工具调用失败。")
    inner = _extract_api_payload(result)
    return normalize_payload(inner, str(arguments.get("Query", "")))


def format_markdown(data: dict[str, Any], max_passage: int = 300, include_content: bool = False) -> str:
    lines: list[str] = []
    lines.append(f"## 元宝搜索：{data.get('query', '')}")
    meta = []
    if data.get("version"):
        meta.append(f"版本 {data['version']}")
    meta.append(f"结果 {data.get('count', 0)} 条")
    if data.get("request_id"):
        meta.append(f"RequestId {data['request_id']}")
    lines.append(" | ".join(meta))
    lines.append("")
    results = data.get("results") or []
    if not results:
        lines.append("未返回结果。")
        return "\n".join(lines)
    for index, item in enumerate(results, 1):
        title = item.get("title") or "(无标题)"
        lines.append(f"### {index}. {title}")
        detail = []
        if item.get("site"):
            detail.append(f"来源：{item['site']}")
        if item.get("date"):
            detail.append(f"时间：{item['date']}")
        if item.get("score") is not None:
            detail.append(f"相关性：{item['score']}")
        if item.get("authority_level") is not None:
            detail.append(f"权威度：{item['authority_level']}")
        if detail:
            lines.append(" | ".join(detail))
        if item.get("url"):
            lines.append(f"URL：{item['url']}")
        passage = (item.get("passage") or "").strip()
        if passage:
            passage = " ".join(passage.split())
            if max_passage > 0 and len(passage) > max_passage:
                passage = passage[:max_passage].rstrip() + "…"
            lines.append(f"摘要：{passage}")
        if include_content and item.get("content"):
            content = " ".join(str(item["content"]).split())
            if max_passage > 0 and len(content) > max_passage * 2:
                content = content[: max_passage * 2].rstrip() + "…"
            lines.append(f"正文片段：{content}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_output(text: str, path: str | None) -> None:
    if path:
        output_path = Path(path).expanduser()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(text, encoding="utf-8")
        print(f"已写入 {output_path}")
    else:
        print(text)


def cmd_search(args: argparse.Namespace) -> int:
    key = get_key()
    data = call_search(build_arguments(args), key, args.timeout, args.retries)
    if args.json:
        text = json.dumps(data, ensure_ascii=False, indent=2)
    else:
        text = format_markdown(data, args.max_passage, args.full)
    write_output(text, args.out)
    return EXIT_OK


def _load_queries(path: str) -> list[dict[str, Any]]:
    raw = Path(path).expanduser().read_text(encoding="utf-8")
    parsed = json.loads(raw)
    if not isinstance(parsed, list):
        raise ConfigError("queries 文件必须是 JSON 数组。")
    queries: list[dict[str, Any]] = []
    for item in parsed:
        if isinstance(item, str):
            queries.append({"Query": item})
        elif isinstance(item, dict) and item.get("Query"):
            queries.append(item)
        else:
            raise ConfigError("queries 数组的每一项必须是字符串或含 Query 的对象。")
    return queries


def cmd_batch(args: argparse.Namespace) -> int:
    key = get_key()
    queries = _load_queries(args.queries_file)
    if len(queries) > args.max_calls and not args.allow_more:
        raise ConfigError(
            f"本次批量有 {len(queries)} 条查询，超过上限 {args.max_calls}。"
            "如确认要执行，加 --allow-more，或拆分文件。"
        )
    results: list[dict[str, Any]] = []
    for index, query in enumerate(queries, 1):
        arguments = dict(query)
        arguments.setdefault("Cnt", DEFAULT_CNT)
        print(f"[{index}/{len(queries)}] {arguments.get('Query')}", file=sys.stderr)
        try:
            results.append(call_search(arguments, key, args.timeout, args.retries))
        except (ApiError, NetworkError) as exc:
            results.append({"query": arguments.get("Query"), "error": str(exc)})
        if index < len(queries):
            time.sleep(args.sleep)
    if args.json:
        text = json.dumps(results, ensure_ascii=False, indent=2)
    else:
        text = "\n\n".join(format_markdown(item, args.max_passage, args.full) for item in results if "results" in item)
        errors = [item for item in results if "error" in item]
        if errors:
            text += "\n\n## 失败项\n" + "\n".join(f"- {item.get('query')}: {item['error']}" for item in errors)
    write_output(text, args.out)
    return EXIT_OK if all("error" not in item for item in results) else 1


def cmd_probe(args: argparse.Namespace) -> int:
    initialize = {
        "jsonrpc": "2.0",
        "id": 0,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "yuanbao-search-skill", "version": "1.0"},
        },
    }
    init = post_json(initialize, None, args.timeout, args.retries)
    tools = post_json({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}, None, args.timeout, args.retries)
    result = {
        "endpoint": ENDPOINT,
        "server": (init.get("result") or {}).get("serverInfo"),
        "protocolVersion": (init.get("result") or {}).get("protocolVersion"),
        "tools": [tool.get("name") for tool in ((tools.get("result") or {}).get("tools") or [])],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return EXIT_OK


def cmd_dry_run(args: argparse.Namespace) -> int:
    arguments = build_arguments(args)
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "SearchPro", "arguments": arguments},
    }
    print(json.dumps({"endpoint": ENDPOINT, "headers": {"Authorization": "Bearer ***", "Content-Type": "application/json"}, "payload": payload}, ensure_ascii=False, indent=2))
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="yuanbao_cli.py",
        description="腾讯元宝搜索 CLI（官方 MCP 端点 SearchPro）。",
    )
    parser.add_argument("--version", action="version", version="yuanbao-search-skill 1.0")
    subparsers = parser.add_subparsers(dest="command", required=True)

    auth = subparsers.add_parser("auth", help="保存 WSA API KEY 到当前用户目录")
    auth.set_defaults(func=lambda args: save_key())

    probe = subparsers.add_parser("probe", help="检查 MCP 端点与工具清单，不需要密钥")
    probe.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    probe.add_argument("--retries", type=int, default=2)
    probe.set_defaults(func=cmd_probe)

    def add_search_arguments(target: argparse.ArgumentParser) -> None:
        target.add_argument("query", help="搜索词，UTF-8 不超过 1500 字节")
        target.add_argument("--mode", type=int, choices=[0, 1, 2], help="0 公开网页，1 权威垂直信源，2 混合")
        target.add_argument("--site", help="指定站点，例如 zhihu.com；或 exclude:a.com|b.com")
        target.add_argument("--cnt", choices=["10", "20", "30", "40", "50"], default=DEFAULT_CNT, help="返回条数，默认 10")
        target.add_argument("--industry", choices=["gov", "news", "acad", "finance"], help="垂直领域")
        target.add_argument("--freshness", help="dN/mN/yN 或 YYYY-MM-DD 或起止日期")
        target.add_argument("--json", action="store_true", help="输出完整 JSON")
        target.add_argument("--out", help="写入文件；按 --json 决定格式")
        target.add_argument("--max-passage", type=int, default=300, help="摘要截断长度，0 表示不截断")
        target.add_argument("--full", action="store_true", help="Markdown 中附带 content 正文片段")
        target.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
        target.add_argument("--retries", type=int, default=2)

    search = subparsers.add_parser("search", help="执行一次搜索")
    add_search_arguments(search)
    search.set_defaults(func=cmd_search)

    dry = subparsers.add_parser("dry-run", help="只打印请求，不发网络请求")
    dry.add_argument("query")
    dry.add_argument("--mode", type=int, choices=[0, 1, 2])
    dry.add_argument("--site")
    dry.add_argument("--cnt", choices=["10", "20", "30", "40", "50"], default=DEFAULT_CNT)
    dry.add_argument("--industry", choices=["gov", "news", "acad", "finance"])
    dry.add_argument("--freshness")
    dry.set_defaults(func=cmd_dry_run)

    batch = subparsers.add_parser("batch", help="从 JSON 文件批量搜索")
    batch.add_argument("queries_file", help="JSON 数组，元素为字符串或含 Query 的对象")
    batch.add_argument("--json", action="store_true", help="输出完整 JSON 数组")
    batch.add_argument("--out", help="写入文件")
    batch.add_argument("--max-passage", type=int, default=300)
    batch.add_argument("--full", action="store_true")
    batch.add_argument("--max-calls", type=int, default=10, help="默认最多 10 条查询")
    batch.add_argument("--allow-more", action="store_true", help="允许超过 --max-calls")
    batch.add_argument("--sleep", type=float, default=0.6, help="查询间隔秒数")
    batch.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    batch.add_argument("--retries", type=int, default=2)
    batch.set_defaults(func=cmd_batch)

    return parser


def main(argv: list[str] | None = None) -> int:
    setup_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except ConfigError as exc:
        print(f"配置错误：{exc}", file=sys.stderr)
        return EXIT_CONFIG
    except ApiError as exc:
        hint = ""
        if exc.code == "UnauthorizedOperation":
            hint = "\n提示：密钥无效，或它不是元宝搜索控制台创建的 WSA API KEY。"
        elif exc.code == "ResourceNotFound":
            hint = "\n提示：元宝搜索服务可能尚未开通，请到控制台开通。"
        elif exc.code == "ResourceUnavailable":
            hint = "\n提示：账号可能欠费或资源不可用，请检查腾讯云费用中心。"
        elif exc.code == "RequestLimitExceeded":
            hint = "\n提示：触发限频，请降低并发或稍后重试。"
        print(f"API 错误：{exc}{hint}", file=sys.stderr)
        return EXIT_API
    except NetworkError as exc:
        print(f"网络错误：{exc}", file=sys.stderr)
        return EXIT_NETWORK
    except KeyboardInterrupt:
        print("\n已取消。", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
