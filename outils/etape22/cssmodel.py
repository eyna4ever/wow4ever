"""Modèle CSS minimal (tinycss2) pour l'étape 22 : règles aplaties avec leur contexte @media."""
import tinycss2

def parse_rules(text, ctx=()):
    out = []
    for node in tinycss2.parse_stylesheet(text, skip_comments=True, skip_whitespace=True):
        if node.type == 'qualified-rule':
            sel = tinycss2.serialize(node.prelude).strip()
            decls = []
            for d in tinycss2.parse_blocks_contents(node.content, skip_comments=True, skip_whitespace=True):
                if d.type == 'declaration':
                    decls.append((d.lower_name if not d.name.startswith('--') else d.name, tinycss2.serialize(d.value).strip(), d.important))
            out.append({'ctx': ctx, 'sel': sel, 'decls': decls})
        elif node.type == 'at-rule':
            kw = node.lower_at_keyword
            pre = tinycss2.serialize(node.prelude).strip()
            if kw in ('media', 'supports') and node.content is not None:
                out += parse_rules(tinycss2.serialize(node.content), ctx + (f'@{kw} {pre}',))
            else:
                out.append({'ctx': ctx, 'at': f'@{kw} {pre}', 'raw': node.serialize()})
    return out
