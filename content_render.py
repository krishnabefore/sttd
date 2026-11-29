"""Safe, zero-dependency Markdown renderer for GeeksforGeeks-style theory articles.

Escapes all raw HTML first, then renders headings (with TOC extraction), fenced code
blocks, pipe tables, callout blockquotes, ordered/unordered lists, and inline code/bold/italic."""
import re
from markupsafe import Markup, escape

_CALLOUT_RE = re.compile(r'^\[!(NOTE|TIP|IMPORTANT|WARNING)\]\s*', re.IGNORECASE)


def _slugify(text):
    slug = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')
    return slug or 'section'


def _inline(text):
    """Escape raw HTML, then render `code`, **bold**, and *italic*."""
    parts = str(escape(text)).split('`')
    out = []
    for i, seg in enumerate(parts):
        if i % 2 == 1:
            out.append(f'<code>{seg}</code>')
        else:
            seg = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', seg)
            seg = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', seg)
            out.append(seg)
    return ''.join(out)


def _is_table_sep(line):
    stripped = line.strip()
    return '|' in stripped and bool(re.fullmatch(r'[\s|:\-]+', stripped)) and '-' in stripped


def _split_row(line):
    row = line.strip()
    if row.startswith('|'):
        row = row[1:]
    if row.endswith('|'):
        row = row[:-1]
    return [cell.strip() for cell in row.split('|')]


def render_article_markdown(markdown_text):
    """Return (Markup_html, toc_list) where toc_list = [{'level': 2|3, 'id': str, 'title': str}]."""
    lines = str(markdown_text or '').replace('\r\n', '\n').replace('\r', '\n').split('\n')
    html = []
    toc = []
    used_ids = {}
    i, n = 0, len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith('```'):
            lang = stripped[3:].strip() or 'text'
            i += 1
            code_lines = []
            while i < n and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            lang_label = escape(lang)
            code_body = escape('\n'.join(code_lines))
            html.append(
                f'<div class="article-code">'
                f'<div class="article-code-lang">{lang_label}</div>'
                f'<pre class="code-block"><code>{code_body}</code></pre>'
                f'</div>'
            )
            continue

        # Headings (## or ###)
        m_head = re.match(r'^(#{2,4})\s+(.+)$', stripped)
        if m_head:
            level = len(m_head.group(1))
            raw_title = m_head.group(2).strip()
            base_id = _slugify(raw_title)
            count = used_ids.get(base_id, 0) + 1
            used_ids[base_id] = count
            anchor = base_id if count == 1 else f'{base_id}-{count}'
            if level <= 3:
                toc.append({'level': level, 'id': anchor, 'title': raw_title})
            html.append(f'<h{level} id="{anchor}">{_inline(raw_title)}</h{level}>')
            i += 1
            continue

        # Pipe table
        if '|' in stripped and i + 1 < n and _is_table_sep(lines[i + 1]):
            headers = _split_row(lines[i])
            i += 2
            rows = []
            while i < n and '|' in lines[i].strip() and lines[i].strip():
                rows.append(_split_row(lines[i]))
                i += 1
            th_html = ''.join(f'<th>{_inline(h)}</th>' for h in headers)
            body_html = ''.join(
                '<tr>' + ''.join(f'<td>{_inline(c)}</td>' for c in r[:len(headers)]) + '</tr>'
                for r in rows
            )
            html.append(
                f'<div class="table-wrap"><table class="article-table">'
                f'<thead><tr>{th_html}</tr></thead><tbody>{body_html}</tbody></table></div>'
            )
            continue

        # Blockquote / Callout
        if stripped.startswith('>'):
            quote_lines = []
            while i < n and lines[i].strip().startswith('>'):
                quote_lines.append(lines[i].strip()[1:].lstrip())
                i += 1
            kind = 'note'
            if quote_lines:
                m_call = _CALLOUT_RE.match(quote_lines[0])
                if m_call:
                    kind = m_call.group(1).lower()
                    quote_lines[0] = quote_lines[0][m_call.end():]
            body = '<br>'.join(_inline(q) for q in quote_lines if q)
            label = kind.upper()
            html.append(
                f'<div class="callout callout-{kind}">'
                f'<div class="callout-title">{label}</div>'
                f'<div>{body}</div></div>'
            )
            continue

        # Unordered list
        if re.match(r'^[-*]\s+', stripped):
            items = []
            while i < n and re.match(r'^[-*]\s+', lines[i].strip()):
                items.append(re.sub(r'^[-*]\s+', '', lines[i].strip()))
                i += 1
            li_html = ''.join(f'<li>{_inline(item)}</li>' for item in items)
            html.append(f'<ul class="article-list">{li_html}</ul>')
            continue

        # Ordered list
        if re.match(r'^\d+\.\s+', stripped):
            items = []
            while i < n and re.match(r'^\d+\.\s+', lines[i].strip()):
                items.append(re.sub(r'^\d+\.\s+', '', lines[i].strip()))
                i += 1
            li_html = ''.join(f'<li>{_inline(item)}</li>' for item in items)
            html.append(f'<ol class="article-list">{li_html}</ol>')
            continue

        # Paragraph
        para_lines = []
        while i < n:
            cur = lines[i].strip()
            if (not cur or cur.startswith('```') or cur.startswith('#')
                    or cur.startswith('>') or re.match(r'^[-*]\s+', cur)
                    or re.match(r'^\d+\.\s+', cur)
                    or ('|' in cur and i + 1 < n and _is_table_sep(lines[i + 1]))):
                break
            para_lines.append(cur)
            i += 1
        html.append(f'<p>{" ".join(_inline(p) for p in para_lines)}</p>')

    return Markup('\n'.join(html)), toc
