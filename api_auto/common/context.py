"""全局上下文：跨接口传递变量（如 token、新建用户 id 等），支持 ${var} 占位符替换。"""


class Context:
    _data = {}

    @classmethod
    def set(cls, key, value):
        cls._data[key] = value

    @classmethod
    def get(cls, key, default=None):
        return cls._data.get(key, default)

    @classmethod
    def update(cls, mapping):
        if mapping:
            cls._data.update(mapping)

    @classmethod
    def clear(cls):
        cls._data.clear()

    @classmethod
    def all(cls):
        return dict(cls._data)

    @classmethod
    def has(cls, key):
        return key in cls._data
