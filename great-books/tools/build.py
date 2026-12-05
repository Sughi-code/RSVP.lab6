#!/usr/bin/env python3
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'
BOOKS = PUBLIC / 'books'
ORIGIN = json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8'))['origin']
ERAS = json.loads((ROOT / 'data/books.json').read_text(encoding='utf-8'))
SAFE_ID = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
HOME_DESCRIPTION = 'A knowledge base for the Great Books of the Western World - the works that shaped the Western mind. Every entry carries its number in the canon and links to its own book page.'
COPY_NOTE = 'Texts and images on this site are protected: please do not copy or reuse them without permission.'
ERA_LINK_LABELS = {
    'middle-ages': 'Middle Ages',
    'enlightenment': 'Enlightenment',
    'nineteenth-century': '19th century',
    'twentieth-century': '20th century',
}
ROUTE = [
    ('homer-the-odyssey', 'Homecoming and hospitality'),
    ('sophocles-antigone', 'Authority and obligation'),
    ('plato-the-republic', 'What makes a society just?'),
    ('thomas-more-utopia', 'Imagining a different society'),
    ('mary-wollstonecraft-a-vindication-of-the-rights-of-woman', 'Education and citizenship'),
    ('jane-austen-pride-and-prejudice', 'Class and first impressions'),
]


def save(path, text):
    path.write_text(text.rstrip() + '\n', encoding='utf-8', newline='\n')


def book_path(book):
    return f"/books/{book['id']}.html"


def shrink(text, length):
    if len(text) <= length:
        return text
    head = text[:length - 1]
    return head.rsplit(' ', 1)[0].rstrip(' ,—:;') + '…' if ' ' in head else head + '…'


def flattened_books():
    origin = urlsplit(ORIGIN)
    if origin.scheme != 'https' or not origin.hostname or origin.username or origin.path or origin.query or origin.fragment:
        raise ValueError('data/site.json must give an HTTPS origin without a trailing slash')
    books = []
    seen_eras = set()
    seen_books = set()
    for era in ERAS:
        era_id = era['id']
        if not SAFE_ID.fullmatch(era_id) or era_id in seen_eras or not era['books']:
            raise ValueError(f'Invalid, duplicate or empty era: {era_id}')
        seen_eras.add(era_id)
        for book in era['books']:
            book_id = book['id']
            if not SAFE_ID.fullmatch(book_id) or book_id in seen_books:
                raise ValueError(f'Invalid or duplicate book ID: {book_id}')
            seen_books.add(book_id)
            for key in ('title', 'author', 'annotation', 'context'):
                if not book[key].strip():
                    raise ValueError(f'Missing {key}: {book_id}')
            cover = book['cover']
            if not SAFE_ID.fullmatch(cover) or not (PUBLIC / 'img/covers' / f'{cover}.svg').is_file():
                raise ValueError(f'Missing cover for {book_id}: {cover}')
            if 'edition' in book:
                url = urlsplit(book['edition']['url'])
                if url.scheme != 'https' or not url.netloc:
                    raise ValueError(f'Invalid edition link: {book_id}')
            book['number'] = len(books) + 1
            books.append((era, book))
    if len(books) < 10:
        raise ValueError('The catalogue must contain at least ten works')
    return books


def header(home=False):
    prefix = '' if home else '/'
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="shell header-inner">
    <a class="brand" href="/"><img src="/favicon.svg" alt="" width="34" height="34">Great Books</a>
    <nav aria-label="Main navigation">
      <a href="{prefix}#catalogue">Catalogue</a>
      <a href="{prefix}#reading-route">Reading route</a>
    </nav>
  </div>
</header>'''


def footer(show_presence=True):
    presence = '''<p class="presence"><span class="presence-dot" aria-hidden="true"></span>
      Online now <span data-presence>Unavailable</span></p>''' if show_presence else ''
    return f'''<footer class="site-footer">
  <div class="shell footer-inner">
    <a href="/#about">About the catalogue</a>
    <a href="/#analytics">Analytics preferences</a>
    {presence}
  </div>
</footer>'''


def document(title, description, keywords, path, body, schema=None, scripts=(), index=True, raw_title=None):
    canonical = ORIGIN + path
    if index:
        social_title = escape(raw_title or title)
        index_tags = f'''<link rel="canonical" href="{escape(canonical)}">
  <meta property="og:type" content="{'website' if path == '/' else 'article'}">
  <meta property="og:title" content="{social_title}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:url" content="{escape(canonical)}">
  <meta property="og:site_name" content="Great Books">
  <meta property="og:locale" content="en_US">
  <meta property="og:image" content="{escape(ORIGIN)}/img/share.jpg">
  <meta property="og:image:alt" content="Great Books catalogue">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">'''
    else:
        index_tags = '<meta name="robots" content="noindex, follow">'
    schema_json = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c') if schema else ''
    schema_tag = f'<script type="application/ld+json">{schema_json}</script>' if schema else ''
    script_tags = '\n  '.join(f'<script src="/{script}" defer></script>' for script in scripts)
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <meta name="keywords" content="{escape(keywords)}">
  {index_tags}
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/img/favicon-180.png">
  <link rel="stylesheet" href="/css/theme.css">
  <link rel="stylesheet" href="/css/style.css">
  {schema_tag}
  {script_tags}
</head>
<body>
{body}
</body>
</html>'''


def book_row(book):
    title = escape(book['title'])
    author = escape(book['author'])
    return f'''        <li id="work-{book['id']}">
          <a class="book-row" href="{book_path(book)}">
            <span class="book-number" aria-hidden="true">{book['number']:03d}</span>
            <span class="book-title">{title}</span>
            <span class="book-author">{author}</span>
          </a>
        </li>'''


def home(books):
    era_nav = '\n'.join(
        f'        <a data-era-link href="#{era["id"]}">{escape(ERA_LINK_LABELS.get(era["id"], era["title"]))}</a>'
        for era in ERAS
    )
    sections = []
    for era in ERAS:
        rows = '\n'.join(book_row(book) for book in era['books'])
        sections.append(f'''    <section class="era" id="{era['id']}" aria-labelledby="heading-{era['id']}">
      <div class="era-heading">
        <h3 id="heading-{era['id']}">{escape(era['title'])}</h3>
        <p>{escape(era['subtitle'])}</p>
      </div>
      <ol class="book-list" start="{era['books'][0]['number']}">
{rows}
      </ol>
    </section>''')
    by_id = {book['id']: book for _, book in books}
    route = '\n'.join(f'''        <li>
          <a href="{book_path(by_id[key])}">{escape(by_id[key]['title'])}</a>
          <span>{escape(topic)}</span>
        </li>''' for key, topic in ROUTE)
    analytics_forms = '\n'.join(f'''      <form class="analytics-form" data-provider="{key}">
        <div><h3>{name}</h3><p data-provider-status role="status">Not configured</p></div>
        <label><input type="checkbox" disabled> Allow {name}</label>
      </form>''' for key, name in (('google','Google Analytics'), ('yandex','Yandex Metrica')))
    body = f'''{header(home=True)}
<main class="shell" id="main" tabindex="-1">
  <section class="intro">
    <div>
      <h1>Great Books of<br class="intro-break"> the Western tradition</h1>
      <p class="lead">At the heart of a classical Western education stands the Western canon — the Great Books of the Western World, the foundational works of literature, philosophy, science and politics that shaped the European and American intellectual tradition. This site is a deep catalogue and knowledge base for those {len(books)} works: every entry carries its number in the general list and links to its own book page, where you can open the full card of the work.</p>
      <p class="presence"><span class="presence-dot" aria-hidden="true"></span>
        Online now <span data-presence>Unavailable</span>
        <a class="presence-settings" href="#analytics">Analytics preferences</a></p>
    </div>
    <img class="intro-cover" src="/img/covers/book.svg" width="480" height="300" alt="">
  </section>
  <section id="catalogue" aria-labelledby="catalogue-heading">
    <div class="catalogue-head">
      <h2 id="catalogue-heading">Catalogue</h2>
      <label id="search-box" class="search" hidden>Search by author or title
        <input id="book-search" type="search" placeholder="e.g. Austen or Utopia" autocomplete="off"></label>
    </div>
    <nav class="era-nav" aria-label="Jump to an era">
{era_nav}
    </nav>
    <p id="search-result" class="search-result" role="status" hidden></p>
{chr(10).join(sections)}
  </section>
  <section class="info-panel" id="reading-route" aria-labelledby="reading-heading">
    <h2 id="reading-heading">A first reading route</h2>
    <p>Six works for a discussion of home, justice and the rules we live by.</p>
    <ol class="reading-route">
{route}
    </ol>
  </section>
  <section class="info-panel" id="about" aria-labelledby="about-heading">
    <h2 id="about-heading">About the catalogue</h2>
    <p>This project is a knowledge base for the Western canon — the Great Books of the Western World whose influence formed the European and American intellectual tradition. The numbers follow the catalogue order. The
      <a href="https://www.sjc.edu/academic-programs/undergraduate/great-books-reading-list">St. John’s College reading list</a>
      provides a point of comparison.</p>
    <p>The SVG illustrations depict themes from the works. Some are shared across several books.</p>
    <p>{COPY_NOTE}</p>
  </section>
  <section class="info-panel" id="analytics" aria-labelledby="analytics-heading">
    <h2 id="analytics-heading">Analytics preferences</h2>
    <p>External analytics are optional. The online count uses a session cookie to count active browsers.</p>
    <div class="analytics-grid">
{analytics_forms}
    </div>
    <noscript><p>Analytics preferences require JavaScript.</p></noscript>
  </section>
</main>
{footer(False)}'''
    schema = {'@context': 'https://schema.org', '@type': 'WebSite', 'url': ORIGIN + '/',
              'name': 'Great Books', 'description': HOME_DESCRIPTION, 'inLanguage': 'en'}
    return document('Great Books | The Western tradition', HOME_DESCRIPTION,
                    'Great Books, Western literature, philosophy, history, reading list', '/', body, schema,
                    ('js/catalogue.js', 'js/presence.js', 'site-config.js', 'js/analytics.js'))


def book_page(era, book, previous, following):
    title, author = escape(book['title']), escape(book['author'])
    era_title = escape(era['title'])
    subtitle = f"<p class=\"subtitle\">{escape(book['subtitle'])}</p>" if book.get('subtitle') else ''
    facts = [('Original title', book.get('originalTitle')), ('Date', book.get('date')), ('Genre', book.get('genre'))]
    facts_items = ''.join(f'<div><dt>{label}</dt><dd>{escape(value)}</dd></div>' for label, value in facts if value)
    bibliography = ''
    if book.get('edition'):
        edition = book['edition']
        bibliography = f'''    <section class="prose-section" aria-labelledby="edition-title">
      <h2 id="edition-title">Read the work</h2>
      <p><a href="{escape(edition['url'])}">{escape(edition['label'])}</a></p>
    </section>
    <section class="prose-section" aria-labelledby="discussion-title">
      <h2 id="discussion-title">Discussion question</h2>
      <p>{escape(book['question'])}</p>
    </section>'''
    after = ''.join(
        f'<a href="{book_path(other)}"><span>{direction}</span><strong>{escape(other["title"])}</strong></a>'
        for direction, other in (('Previous book', previous), ('Next book', following)) if other
    )
    spoiler = '' if book.get('edition') else '<p class="subtitle">The annotation may reveal plot details.</p>'
    cover = escape(book['cover'])
    body = f'''{header()}
<main class="shell book-main" id="main" tabindex="-1">
  <nav class="breadcrumbs" aria-label="Breadcrumb">
    <a href="/#catalogue">Catalogue</a><span aria-hidden="true">/</span>
    <a href="/#{era['id']}">{era_title}</a>
  </nav>
  <article>
    <header class="book-heading">
      <div>
        <p class="byline">{author} <span>·</span> No. {book['number']}</p>
        <h1>{title}</h1>
        {subtitle}
        {f'<dl class="facts">{facts_items}</dl>' if facts_items else ''}
      </div>
      <img class="book-cover" src="/img/covers/{cover}.svg" alt="" width="480" height="300">
    </header>
    <section class="prose-section" aria-labelledby="annotation-title">
      <h2 id="annotation-title">Annotation</h2>
      {spoiler}
      <p data-copy-limit>{escape(book['annotation'])}</p>
    </section>
    <section class="prose-section" aria-labelledby="context-title">
      <h2 id="context-title">Historical context</h2>
      <p data-copy-limit>{escape(book['context'])}</p>
    </section>
{bibliography}
    <p id="copy-status" class="copy-status" role="status" hidden></p>
    <p class="copy-note">{COPY_NOTE}</p>
  </article>
  <nav class="book-pager" aria-label="More books">{after}</nav>
  <p class="back-link"><a href="/#work-{book['id']}">Back to this entry in the catalogue</a></p>
</main>
{footer()}'''
    work_title = book['title']
    if len(f'{work_title} — {book["author"]} | Great Books') <= 70:
        tab_title = f'{work_title} — {book["author"]} | Great Books'
    else:
        tab_title = f'{work_title} | Great Books'
    description = shrink(f'{work_title} by {book["author"]}. {book["annotation"]}', 160)
    schema = {'@context': 'https://schema.org', '@type': 'Book', 'name': work_title,
              'description': book['annotation'], 'url': ORIGIN + book_path(book)}
    if book['author'] != 'Unknown Author':
        schema['author'] = [{'@type': 'Person', 'name': name} for name in re.split(r', | and ', book['author'])]
    return document(tab_title, description, f'{work_title}, {book["author"]}, {era["title"]}, Great Books',
                    book_path(book), body, schema, ('js/copy.js', 'js/presence.js', 'site-config.js', 'js/analytics.js'),
                    raw_title=f'{work_title} — {book["author"]}')


def error_page():
    body = f'''{header()}
<main class="shell error-main" id="main" tabindex="-1">
  <p class="error-code">404</p>
  <h1>Page not found</h1>
  <p class="lead">The page may have moved. You can return to the catalogue to find a work.</p>
  <p><a class="button" href="/">Return to the catalogue</a></p>
  <div id="redirect-control" hidden>
    <p>Returning automatically in 20 seconds.</p>
    <button class="quiet-button" id="cancel-redirect" type="button">Stay on this page</button>
  </div>
  <p id="redirect-status" role="status"></p>
</main>
{footer(False)}'''
    return document('Page not found | Great Books', 'Return to the Great Books catalogue to find a work.',
                    'Great Books, catalogue, page not found', '/404.html', body, scripts=('js/error-page.js',), index=False)


def build():
    books = flattened_books()
    rendered = {book['id']+'.html': book_page(era, book, books[i-1][1] if i else None,
                                             books[i+1][1] if i+1 < len(books) else None)
                for i, (era, book) in enumerate(books)}
    BOOKS.mkdir(exist_ok=True)
    for name, text in rendered.items():
        save(BOOKS / name, text)
    for old in BOOKS.glob('*.html'):
        if old.name not in rendered:
            old.unlink()
    save(PUBLIC / 'index.html', home(books))
    save(PUBLIC / '404.html', error_page())
    save(PUBLIC / 'robots.txt', f'User-agent: *\nDisallow: /api/\nSitemap: {ORIGIN}/sitemap.xml')
    sitemap = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for path in ['/', *(book_path(book) for _, book in books)]:
        ET.SubElement(ET.SubElement(sitemap, 'url'), 'loc').text = ORIGIN + path
    ET.indent(sitemap)
    save(PUBLIC / 'sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(sitemap, encoding='unicode'))
    print(f'Built the catalogue, {len(books)} book pages and the 404 page.')


if __name__ == '__main__':
    build()
