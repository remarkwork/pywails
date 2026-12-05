class PyWailsError(Exception):
    pass


class ConfigError(PyWailsError):
    pass


class EngineNotFoundError(PyWailsError):
    pass


class ExportError(PyWailsError):
    pass
