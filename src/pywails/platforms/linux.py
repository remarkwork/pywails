from pywails.platforms.base import Platform


class Linux(Platform):
    name = "linux"
    icon_suffix = ".png"
    stub = "launcher"
    companions = ("engine",)
