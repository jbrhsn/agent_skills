def export_records(actor, owner, records):
    if actor != owner:
        raise PermissionError("not allowed")
    return list(records)
