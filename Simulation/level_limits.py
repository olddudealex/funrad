"""Explicit signal-level checks; voltage limits are magnitudes, never common mode."""
import math


def validate_limits(limits, block):
    issues = []
    if not isinstance(limits, dict):
        return ['level_limits must be an object']
    for port, rule in limits.items():
        p = block.get_port(port)
        if p is None or not isinstance(rule, dict):
            issues.append(f'Invalid level limit port/rule: {port}')
            continue
        units = ('V_rms', 'V_peak') if p.port_type == 'if' else ('dBm',)
        if rule.get('unit') not in units:
            issues.append(f'{port}: unit must be one of {units}')
        present = [k for k in ('min', 'max') if rule.get(k) is not None]
        if not present:
            issues.append(f'{port}: at least one bound is required')
        for key in present:
            value = rule[key]
            if isinstance(value, bool) or not isinstance(value, (int,float)) or not math.isfinite(value):
                issues.append(f'{port}.{key}: finite number required')
            elif rule.get('unit') != 'dBm' and value < 0:
                issues.append(f'{port}.{key}: voltage magnitude must be nonnegative')
        if len(present)==2 and all(isinstance(rule[k],(int,float)) for k in present) and rule['min'] > rule['max']:
            issues.append(f'{port}: minimum exceeds maximum')
    return issues


def check_level(block, port, signal, rule, origin='configured'):
    evidence = {k: rule[k] for k in ('source', 'conditions', 'note') if k in rule}
    if rule.get('status'): evidence['evidence'] = rule['status']
    unit = rule['unit']
    if signal is None:
        return dict(id=f'{block.block_id}.{port}.{origin}', block=block.instance_name, port=port,
                    unit=unit, value=None, minimum=rule.get('min'), maximum=rule.get('max'),
                    lower_margin=None, upper_margin=None, status='unavailable', origin=origin, **evidence)
    value = signal.power_dbm if unit=='dBm' else 10**(signal.voltage_dbv/20)*(math.sqrt(2) if unit=='V_peak' else 1)
    low = value-rule['min'] if rule.get('min') is not None else None
    high = rule['max']-value if rule.get('max') is not None else None
    status = 'unavailable' if not math.isfinite(value) else ('below minimum' if low is not None and low < -1e-12 else 'above maximum' if high is not None and high < -1e-12 else 'pass')
    return dict(id=f'{block.block_id}.{port}.{origin}', block=block.instance_name,port=port,
                unit=unit,value=value,minimum=rule.get('min'),maximum=rule.get('max'),
                lower_margin=low,upper_margin=high,status=status,origin=origin, **evidence)


def graph_checks(graph):
    checks=[]
    for block in graph.blocks.values():
        def signal_at(port):
            p=block.get_port(port)
            if p.direction=='output': return graph._last_signals.get(block.block_id,{}).get(port)
            conn=graph.get_connection_to(block.block_id,port)
            return graph._last_signals.get(conn.src_block_id,{}).get(conn.src_port_name) if conn else None
        for port,rule in block.level_limits.items():
            checks.append(check_level(block,port,signal_at(port),rule))
        if type(block).__name__=='ADCBlock':
            for port in block.input_ports():
                signal=signal_at(port.name)
                if signal is None and not port.required: continue
                threshold=block.params['minimum_signal_lsb']*2*block.params['full_scale_pm_v']/2**block.params['bits']
                if threshold>0:
                    checks.append(check_level(block,port.name,signal,{'unit':'V_rms','min':threshold},'ADC threshold'))
                checks.append(check_level(block,port.name,signal,{'unit':'V_peak','max':block.params['full_scale_pm_v']},'ADC full scale'))
    return checks
