#!/usr/bin/env python3
"""
图片新旧对比图生成 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --old-image "老图URL或Base64" --new-image "新图URL或Base64"

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


def execute_task(
    old_image: str,
    new_image: str,
    aspect_ratio: str = "1:1",
    mode: str = "sync"
) -> dict:
    """
    执行图片新旧对比图生成任务

    Args:
        old_image: 第一张图片URL或Base64编码，固定作为「老图」放置左侧（必填）
        new_image: 第二张图片URL或Base64编码，固定作为「新图」放置右侧（必填）
        aspect_ratio: 图片比例，可选 1:1、3:4、4:3、16:9、9:16，默认 1:1
        mode: 调用模式 async 或 sync

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的响应
    """
    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 入参校验与清洗
    old_image = (old_image or "").strip()
    new_image = (new_image or "").strip()
    aspect_ratio = (aspect_ratio or "").strip()

    if not old_image:
        raise ValueError("old_image（老图）不能为空，请提供第一张图片的 URL 或 Base64 编码。")
    if not new_image:
        raise ValueError("new_image（新图）不能为空，请提供第二张图片的 URL 或 Base64 编码。")
    if aspect_ratio not in ("1:1", "3:4", "4:3", "16:9", "9:16"):
        raise ValueError("aspect_ratio 仅支持 1:1、3:4、4:3、16:9、9:16，默认为 1:1。")

    # 3. 构建请求
    url = "https://route.showapi.com/flow/execute/6aa3736a3c51f23f0c00b62a"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体（对应工作流入参：老图/新图/图片比例）
    payload = {
        "old_image": old_image,
        "new_image": new_image,
        "aspect_ratio": aspect_ratio
    }

    # 4. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 5. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 6. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="图片新旧对比图生成 - 执行任务")
    parser.add_argument("--old-image", "-o", required=True,
                        help="第一张图片URL或Base64编码，固定作为「老图」放置左侧")
    parser.add_argument("--new-image", "-n", required=True,
                        help="第二张图片URL或Base64编码，固定作为「新图」放置右侧")
    parser.add_argument("--aspect-ratio", "-a", default="1:1",
                        choices=["1:1", "3:4", "4:3", "16:9", "9:16"],
                        help="图片比例，默认 1:1")
    parser.add_argument("--async", dest="mode", action="store_const",
                        const="async", default="sync", help="使用异步模式")

    args = parser.parse_args()

    result = execute_task(
        old_image=args.old_image,
        new_image=args.new_image,
        aspect_ratio=args.aspect_ratio,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()