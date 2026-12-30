from service.limits import limit


def accepts(size_mb):
    return size_mb <= limit("max_upload_mb")
