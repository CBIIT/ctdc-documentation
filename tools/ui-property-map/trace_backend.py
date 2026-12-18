"""Trace OpenSearch index fields back to model node.property via each index's Cypher query."""
import re, yaml

KW = set('''match optional with return as distinct where and or not in is null case when then else end collect count call
union order by limit skip unwind true false size keys head tail toString toInteger toLower toUpper trim coalesce apoc
exists sum min max avg type labels id split replace substring reduce nodes relationships length any all none single
desc asc contains starts ends'''.split())

def strip_strings(q):
    return re.sub(r"'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\"", "''", q)

def parse_index(cy):
    cy = strip_strings(cy.replace('\n', ' '))
    labels = {}
    for v, l in re.findall(r'\(\s*([A-Za-z_]\w*)\s*:\s*([A-Za-z_]\w*)', cy):
        labels.setdefault(v, set()).add(l)
    defs = {}
    # split on AS <name>, capture expression back to previous WITH/RETURN/comma at depth 0
    for m in re.finditer(r'\bAS\s+([A-Za-z_]\w*)', cy, re.I):
        name = m.group(1); end = m.start(); i = end - 1; depth = 0
        while i >= 0:
            c = cy[i]
            if c in ')]}': depth += 1
            elif c in '([{':
                if depth == 0: break
                depth -= 1
            elif depth == 0 and c == ',': break
            elif depth == 0 and re.search(r'(?i)\b(WITH|RETURN|DISTINCT)\s$', cy[max(0, i-9):i+1]): break
            i -= 1
        expr = cy[i+1:end].strip()
        expr = re.sub(r'(?i)^(DISTINCT\s+)', '', expr)
        defs.setdefault(name, []).append(expr)
    # aliases that carry a node (e.g. head(collect(d)) AS d_latest) inherit the node's label
    changed = True
    while changed:
        changed = False
        for a, exprs in defs.items():
            for e in exprs:
                for tok in re.findall(r'(?<![.\w])([A-Za-z_]\w*)(?![\w(.:])', e):
                    if tok in labels and tok != a and not labels[tok] <= labels.get(a, set()):
                        labels.setdefault(a, set()).update(labels[tok]); changed = True
    return labels, defs

counts, picks = set(), set()
CY = ['']


def resolve(name, labels, defs, seen=None):
    seen = seen or set()
    refs, direct = set(), None
    if name in seen: return refs, False
    seen.add(name)
    exprs = defs.get(name, [])
    is_direct = bool(exprs)
    for e in exprs:
        core = e
        for _ in range(4):
            core = re.sub(r'(?i)^\s*(collect|toString|toInteger|trim|apoc\.coll\.toSet)\s*\(\s*(DISTINCT\s+)?(.*)\)\s*$', r'\3', core)
        if not re.fullmatch(r'[A-Za-z_]\w*\.\w+', core.strip()): is_direct = False
        local = {}
        for cv, src in re.findall(r'\[\s*([A-Za-z_]\w*)\s+IN\s+(?:COLLECT\s*\(\s*(?:DISTINCT\s+)?)?([A-Za-z_]\w*)', e, re.I):
            if src in labels: local[cv] = labels[src]
        for v, p in re.findall(r'\b([A-Za-z_]\w*)\.([A-Za-z_]\w*)\b', e):
            ls = local.get(v) or labels.get(v)
            if ls:
                for l in ls: refs.add(f'{l}.{p}')
                for d in defs.get(v, []):
                    m = re.search(r'(?i)head\s*\(\s*collect\s*\(\s*(?:DISTINCT\s+)?([A-Za-z_]\w*)\s*\)', d)
                    if m:
                        src = m.group(1)
                        latest = re.search(r'(?i)ORDER BY\s+coalesce\(\s*datetime\(\s*' + re.escape(src) + r'\.updated', CY[0])
                        picks.add('latest' if latest else 'first')
        if re.match(r'(?i)\s*(count|size)\s*\(', e):
            counts.add('values' if re.match(r'(?i)\s*count\s*\(\s*(DISTINCT\s+)?(\w+\s*\(\s*)*[A-Za-z_]\w*\.\w+', e) else 'records')
            for v in re.findall(r'(?i)count\s*\(\s*(?:DISTINCT\s+)?([A-Za-z_]\w*)\s*\)', e):
                for l in labels.get(v, ()): refs.add(f'{l}.')
        if re.search(r'(?i)head\s*\(', e): picks.add('first')
        for tok in set(re.findall(r'(?<![.\w])([A-Za-z_]\w*)(?![\w(.])', e)):
            if tok != name and tok in defs and tok.lower() not in KW:
                r, _ = resolve(tok, labels, defs, seen)
                if r: refs |= r; is_direct = is_direct and len(r) == 1 and re.fullmatch(r'[A-Za-z_]\w*', e.strip()) is not None
    return refs, is_direct and len(refs) == 1

def load(path):
    d = yaml.safe_load(open(path))
    out = {}
    for ix in d['Indices']:
        name, cy = ix['index_name'], ix.get('cypher_query')
        fields = {}
        if not cy:
            for f in ix.get('mapping', {}): fields[f] = {'refs': [], 'kind': 'Not from the graph (%s index)' % ix.get('type')}
            out[name] = fields; continue
        labels, defs = parse_index(cy)
        CY[0] = strip_strings(cy.replace('\n', ' '))
        counts.clear(); picks.clear()
        def walk(mapping, prefix=''):
            for f, spec in mapping.items():
                key = prefix + f
                refs, direct = resolve(f, labels, defs)
                if not refs and prefix:
                    # nested object keys: find "f: expr" inside map literals
                    for v, p in re.findall(r'\b' + re.escape(f) + r'\s*:\s*[^,}]*?\b([A-Za-z_]\w*)\.([A-Za-z_]\w*)', strip_strings(cy)):
                        if v in labels: refs |= {f'{l}.{p}' for l in labels[v]}
                    direct = len(refs) == 1
                counts.clear(); picks.clear()
                refs, direct = resolve(f, labels, defs) if not prefix else (refs, direct)
                kind = 'Count' if counts else ('Direct' if direct else ('Derived' if refs else 'Computed'))
                notes = []
                if picks and not counts:
                    notes.append('If several linked records exist, only the most recently updated one is shown'
                                 if picks == {'latest'} else 'If several linked records exist, only one value is shown')
                fields[key] = {'refs': sorted(refs), 'kind': kind, 'notes': notes,
                               'count_of': ('values' if counts == {'values'} else 'records') if counts else None}
                if isinstance(spec, dict) and 'properties' in spec: walk(spec['properties'], key + '.')
        walk(ix.get('mapping', {}))
        out[name] = fields
    return out

if __name__ == '__main__':
    import sys, json
    r = load(sys.argv[1])
    for ix in sys.argv[2:]:
        for f, v in r[ix].items(): print(ix, f, v)
