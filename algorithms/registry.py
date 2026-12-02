ALGORITHMS = {}  # name -> function(problem) -> SearchResult


def register(name):
    """Decorator: drop a new algorithm file in, decorate it, and the UI picks it up."""
    def wrap(fn):
        ALGORITHMS[name] = fn
        return fn
    return wrap
