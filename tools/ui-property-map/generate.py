#!/usr/bin/env python3
"""Build ui-property-map/ui-property-map.csv: where every value on the CTDC portal comes from.

Each row of ui-property-map/ui-elements.yaml names something the UI shows and the GraphQL field that
feeds it. This script follows that field through the backend query specs to an OpenSearch index field,
then through the index's Cypher query to the model node and property, and checks the property against
the model. It exits 1 if any GraphQL field, index field, or model property can no longer be found.

Usage:
  python3 tools/ui-property-map/generate.py --ui ../crdc-ctdc-ui --backend ../crdc-ctdc-backend \\
      --model ../ctdc-model --ui-version 1.7.0.1 --backend-version 3.0.0.8
"""
import argparse, csv, json, os, re, subprocess, sys
import yaml
sys.path.insert(0, os.path.dirname(__file__))
import trace_backend as tb

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
MAP = os.path.join(ROOT, 'ui-property-map')
# Resolvers written in Java rather than declared in the query specs: root -> (index, path prefix)
JAVA_RESOLVERS = {'publicationInfo': ('study', 'publications')}
# Config files for routed pages (the old programData.js and programDetailData.js are not routed)
ROUTED_CONFIGS = {'dashTemplate.js', 'dashboardTabData.js', 'studiesData.js', 'studyDetailData.js', 'participantDetailData.js',
                  'fileCentricCartWorkflowData.js', 'programDetailsData.js'}
SYSTEM_FIELDS = {'uuid', 'node', 'id', 'created', 'updated'}
COLUMNS = ['Page', 'Section', 'Display Label', 'Shown by Default', 'Value Source', 'Model Node', 'Model Property',
           'Notes', 'GraphQL Field', 'OpenSearch Index', 'Index Field', 'UI Source']


def load_specs(be):
    y = os.path.join(be, 'src/main/resources/yaml')
    facet, glob, single = {}, {}, {}
    for q in yaml.safe_load(open(os.path.join(y, 'facet_search_es.yml')))['queries']:
        for r in q.get('returnFields') or []: facet[r['name']] = r
    for fn in ('global_search_es.yml', 'public_global_search_es.yml'):
        for q in yaml.safe_load(open(os.path.join(y, fn)))['queries']:
            glob[q['name']] = {r['name']: r for r in q.get('returnFields') or []}
    for q in yaml.safe_load(open(os.path.join(y, 'single_search_es.yml')))['queries']:
        single[q['name']] = q
    return facet, glob, single, tb.load(os.path.join(y, 'es_indices_ctdc.yml'))


def load_model(md):
    m = yaml.safe_load(open(os.path.join(md, 'model-desc/ctdc_model_file.yaml')))
    return m.get('Version'), {n: set(v.get('Props') or []) for n, v in m['Nodes'].items()}


def to_index(gql, specs):
    """GraphQL path -> (index, index field or None, kind hint, problem)."""
    facet, glob, single, _ = specs
    parts = gql.split('.')
    root = parts[0]
    if root == 'searchParticipants':
        r = facet.get(parts[1])
        if not r: return None, None, None, f'{parts[1]} is not in facet_search_es.yml'
        f = r['filter']; field = f.get('selectedField')
        if f.get('nestedPath'): field = f['nestedPath'] + '.' + field
        kind = 'count' if r['result']['type'] in ('int',) or f['type'] == 'sub_aggregation' else 'facet'
        if r['result']['type'] == 'group_count' and parts[1].startswith(('participantCount', 'dataFileCount')): kind = 'chart'
        if f['type'] == 'sub_aggregation':
            return r['index'][0], [field, f.get('subAggSelectedField')], 'chart', None
        return r['index'][0], [field], kind, None
    if root in ('globalSearch', 'publicGlobalSearch'):
        r = glob.get(root, {}).get(parts[1])
        if not r: return None, None, None, f'{root}.{parts[1]} is not in the global search spec'
        return r['index'][0], ['.'.join(parts[2:])], 'value', None
    if root in JAVA_RESOLVERS:
        ix, prefix = JAVA_RESOLVERS[root]
        return ix, [prefix + '.' + '.'.join(parts[1:])], 'value', None
    q = single.get(root)
    if not q: return None, None, None, f'{root} is not in single_search_es.yml'
    return q['index'][0], (['.'.join(parts[1:])] if len(parts) > 1 else None), 'value', None


def main():
    ap = argparse.ArgumentParser()
    for a in ('ui', 'backend', 'model'): ap.add_argument('--' + a, required=True)
    ap.add_argument('--ui-version', required=True); ap.add_argument('--backend-version', required=True)
    a = ap.parse_args()
    specs = load_specs(a.backend); indices = specs[3]
    model_version, nodes = load_model(a.model)
    elements = yaml.safe_load(open(os.path.join(MAP, 'ui-elements.yaml')))
    # GraphQL fields the UI actually selects (drift check on the UI side)
    ui_json = os.path.join('/tmp', 'ui-elements-extract.json')
    selected, new_elements = None, []
    try:
        subprocess.run(['node', os.path.join(HERE, 'extract_ui.mjs'), os.path.join(a.ui, 'src/bento'), ui_json],
                       check=True, capture_output=True, cwd=HERE)
        ex = json.load(open(ui_json))
        # config-driven columns, facets and charts that ui-elements.yaml does not list yet
        listed = {(e['ui'].split(':')[0], e['label']) for e in elements}
        for e in ex['elements']:
            o = e['own']; label = o.get('header') or o.get('label') or o.get('title')
            if e['file'] not in ROUTED_CONFIGS or not label: continue
            if not ('display' in o or 'apiForFiltering' in o or 'dataName' in o): continue
            if ('src/bento/' + e['file'], label) not in listed:
                new_elements.append(f"src/bento/{e['file']}:{e['line']} '{label}' ({o.get('dataField') or o.get('datafield') or o.get('dataName')})")
        selected = set()
        for qs in ex['queries'].values():
            for q in qs:
                if 'root' not in q: continue
                selected.add(q['root'])
                for fl in q['fields']: selected.add(q['root'] + '.' + fl['path'])
    except Exception as e:
        print('note: UI query check skipped:', str(e)[:120], file=sys.stderr)
    problems, out = [], []
    for el in elements:
        gql = el.get('graphql'); notes = [n for n in [el.get('note')] if n]
        row = dict(zip(COLUMNS, [el['page'], el['section'], el['label'], el.get('shown', 'Yes'), '', '', '', '', gql or '', '', '', el['ui']]))
        refs, kinds, extra, count_of = [], [], [], []
        if gql:
            if selected is not None and gql not in selected and gql.split('.')[0] != 'searchParticipants':
                problems.append(f"{el['page']} / {el['label']}: {gql} is not selected by any UI query")
            ix, fields, hint, err = to_index(gql, specs)
            if err: problems.append(f"{el['page']} / {el['label']}: {err}")
            row['OpenSearch Index'] = ix or ''
            if ix and fields:
                row['Index Field'] = ', '.join(fields)
                for f in fields:
                    info = indices.get(ix, {}).get(f)
                    if info is None:
                        problems.append(f"{el['page']} / {el['label']}: {ix}.{f} is not in es_indices_ctdc.yml"); continue
                    refs += [r for r in info['refs'] if r not in refs]; kinds.append(info['kind']); count_of.append(info.get('count_of'))
                    if el.get('auto_notes', True): extra += info.get('notes', [])
            elif ix:
                kinds.append('Count')  # whole result set summarized by the page (counts per group)
            if hint in ('count',): kinds = ['Count']
            if hint == 'chart' and el.get('auto_notes', True) and not el.get('note'): notes.append('Counts per value')
        refs = [r for r in refs if r.split('.', 1)[1] not in SYSTEM_FIELDS]
        for r in refs:
            n, p = r.split('.', 1)
            if 'Count' in kinds: break  # count filters, not displayed values
            if n not in nodes or (p and p not in nodes[n]):
                problems.append(f"{el['page']} / {el['label']}: {r} is not a property in model {model_version}")
        known = el.get('known_issue')
        if known:
            notes.append('Known issue: ' + known)
            problems = [p for p in problems if not p.startswith(f"{el['page']} / {el['label']}:")]
        if el.get('ui_computed'):
            src = 'Computed in the UI'; notes.insert(0, el['ui_computed'])
        elif 'Count' in kinds:
            src = 'Count'
        elif kinds and all(k == 'Computed' for k in kinds):
            src = 'Calculated in the backend'
        elif kinds and all(k == 'Direct' for k in kinds) and len(refs) == 1:
            src = 'Model property'
        elif refs:
            src = 'Derived from model properties'
        else:
            src = 'Not from the model'
        row['Value Source'] = src
        if src == 'Count' and hint != 'count':
            if count_of and all(c == 'values' for c in count_of):
                if el.get('auto_notes', True): notes.append('Number of distinct values')
            else:
                refs = [r.split('.')[0] + '.' for r in refs]  # record counts: the node matters, not each property read
        refs = list(dict.fromkeys(refs))
        row['Notes'] = '; '.join(dict.fromkeys(notes + extra))
        row['Model Node'] = '; '.join(dict.fromkeys(r.split('.')[0] for r in refs))
        row['Model Property'] = '; '.join(p for p in (r.split('.', 1)[1] for r in refs) if p)
        if src == 'Count' and refs and not row['Model Property'] and el.get('auto_notes', True):
            row['Notes'] = '; '.join(filter(None, ['Number of ' + ' and '.join(row['Model Node'].split('; ')) + ' records', row['Notes']]))
        if hint == 'count' and el.get('auto_notes', True):
            row['Notes'] = '; '.join(filter(None, ['Number of distinct values', row['Notes']]))
        out.append(row)
    with open(os.path.join(MAP, 'ui-property-map.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS); w.writeheader(); w.writerows(out)
    # stamp the sources into the README
    readme = os.path.join(MAP, 'README.md')
    t = open(readme, encoding='utf-8').read()
    stamp = (f"<!-- sources -->\n| Source | Version |\n|---|---|\n| `CBIIT/crdc-ctdc-ui` | `{a.ui_version}` |\n"
             f"| `CBIIT/crdc-ctdc-backend` | `{a.backend_version}` |\n| `CBIIT/ctdc-model` (`prod`) | `{model_version}` |\n"
             f"| Rows | {len(out)} |\n<!-- /sources -->")
    t = re.sub(r'<!-- sources -->.*?<!-- /sources -->', stamp, t, flags=re.S)
    open(readme, 'w', encoding='utf-8').write(t)
    for n in new_elements: problems.append('UI element not in ui-elements.yaml: ' + n)
    for p in problems: print('PROBLEM:', p)
    print(f'{len(out)} rows written; {len(problems)} problem(s)')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
