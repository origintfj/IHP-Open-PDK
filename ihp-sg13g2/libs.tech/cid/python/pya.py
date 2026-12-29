"""The little of KLayout's Python API that IHP's sg13_tech.py asks for: it
finds no technology of KLayout's, and says what it warns of."""

import sys


class Logger:
    @staticmethod
    def warn(what):
        print(what, file=sys.stderr)


class Technology:
    @staticmethod
    def technology_names():
        return []
