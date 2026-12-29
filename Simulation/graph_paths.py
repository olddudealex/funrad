"""Infer dedicated LO branches from mixer connections, without role metadata."""
def lo_branch_ids(document):
    blocks = {b['id']: b for b in document['blocks']}
    incoming = {}
    outgoing = {}
    for c in document['connections']:
        incoming.setdefault(c['dst_block'], []).append(c)
        outgoing.setdefault(c['src_block'], []).append(c['dst_block'])
    def ancestors(starts):
        found = set()
        todo = list(starts)
        while todo:
            bid = todo.pop()
            if bid in found: continue
            found.add(bid)
            todo.extend(c['src_block'] for c in incoming.get(bid, []) if c['dst_port'] != 'lo_in')
        return found
    lo_starts = [c['src_block'] for c in document['connections'] if c['dst_port']=='lo_in']
    rf_starts = [c['src_block'] for c in document['connections'] if c['dst_port']=='rf_in' and blocks[c['dst_block']]['type']=='MixerBlock']
    shared = ancestors(rf_starts)
    found = ancestors(lo_starts) - shared
    todo = list(found)
    while todo:
        for bid in outgoing.get(todo.pop(), []):
            if bid not in found and bid not in shared and blocks[bid]['type'] != 'MixerBlock':
                found.add(bid); todo.append(bid)
    return found
