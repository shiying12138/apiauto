"""轻量 JSON 路径提取：支持点号路径，如 data.token / data.items.0.id。"""


def extract_by_path(obj, path):
    """按点号路径从 dict/list 中取值，取不到返回 None。"""
    if not path:
        return obj
    cur = obj
    for seg in path.split("."):
        if cur is None:
            return None
        if isinstance(cur, list):
            try:
                cur = cur[int(seg)]
            except (ValueError, IndexError):
                return None
        elif isinstance(cur, dict):
            cur = cur.get(seg)
        else:
            return None
    return cur


def extract(resp_body, extract_map):
    """从响应体按 {变量名: 路径} 提取，返回 dict。"""
    result = {}
    for var, path in (extract_map or {}).items():
        result[var] = extract_by_path(resp_body, path)
    return result
