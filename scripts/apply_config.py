#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按配置渲染检索式矩阵与交付字段表，并做配置自检。

用法：
  python apply_config.py --config config/industry_lead_config.yaml --city 宁波
  python apply_config.py --config config/industry_lead_config.yaml --check
退出码：0 = 正常/配置合法；1 = 配置不合规；2 = 用法或读取错误
"""
import argparse
import os
import sys

REQUIRED_BLOCKS = ("product", "domains", "cities", "channels",
                   "mandatory", "exclusions", "fields")


def _parse_scalar(val):
    val = val.strip()
    if val.startswith("{") and val.endswith("}"):
        item = {}
        for part in val[1:-1].split(","):
            if ":" not in part:
                continue
            k, v = part.split(":", 1)
            item[k.strip()] = _parse_scalar(v)
        return item
    if val.startswith("[") and val.endswith("]"):
        return [_parse_scalar(x) for x in val[1:-1].split(",") if x.strip()]
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
        val = val[1:-1]
    return val


def _split_kv(body):
    """按第一个 ': ' 或行尾 ':' 切成 key / value"""
    for i, ch in enumerate(body):
        if ch == ":" and (i + 1 == len(body) or body[i + 1] in " 	"):
            return body[:i].strip(), body[i + 1:].strip()
    return None, None


def _parse_block(lines, i, indent):
    """解析一个缩进块，返回 (对象, 下一个下标)"""
    if i >= len(lines):
        return {}, i
    if lines[i][1].startswith("- "):
        arr = []
        while i < len(lines) and lines[i][0] == indent and lines[i][1].startswith("- "):
            item_body = lines[i][1][2:].strip()
            i += 1
            if not item_body:
                if i < len(lines) and lines[i][0] > indent:
                    obj, i = _parse_block(lines, i, lines[i][0])
                    arr.append(obj)
                else:
                    arr.append(None)
                continue
            k, v = _split_kv(item_body)
            if k is None:
                arr.append(_parse_scalar(item_body))
                continue
            if item_body.startswith("{") and item_body.endswith("}"):
                arr.append(_parse_scalar(item_body))
                continue
            item = {k: _parse_scalar(v) if v else ""}
            # 续行（更深缩进的 key: value）并入同一 item
            while i < len(lines) and lines[i][0] > indent and not lines[i][1].startswith("- "):
                k2, v2 = _split_kv(lines[i][1])
                if k2 is None:
                    break
                if v2:
                    item[k2] = _parse_scalar(v2)
                else:
                    j = i + 1
                    if j < len(lines) and lines[j][0] > lines[i][0]:
                        sub, i = _parse_block(lines, j, lines[j][0])
                        item[k2] = sub
                    else:
                        item[k2] = ""
                i += 1
            arr.append(item)
        return arr, i
    obj = {}
    while i < len(lines) and lines[i][0] == indent:
        body = lines[i][1]
        if body.startswith("- "):
            break
        k, v = _split_kv(body)
        if k is None:
            i += 1
            continue
        if v:
            obj[k] = _parse_scalar(v)
            i += 1
        else:
            j = i + 1
            if j < len(lines) and lines[j][0] > indent:
                sub, i = _parse_block(lines, j, lines[j][0])
                obj[k] = sub
            else:
                obj[k] = ""
                i += 1
    return obj, i


def parse_simple_yaml(text):
    """极简 YAML 解析器：支持本模板用到的子集（缩进映射、- 列表、行内 {} / []）。

    只依赖标准库，避免为一张配置表引入第三方依赖。
    """
    lines = []
    for raw in text.splitlines():
        s = raw.rstrip()
        if not s.strip() or s.strip().startswith("#"):
            continue
        lines.append((len(s) - len(s.lstrip()), s.strip()))
    if not lines:
        return {}
    obj, _ = _parse_block(lines, 0, lines[0][0])
    return obj


def as_list(cfg, key):
    v = cfg.get(key, [])
    return v if isinstance(v, list) else []


def render(cfg, city):
    product = cfg.get("product", {}) or {}
    cats = product.get("categories", []) or []
    specs = product.get("spec_keywords", []) or []
    domains = as_list(cfg, "domains")
    print("== 城市: %s == 应用域网格(%d)" % (city, len(domains)))
    for d in domains:
        keys = [d] + [s for s in specs if s != d]
        print("[%s] 城市=%s 关键词: %s" % (d, city, " ".join(keys + [city])))
    fields = as_list(cfg, "fields")
    print()
    print("== 交付字段(%d 列)==" % len(fields))
    for i, f in enumerate(fields, 1):
        if isinstance(f, dict):
            print("%d %s | %s" % (i, f.get("key", ""), f.get("label", "")))
        else:
            print("%d %s" % (i, f))
    print()
    print("== 必跑渠道(%d)==" % len(as_list(cfg, "mandatory")))
    for c in as_list(cfg, "mandatory"):
        print("- " + str(c))
    return {"domains": len(domains), "fields": len(fields),
            "mandatory": len(as_list(cfg, "mandatory"))}


def check(cfg):
    problems = []

    def ok(msg):
        print("PASS " + msg)

    def bad(msg):
        problems.append(msg)
        print("FAIL " + msg)

    for b in REQUIRED_BLOCKS:
        if b not in cfg or not cfg.get(b):
            bad("缺少必填块: " + b)
        else:
            ok("必填块齐全: " + b)
    if problems:
        return 1

    channels = as_list(cfg, "channels")
    names = set()
    for c in channels:
        if isinstance(c, dict):
            names.add(str(c.get("name", "")))
    for m in as_list(cfg, "mandatory"):
        if str(m) not in names:
            bad("必跑渠道不在渠道池内: " + str(m))
    if not any("必跑渠道" in p for p in problems):
        ok("必跑渠道均在渠道池内（%d/%d）" % (len(as_list(cfg, "mandatory")), len(channels)))

    domains = as_list(cfg, "domains")
    cats = (cfg.get("product", {}) or {}).get("categories", []) or []
    if not domains:
        bad("应用域网格为空")
    else:
        ok("应用域网格无空白（%d 个应用域）" % len(domains))
    for d in domains:
        if cats and d not in cats:
            bad("应用域 %s 不在产品品类词内" % d)
    if not any("不在产品品类词内" in p for p in problems):
        ok("应用域与产品品类词自洽")

    fields = as_list(cfg, "fields")
    if not fields:
        bad("交付字段为空")
    else:
        ok("交付字段齐全（%d 列）" % len(fields))
    for e in as_list(cfg, "exclusions"):
        if not (isinstance(e, dict) and e.get("name") and e.get("test")):
            bad("排除规则缺少可判定条件: " + str(e))
    if not any("排除规则缺少" in p for p in problems):
        ok("排除规则均带可判定条件（%d 条）" % len(as_list(cfg, "exclusions")))
    cities = as_list(cfg, "cities")
    ok("城市网格 %d 个（分层控制深度）" % len(cities))
    print("SUMMARY | domains=%d cities=%d channels=%d fields=%d problems=%d"
          % (len(domains), len(cities), len(channels), len(fields), len(problems)))
    return 1 if problems else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--city", default="")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if not os.path.exists(a.config):
        print("找不到配置文件: " + a.config)
        return 2
    with open(a.config, "r", encoding="utf-8") as fh:
        cfg = parse_simple_yaml(fh.read())
    if a.check:
        return check(cfg)
    city = a.city or ""
    if not city:
        cities = as_list(cfg, "cities")
        city = cities[0].get("name") if cities and isinstance(cities[0], dict) else ""
    if not city:
        print("未指定 --city，且配置里没有城市")
        return 2
    render(cfg, city)
    print()
    print("== 自检 ==")
    rc = check(cfg)
    return rc


if __name__ == "__main__":
    sys.exit(main())
