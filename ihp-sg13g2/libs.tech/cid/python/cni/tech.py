"""The technology a parametric cell reads."""


class TechImpl:
    """What a technology is a kind of."""


class Tech:
    _by_name = {}

    @classmethod
    def register(cls, tech):
        cls._by_name[tech.name()] = tech

    @classmethod
    def get(cls, name):
        return cls._by_name[name]
