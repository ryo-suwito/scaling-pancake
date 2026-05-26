def pipe(*fns):
    def runner(value):
        for fn in fns:
            value = fn(value)
        return value
    return runner
