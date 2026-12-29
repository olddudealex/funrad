"""Port-aware limits placed on the actual signal checkpoint in budget plots."""
import math


def budget_limit_overlays(document, checks, rows):
    blocks = {b['id']: b for b in document['blocks']}
    destinations = {(c['dst_block'], c['dst_port']): (c['src_block'], c['src_port']) for c in document['connections']}
    result = []
    for check in checks:
        owner = next((bid for bid in blocks if check['id'].startswith(bid + '.')), None)
        if owner is None:
            continue
        port = check['port']
        is_input = (owner, port) in destinations
        checkpoint = destinations.get((owner, port), (owner, port))
        for index, row in enumerate(rows):
            if checkpoint != (row['block_id'], row.get('port')):
                continue
            for bound, key in [('min', 'minimum'), ('max', 'maximum')]:
                value = check.get(key)
                if value is None:
                    continue
                if row['unit'] == 'dBm' and check['unit'] == 'dBm':
                    y = value
                elif row['unit'] == 'dBV' and check['unit'] in ('V_rms', 'V_peak'):
                    # Zero voltage is -infinity dBV: no finite line can represent it.
                    if value <= 0:
                        continue
                    rms = value / math.sqrt(2) if check['unit'] == 'V_peak' else value
                    y = 20 * math.log10(rms)
                else:
                    continue
                side = 'Input' if is_input else 'Output'
                result.append(dict(index=index, x=index + (.13 if is_input else -.13), y=y,
                                   side=side, bound=bound,
                                   label=f"{check['block']} {port} · {side.lower()} {bound}: {value:g} {check['unit']} ({check['origin']})"))
    return result
