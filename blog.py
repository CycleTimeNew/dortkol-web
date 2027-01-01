"""Blog for the static site: posts written as Markdown, one file per language.

  posts/blog.json          per language: the blog's title and description.
                           A language gets a blog only if it is listed here.
  posts/<slug>/<lang>.md   one post in one language. Front matter:
                             ---
                             title: ...
                             description: ...      (one or two sentences)
                             date: 2026-12-20
                             updated: 2026-12-21   (optional)
                             slug: address-in-this-language   (optional; default: folder name)
                             draft: true           (optional; not published)
                             keywords: a, b, c     (optional, comma list -> BlogPosting.keywords)
                             section: United States (optional -> visible badge, articleSection)
                             country: US           (optional; US, DE, CH, GB or CA -> country hub)
                             ---
                           then the text in Markdown (## and ### headings,
                           paragraphs, - and 1. lists, > quotes, **bold**,
                           *italic*, [links](https://...), `code`, --- rules).

Tables use the usual pipes: a head row, a |---|---| row, then one row per line.
A line `[table: What it shows]` just above gives the table its caption.

Output, made by build.py: blog/ (English) and <lang>/blog/ with an index page,
one folder per post and feed.xml (RSS), plus sitemap.xml and robots.txt for the
whole site. A post dated in the future is published by the first build on or
after its date. This file is the same in every Dörtkol site: change it in one
and copy it to the others.
"""
import datetime, html, json, os, re, shutil, struct

POSTS = "posts"

# lang: (blog, more posts, updated, blog title, blog description)  {name} = the site's name
UI49 = {
    "en": ("Blog", "More posts", "Updated", "{name} Blog", "News, tips and guides about {name}."),
    "tr": ("Blog", "Diğer yazılar", "Güncelleme", "{name} Blogu", "{name} hakkında haberler, ipuçları ve rehberler."),
    "de": ("Blog", "Weitere Beiträge", "Aktualisiert", "{name} Blog", "Neuigkeiten, Tipps und Anleitungen zu {name}."),
    "fr": ("Blog", "Autres articles", "Mis à jour", "Le blog {name}", "Actualités, conseils et guides sur {name}."),
    "es": ("Blog", "Más artículos", "Actualizado", "Blog de {name}", "Novedades, consejos y guías sobre {name}."),
    "it": ("Blog", "Altri articoli", "Aggiornato", "Blog di {name}", "Novità, consigli e guide su {name}."),
    "pt": ("Blog", "Mais artigos", "Atualizado", "Blog de {name}", "Novidades, dicas e guias sobre {name}."),
    "nl": ("Blog", "Meer artikelen", "Bijgewerkt", "Blog van {name}", "Nieuws, tips en handleidingen over {name}."),
    "sv": ("Blogg", "Fler inlägg", "Uppdaterad", "{name} blogg", "Nyheter, tips och guider om {name}."),
    "da": ("Blog", "Flere indlæg", "Opdateret", "Blog om {name}", "Nyheder, tips og guides om {name}."),
    "nb": ("Blogg", "Flere innlegg", "Oppdatert", "{name}-bloggen", "Nyheter, tips og veiledninger om {name}."),
    "fi": ("Blogi", "Lisää artikkeleita", "Päivitetty", "{name}-blogi", "Uutisia, vinkkejä ja oppaita: {name}."),
    "pl": ("Blog", "Więcej wpisów", "Zaktualizowano", "Blog {name}", "Nowości, porady i poradniki: {name}."),
    "cs": ("Blog", "Další články", "Aktualizováno", "Blog {name}", "Novinky, tipy a návody: {name}."),
    "sk": ("Blog", "Ďalšie články", "Aktualizované", "Blog {name}", "Novinky, tipy a príručky: {name}."),
    "hu": ("Blog", "További cikkek", "Frissítve", "{name} blog", "Hírek, tippek és útmutatók: {name}."),
    "ro": ("Blog", "Alte articole", "Actualizat", "Blogul {name}", "Noutăți, sfaturi și ghiduri despre {name}."),
    "bg": ("Блог", "Още статии", "Актуализирано", "Блогът на {name}", "Новини, съвети и ръководства за {name}."),
    "el": ("Ιστολόγιο", "Περισσότερα άρθρα", "Ενημερώθηκε", "Ιστολόγιο {name}", "Νέα, συμβουλές και οδηγοί: {name}."),
    "uk": ("Блог", "Інші статті", "Оновлено", "Блог {name}", "Новини, поради та посібники: {name}."),
    "ru": ("Блог", "Другие статьи", "Обновлено", "Блог {name}", "Новости, советы и руководства: {name}."),
    "hr": ("Blog", "Više članaka", "Ažurirano", "{name} blog", "Novosti, savjeti i vodiči: {name}."),
    "sr": ("Блог", "Још чланака", "Ажурирано", "{name} блог", "Вести, савети и водичи: {name}."),
    "sl": ("Blog", "Več člankov", "Posodobljeno", "Blog {name}", "Novice, nasveti in vodniki: {name}."),
    "lt": ("Tinklaraštis", "Daugiau įrašų", "Atnaujinta", "{name} tinklaraštis", "Naujienos, patarimai ir gidai: {name}."),
    "lv": ("Emuārs", "Citi raksti", "Atjaunināts", "{name} emuārs", "Jaunumi, padomi un ceļveži: {name}."),
    "et": ("Blogi", "Veel postitusi", "Uuendatud", "{name} blogi", "Uudised, nõuanded ja juhendid: {name}."),
    "ar": ("المدونة", "مقالات أخرى", "آخر تحديث", "مدونة {name}", "أخبار ونصائح وأدلة حول {name}."),
    "he": ("בלוג", "מאמרים נוספים", "עודכן", "הבלוג של {name}", "חדשות, טיפים ומדריכים על {name}."),
    "fa": ("وبلاگ", "نوشته‌های دیگر", "به‌روزرسانی", "وبلاگ {name}", "اخبار، نکته‌ها و راهنماهای {name}."),
    "ur": ("بلاگ", "مزید مضامین", "تازہ کاری", "{name} بلاگ", "{name} کے بارے میں خبریں، مشورے اور رہنمائی۔"),
    "hi": ("ब्लॉग", "और लेख", "अपडेट किया गया", "{name} ब्लॉग", "{name} से जुड़ी ख़बरें, सुझाव और गाइड।"),
    "bn": ("ব্লগ", "আরও লেখা", "হালনাগাদ", "{name} ব্লগ", "{name} সম্পর্কে খবর, টিপস ও গাইড।"),
    "ta": ("வலைப்பதிவு", "மேலும் கட்டுரைகள்", "புதுப்பிக்கப்பட்டது", "{name} வலைப்பதிவு", "{name} பற்றிய செய்திகள், குறிப்புகள் மற்றும் வழிகாட்டிகள்."),
    "te": ("బ్లాగ్", "మరిన్ని వ్యాసాలు", "నవీకరించబడింది", "{name} బ్లాగ్", "{name} గురించి వార్తలు, చిట్కాలు మరియు గైడ్‌లు."),
    "mr": ("ब्लॉग", "आणखी लेख", "अद्यतनित", "{name} ब्लॉग", "{name} विषयी बातम्या, टिपा आणि मार्गदर्शक."),
    "th": ("บล็อก", "บทความอื่น ๆ", "อัปเดต", "บล็อก {name}", "ข่าวสาร เคล็ดลับ และคู่มือเกี่ยวกับ {name}"),
    "vi": ("Blog", "Bài viết khác", "Cập nhật", "Blog {name}", "Tin tức, mẹo và hướng dẫn về {name}."),
    "id": ("Blog", "Artikel lainnya", "Diperbarui", "Blog {name}", "Berita, tips, dan panduan tentang {name}."),
    "ms": ("Blog", "Artikel lain", "Dikemas kini", "Blog {name}", "Berita, petua dan panduan tentang {name}."),
    "fil": ("Blog", "Iba pang artikulo", "Na-update", "Blog ng {name}", "Mga balita, tip at gabay tungkol sa {name}."),
    "zh-Hans": ("博客", "更多文章", "更新于", "{name} 博客", "关于 {name} 的新闻、技巧和指南。"),
    "zh-Hant": ("部落格", "更多文章", "更新於", "{name} 部落格", "關於 {name} 的消息、技巧與指南。"),
    "ja": ("ブログ", "その他の記事", "更新日", "{name} ブログ", "{name} のニュース、ヒント、ガイド。"),
    "ko": ("블로그", "다른 글", "업데이트", "{name} 블로그", "{name} 소식, 팁, 가이드."),
    "kk": ("Блог", "Басқа мақалалар", "Жаңартылды", "{name} блогы", "{name}: жаңалықтар, кеңестер және нұсқаулықтар."),
    "az": ("Bloq", "Digər yazılar", "Yenilənib", "{name} bloqu", "{name} haqqında xəbərlər, məsləhətlər və bələdçilər."),
    "uz": ("Blog", "Boshqa maqolalar", "Yangilangan", "{name} blogi", "{name} haqida yangiliklar, maslahatlar va qoʻllanmalar."),
    "sw": ("Blogu", "Makala zaidi", "Imesasishwa", "Blogu ya {name}", "Habari, vidokezo na miongozo kuhusu {name}."),
}
MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December"],
    "tr": ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos",
           "Eylül", "Ekim", "Kasım", "Aralık"],
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
           "September", "Oktober", "November", "Dezember"],
}


def esc(s):
    return html.escape(str(s), quote=True)


# Country hubs sit under blog/ (English) or de/blog/. Each hub lists only that country's posts.
# US, GB and CA posts are English; DE and CH posts are German. They are different articles,
# so they live in separate folders and are never hreflang alternates of each other.
COUNTRY_HUBS = {
    "US": {"lang": "en", "slug": "united-states", "name": "United States",
           "title": "United States",
           "description": "Guides for shoppers, commuters and buyers in the United States: Nutrition Facts labels, prayer times on a U.S. workday, and comparing property listings in Turkey."},
    "GB": {"lang": "en", "slug": "united-kingdom", "name": "United Kingdom",
           "title": "United Kingdom",
           "description": "Guides for readers in the United Kingdom: UK nutrition labels and traffic lights, prayer times across British cities, and comparing property listings in Turkey."},
    "CA": {"lang": "en", "slug": "canada", "name": "Canada",
           "title": "Canada",
           "description": "Guides for readers in Canada: the Nutrition Facts table and front-of-package symbol, prayer times through Canadian seasons, and comparing property listings in Turkey."},
    "DE": {"lang": "de", "slug": "deutschland", "name": "Deutschland",
           "title": "Deutschland",
           "description": "Beiträge für Leserinnen und Leser in Deutschland: Nutri-Score und Nährwerttabelle, Gebetszeiten im Arbeitsalltag und der Vergleich von Immobilieninseraten in der Türkei."},
    "CH": {"lang": "de", "slug": "schweiz", "name": "Schweiz",
           "title": "Schweiz",
           "description": "Beiträge für Leserinnen und Leser in der Schweiz: Nährwerttabelle und Nutri-Score, Gebetszeiten in Schweizer Städten und der Vergleich von Immobilieninseraten in der Türkei."},
}
COUNTRY_ORDER = {"en": ("US", "GB", "CA"), "de": ("DE", "CH")}
COUNTRY_UI = {
    "en": {"by": "By country", "general": "More from the blog"},
    "de": {"by": "Nach Land", "general": "Weitere Beiträge"},
}


def ui(lang, cfg=None):
    """Labels for blog pages. "language" and "rights" come from the site's own texts when it passes them."""
    b, more, updated, title, desc = UI49.get(lang, UI49["en"])
    own = ((cfg or {}).get("labels") or {}).get(lang, {})
    extra = COUNTRY_UI.get(lang, COUNTRY_UI["en"])
    return {"blog": b, "more": more, "updated": updated, "title": title, "desc": desc,
            "language": own.get("language", "Language"), "rights": own.get("rights", "All rights reserved."),
            "by_country": extra["by"], "general": extra["general"]}


def country_hub(code):
    return COUNTRY_HUBS.get((code or "").upper())


def hubs_for(lang, posts):
    """Country hubs that have at least one published post in this language."""
    have = {p.get("country") for p in posts if p.get("country")}
    return [COUNTRY_HUBS[c] | {"code": c} for c in COUNTRY_ORDER.get(lang, ()) if c in have]


def hub_path(cfg, hub):
    return f"{base(cfg, hub['lang'])}blog/{hub['slug']}/"


def nice_date(d, lang):
    m = MONTHS.get(lang)
    if lang == "en":
        return f"{m[d.month - 1]} {d.day}, {d.year}"
    if lang == "de" and m:
        return f"{d.day}. {m[d.month - 1]} {d.year}"
    if m:
        return f"{d.day} {m[d.month - 1]} {d.year}"
    return d.isoformat()


# ---------- Markdown (the small subset posts use) ----------

def inline(s):
    s = esc(s)
    codes = []

    def keep(m):
        codes.append(m.group(1))
        return f"\x00{len(codes) - 1}\x00"
    s = re.sub(r"`([^`]+)`", keep, s)

    def link(m):
        text, href = m.group(1), m.group(2)
        if not re.match(r"(https?://|/|#|\.\./|[\w-]+/)", href):
            return text  # refuse javascript: and other schemes
        ext = href.startswith("http")
        return f'<a href="{href}"{" rel=\"noopener\"" if ext else ""}>{text}</a>'
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{codes[int(m.group(1))]}</code>", s)


def table(rows, caption):
    """Rows of a Markdown table to HTML, or None if they are not a table."""
    cells = [[c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))] for r in rows]
    if len(cells) < 3 or not all(re.fullmatch(r":?-{3,}:?", c) for c in cells[1]):
        return None
    width = len(cells[0])
    if any(len(r) != width for r in cells):
        raise ValueError(f"table rows need {width} cells each: {rows[0]}")
    head = "".join(f'<th scope="col">{inline(c)}</th>' for c in cells[0])
    body = "".join(
        "<tr>" + "".join(f'<th scope="row">{inline(c)}</th>' if i == 0 else f"<td>{inline(c)}</td>"
                         for i, c in enumerate(r)) + "</tr>" for r in cells[2:])
    label = esc(re.sub(r"[*`]", "", caption or ", ".join(c for c in cells[0] if c)))
    cap = f"<caption>{inline(caption)}</caption>" if caption else ""
    return (f'<div class="table-wrap" role="region" aria-label="{label}" tabindex="0"><table>{cap}'
            f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>")


def markdown(text):
    out, para, items, kind, quote = [], [], [], None, []
    rows, caption = [], None

    def flush():
        nonlocal para, items, kind, quote, rows, caption
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
        if items:
            out.append(f"<{kind}>" + "".join(f"<li>{inline(i)}</li>" for i in items) + f"</{kind}>")
        if quote:
            out.append(f"<blockquote><p>{inline(' '.join(quote))}</p></blockquote>")
        if rows:
            made = table(rows, caption)
            out.append(made or f"<p>{inline(' '.join(rows))}</p>")
            caption = None
        para, items, kind, quote = [], [], None, []
        rows = []

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            flush()
            continue
        cap = re.fullmatch(r"\[table:\s*(.+?)\]", line)
        if cap:
            flush()
            caption = cap.group(1)
            continue
        if line.startswith("|"):
            if para or items or quote:
                flush()
            rows.append(line)
            continue
        if rows:
            flush()
        h = re.match(r"(#{2,4})\s+(.*)", line)
        ul = re.match(r"[-*]\s+(.*)", line)
        ol = re.match(r"\d+[.)]\s+(.*)", line)
        if h:
            flush()
            n = len(h.group(1))
            out.append(f"<h{n}>{inline(h.group(2))}</h{n}>")
        elif re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", line):
            flush()
            out.append("<hr>")
        elif ul or ol:
            want = "ul" if ul else "ol"
            if para or quote or (kind and kind != want):
                flush()
            kind = want
            items.append((ul or ol).group(1))
        elif line.startswith(">"):
            if para or items:
                flush()
            quote.append(line.lstrip("> ").strip())
        elif items and raw[:1] in " \t":
            items[-1] += " " + line  # continuation of a list item
        else:
            if items or quote:
                flush()
            para.append(line)
    flush()
    return "\n".join(out)


def plain(text):
    """Markdown to plain text, for the feed and word counts."""
    text = re.sub(r"(?m)^\s*\|[\s:|-]+\|\s*$\n?", "", text)  # the rule under a table's head
    text = re.sub(r"(?m)^\s*\|.*$", lambda m: m.group(0).strip().strip("|").replace("|", " "), text)
    text = re.sub(r"(?m)^\[table:\s*(.+?)\]\s*$", r"\1", text)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return re.sub(r"[#*`>]", "", t)


# ---------- Loading ----------

def front(path):
    raw = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S)
    if not m:
        raise ValueError(f"{path}: front matter (--- ... ---) is missing")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    for k in ("title", "description", "date"):
        if not meta.get(k):
            raise ValueError(f"{path}: '{k}' is missing")
    meta["date"] = datetime.date.fromisoformat(meta["date"])
    meta["updated"] = datetime.date.fromisoformat(meta["updated"]) if meta.get("updated") else meta["date"]
    meta["draft"] = meta.get("draft", "").lower() in ("true", "yes", "1")
    meta["slug_url"] = meta.pop("slug", "")
    if meta["slug_url"] and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", meta["slug_url"]):
        raise ValueError(f"{path}: slug may use only a-z, 0-9 and -")
    meta["keywords"] = [k.strip() for k in meta.get("keywords", "").split(",") if k.strip()]
    meta["section"] = meta.get("section", "")
    meta["country"] = meta.get("country", "").strip().upper()
    if meta["country"] and meta["country"] not in COUNTRY_HUBS:
        raise ValueError(f"{path}: country must be one of {', '.join(COUNTRY_HUBS)}")
    meta["body"] = m.group(2).strip()
    return meta


_cache = {}


def load(langs):
    """{lang: {"info": blog.json entry or None, "posts": [...] newest first}} for languages with posts."""
    if "blog" in _cache:
        return _cache["blog"]
    blog = {}
    info_path = os.path.join(POSTS, "blog.json")
    if os.path.isdir(POSTS):
        info = json.load(open(info_path, encoding="utf-8")) if os.path.exists(info_path) else {}
        today = datetime.date.today()
        for lang in langs:
            posts = []
            for slug in sorted(os.listdir(POSTS)):
                p = os.path.join(POSTS, slug, f"{lang}.md")
                if not os.path.isdir(os.path.join(POSTS, slug)):
                    continue
                if not os.path.isfile(p):
                    continue
                if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
                    raise ValueError(f"{slug}: a post folder name may use only a-z, 0-9 and -")
                post = front(p)
                if post["draft"] or post["date"] > today:
                    continue
                post["slug"], post["lang"] = slug, lang  # slug: the folder, same in every language
                post["path"] = post.get("slug_url") or slug   # address in this language
                cover = f"assets/blog/{slug}-{lang}.png"   # made by make_blog_images.py, if at all
                post["image"] = cover if os.path.isfile(cover) else ""
                posts.append(post)
            paths = [p["path"] for p in posts]
            if len(paths) != len(set(paths)):
                raise ValueError(f"{lang}: two posts have the same address")
            if posts:
                posts.sort(key=lambda x: (x["date"], x["slug"]), reverse=True)
                blog[lang] = {"info": info.get(lang), "posts": posts}
    _cache["blog"] = blog
    return blog


def langs(all_langs):
    """Languages that have a blog, for the home page's Blog link."""
    return set(load(all_langs))


# ---------- Pages ----------

def base(cfg, lang):
    return "" if lang == cfg["default"] else f"{lang}/"


def home_href(cfg, lang, depth):
    """Relative directory URL of this language's home. depth = folders below the site root.

    Never index.html: English blog pages use ../ (once per folder), other languages
    use that prefix plus tr/, de/, and so on.
    """
    up = "../" * depth
    if lang == cfg["default"]:
        return up or "/"
    return f"{up}{lang}/"


def abs_url(cfg, path):
    return f'{cfg["site_url"]}/{path}'


def shell(cfg, lang, depth, title, description, canonical, alternates, crumbs, body, ld, options, feed, kind, image=""):
    """The page around a blog index or post. depth = folders below the site root."""
    up = "../" * depth
    u = ui(lang, cfg)
    home = home_href(cfg, lang, depth)
    blog_home = up + base(cfg, lang) + "blog/"
    cta = cfg["cta"].get(lang) or cfg["cta"].get("en")
    icon = f'<img src="{up}{cfg["icon"]}" width="28" height="28" alt="" class="sn-icon">' if cfg.get("icon") else ""
    langs_opts = "".join(
        f'<option value="{href}" data-lang="{l}"{" selected" if l == lang else ""}>{esc(cfg["langs"][l])}</option>'
        for l, href in options)
    lang_menu = ""
    if len(options) > 1:
        lang_menu = (f'<label class="lang-select"><span class="sr-only">{esc(u["language"])}</span>'
                     '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.5" d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Zm0 0c2.5 2.4 3.8 5.4 3.8 9s-1.3 6.6-3.8 9m0-18C9.5 5.4 8.2 8.4 8.2 12s1.3 6.6 3.8 9M3.5 9h17M3.5 15h17"/></svg>'
                     f'<select id="langSelect" aria-label="{esc(u["language"])}">{langs_opts}</select></label>')
    sep = "›"  # a mirrored character: the browser shows ‹ in right-to-left pages
    trail = f' <span aria-hidden="true">{sep}</span> '.join(
        f'<a href="{href}">{esc(name)}</a>' if href else f'<span aria-current="page">{esc(name)}</span>'
        for name, href in crumbs)
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{"rtl" if lang in cfg["rtl"] else "ltr"}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
{alternates}<meta property="og:type" content="{kind}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="{og_locale(cfg, lang)}">
{og_image_tags(cfg, image)}<link rel="alternate" type="application/rss+xml" title="{esc(cfg["brand"])} {esc(u["blog"])}" href="{feed}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}styles.css">
<link rel="stylesheet" href="{up}blog.css">
<link rel="icon" href="{up}{cfg["favicon"]}">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False).replace("</", "<\\/")}</script>
</head>
<body class="blog-page">
<nav class="global-nav" aria-label="{esc(cfg["nav_label"].get(lang) or cfg["nav_label"]["en"])}">
  <div class="gn-inner">
    <a href="{home}" class="gn-brand">{esc(cfg["brand"])}</a>
    <a href="{blog_home}" class="gn-blog">{esc(u["blog"])}</a>
  </div>
</nav>

<div class="sub-nav">
  <div class="sn-inner">
    <a href="{home}" class="sn-title">{icon}{esc(cfg["name"])}</a>
    <a href="{home}#{cfg["cta_anchor"]}" class="pill pill-sm">{esc(cta)}</a>
  </div>
</div>

<main class="blog-main">
<nav class="crumbs" aria-label="Breadcrumb">{trail}</nav>
{body}
</main>

<footer class="footer">
  <div class="footer-inner">
    <div class="footer-bottom">
      <p class="copyright">Copyright © <span id="year"></span> {esc(cfg["owner"])}. {esc(u["rights"])}</p>
      {lang_menu}
    </div>
  </div>
</footer>
<script src="{up}blog.js"></script>
</body>
</html>
"""


def og_image_tags(cfg, image):
    if image:
        return (f'<meta property="og:image" content="{abs_url(cfg, image)}">\n'
                '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
                '<meta name="twitter:card" content="summary_large_image">\n')
    return f'<meta property="og:image" content="{abs_url(cfg, cfg["og_image"])}">\n' if cfg.get("og_image") else ""


def og_locale(cfg, lang):
    return cfg.get("og_locale", {}).get(lang) or {"en": "en_US", "tr": "tr_TR"}.get(lang) or lang.replace("-", "_")


def alt_pairs(cfg, hrefs):
    """hrefs: {lang: absolute url} of the same page in each language -> [(hreflang, url)], x-default last."""
    hl = cfg.get("hreflang") or (lambda l: l)
    xd = hrefs.get(cfg["default"]) or next(iter(hrefs.values()))
    return [(hl(l), h) for l, h in hrefs.items()] + [("x-default", xd)]


def alternates_for(cfg, hrefs):
    return "".join(f'<link rel="alternate" hreflang="{l}" href="{h}">\n' for l, h in alt_pairs(cfg, hrefs))


def org_id(cfg):
    return cfg.get("org_id") or f'{cfg["site_url"]}/#org'


def org_nodes(cfg, lang=None):
    """The publisher nodes every blog page carries.

    A site can pass graph_for(lang) (fresh nodes per language) or a static graph_nodes list.
    """
    if cfg.get("graph_for"):
        return list(cfg["graph_for"](lang))
    if cfg.get("graph_nodes"):
        return list(cfg["graph_nodes"])
    o = {"@type": "Organization", "@id": org_id(cfg), "name": cfg["owner"], "url": f'{cfg["site_url"]}/'}
    if cfg.get("logo"):
        o["logo"] = abs_url(cfg, cfg["logo"])
    return [o]


def iso_date(cfg, d):
    """ISO 8601. A timezone stamps the calendar date at midnight in the site's zone;
    the posts themselves record a date, not a clock time."""
    tz = cfg.get("timezone")
    return f"{d.isoformat()}T00:00:00{tz}" if tz else d.isoformat()


def author_node(cfg, lang=None):
    """The publishing organization: the only author the blog pages show. Name a person here only when
    the page also shows that person as the author (Google: do not mark up what readers cannot see)."""
    author = cfg.get("author")
    if isinstance(author, dict) and author.get("name"):
        return author
    return {k: v for k, v in publisher_node(cfg, lang).items() if k != "logo"}


def publisher_node(cfg, lang):
    org = next((n for n in org_nodes(cfg, lang) if n.get("@type") == "Organization"), None)
    if not org:
        return {"@id": org_id(cfg)}
    node = {"@type": "Organization", "@id": org.get("@id", org_id(cfg)), "name": org.get("name") or cfg.get("owner")}
    if org.get("url"):
        node["url"] = org["url"]
    if org.get("logo"):
        node["logo"] = org["logo"]
    return node


def png_size(path):
    """Pixel size from a PNG IHDR, or None if the file is not a PNG."""
    try:
        with open(path, "rb") as f:
            head = f.read(24)
    except OSError:
        return None
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def image_object(cfg, path, width=None, height=None):
    image = {"@type": "ImageObject", "url": abs_url(cfg, path)}
    size = png_size(path) if path else None
    if size:
        image["width"], image["height"] = size
    elif width and height:
        image["width"], image["height"] = int(width), int(height)
    return image


def page_image(cfg):
    if not cfg.get("og_image"):
        return None
    return image_object(cfg, cfg["og_image"], cfg.get("og_width"), cfg.get("og_height"))


def post_image(cfg, post):
    """The post cover when that file exists; otherwise the site share image."""
    if post.get("image"):
        return image_object(cfg, post["image"])
    return page_image(cfg)


def posting(cfg, lang, post, canonical, on_page):
    """BlogPosting with the fields this post actually has. mainEntityOfPage only on the post
    page itself: pointing at a webpage @id that is not in this document is a dangling reference."""
    node = {
        "@type": "BlogPosting", "@id": f"{canonical}#post", "headline": post["title"], "name": post["title"],
        "description": post["description"], "url": canonical,
        "datePublished": iso_date(cfg, post["date"]), "dateModified": iso_date(cfg, post["updated"]),
        "inLanguage": lang, "author": author_node(cfg, lang), "publisher": publisher_node(cfg, lang),
    }
    if on_page:
        node["mainEntityOfPage"] = {"@type": "WebPage", "@id": f"{canonical}#webpage"}
    if post.get("body"):
        node["wordCount"] = len(plain(post["body"]).split())
    image = post_image(cfg, post)
    if image:
        node["image"] = image
    if post.get("section"):
        node["articleSection"] = post["section"]
    keywords = post.get("keywords") or []
    if isinstance(keywords, str):
        keywords = [p.strip() for p in keywords.split(",") if p.strip()]
    if keywords:
        node["keywords"] = keywords
    return node


def site_ref(cfg, lang):
    site_id = cfg.get("site_id")
    if site_id and any(n.get("@id") == site_id for n in org_nodes(cfg, lang)):
        return {"@id": site_id}
    return None


def crumbs_ld(items, id_):
    return {"@type": "BreadcrumbList", "@id": id_, "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}


def post_row(p, lang, href):
    badge = f'<span class="post-section">{esc(p["section"])}</span>' if p.get("section") else ""
    return (f'<li><a class="post-row" href="{href}"><time datetime="{p["date"].isoformat()}">{nice_date(p["date"], lang)}</time>'
            f'{badge}<h2>{esc(p["title"])}</h2><p>{esc(p["description"])}</p></a></li>')


def country_nav(cfg, lang, posts, prefix=""):
    hubs = hubs_for(lang, posts)
    if not hubs:
        return ""
    u = ui(lang, cfg)
    links = "".join(f'<a href="{prefix}{h["slug"]}/">{esc(h["name"])}</a>' for h in hubs)
    return (f'<nav class="country-nav" aria-label="{esc(u["by_country"])}">'
            f'<p class="country-nav-label">{esc(u["by_country"])}</p>{links}</nav>')


def collection_ld(cfg, lang, canonical, name, description, posts, crumbs):
    page = {
        "@type": "CollectionPage", "@id": f"{canonical}#webpage", "url": canonical, "name": name,
        "description": description, "inLanguage": lang, "publisher": publisher_node(cfg, lang),
        "breadcrumb": {"@id": f"{canonical}#breadcrumb"},
        "mainEntity": {"@type": "ItemList", "@id": f"{canonical}#posts", "name": name},
    }
    part = site_ref(cfg, lang)
    if part:
        page["isPartOf"] = part
    image = page_image(cfg)
    if image:
        page["primaryImageOfPage"] = image
    item_list = {
        "@type": "ItemList", "@id": f"{canonical}#posts", "name": name,
        "numberOfItems": len(posts), "itemListOrder": "https://schema.org/ItemListOrderDescending",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1,
             "item": posting(cfg, lang, p, abs_url(cfg, f"{base(cfg, lang)}blog/{p['path']}/"), False)}
            for i, p in enumerate(posts)],
    }
    return [page, item_list, *org_nodes(cfg, lang), crumbs_ld(crumbs, f"{canonical}#breadcrumb")]


def index_page(cfg, blog, lang):
    b = blog[lang]
    u, info, posts = ui(lang, cfg), b["info"], b["posts"]
    depth = 1 if lang == cfg["default"] else 2
    path = f"{base(cfg, lang)}blog/"
    canonical = abs_url(cfg, path)
    home_url = abs_url(cfg, base(cfg, lang))
    hrefs = {l: abs_url(cfg, f"{base(cfg, l)}blog/") for l in blog}
    general = [p for p in posts if not p.get("country")]
    groups = []
    for hub in hubs_for(lang, posts):
        group = [p for p in posts if p.get("country") == hub["code"]]
        if group:
            groups.append((hub, group))
    sections = []
    if general:
        heading = f'<h2 class="post-group-title">{esc(u["general"])}</h2>' if groups else ""
        sections.append(heading + '<ol class="post-list">' + "".join(post_row(p, lang, f'{p["path"]}/') for p in general) + "</ol>")
    for hub, group in groups:
        sections.append(
            f'<h2 class="post-group-title"><a href="{hub["slug"]}/">{esc(hub["name"])}</a></h2>'
            f'<ol class="post-list">' + "".join(post_row(p, lang, f'{p["path"]}/') for p in group) + "</ol>")
    body = (f'<header class="blog-head"><h1>{esc(info["title"])}</h1><p class="blog-lead">{esc(info["description"])}</p></header>'
            + country_nav(cfg, lang, posts) + "".join(sections))
    ld = collection_ld(cfg, lang, canonical, info["title"], info["description"], posts,
                       [(cfg["name"], home_url), (u["blog"], canonical)])
    up = "../" * depth
    options = [(l, up + f"{base(cfg, l)}blog/") for l in cfg["langs"] if l in blog]
    return shell(cfg, lang, depth, info["page_title"], info["description"], canonical,
                 alternates_for(cfg, hrefs), [(cfg["name"], home_href(cfg, lang, depth)), (u["blog"], None)],
                 body, ld, options, "feed.xml", "website")


def hub_page(cfg, blog, lang, hub):
    u = ui(lang, cfg)
    posts = [p for p in blog[lang]["posts"] if p.get("country") == hub["code"]]
    depth = 2 if lang == cfg["default"] else 3
    path = hub_path(cfg, hub)
    canonical = abs_url(cfg, path)
    home_url = abs_url(cfg, base(cfg, lang))
    blog_url = abs_url(cfg, f"{base(cfg, lang)}blog/")
    hrefs = {lang: canonical}
    rows = "".join(post_row(p, lang, f'../{p["path"]}/') for p in posts)
    body = (f'<header class="blog-head"><h1>{esc(hub["title"])}</h1>'
            f'<p class="blog-lead">{esc(hub["description"])}</p></header>'
            f'<ol class="post-list">{rows}</ol>')
    ld = collection_ld(cfg, lang, canonical, hub["title"], hub["description"], posts,
                       [(cfg["name"], home_url), (u["blog"], blog_url), (hub["name"], canonical)])
    up = "../" * depth
    options = [(l, up + f"{base(cfg, l)}blog/") for l in cfg["langs"] if l in blog]
    title = f'{hub["title"]} — {cfg["name"]}'
    crumbs = [(cfg["name"], home_href(cfg, lang, depth)), (u["blog"], "../"), (hub["name"], None)]
    return shell(cfg, lang, depth, title, hub["description"], canonical,
                 alternates_for(cfg, hrefs), crumbs, body, ld, options, "../feed.xml", "website")


def live_links(body, posts):
    """A link to a sibling post that is not published (a draft, a future date) becomes plain text until it is."""
    live = {p["path"] for p in posts}
    return re.sub(r"\[([^\]]+)\]\(\.\./([a-z0-9-]+)/?\)",
                  lambda m: m.group(0) if m.group(2) in live else m.group(1), body)


def more_links():
    """posts/more-links.json: related posts picked by hand, {lang: {post: {related post: why a reader wants it}}}.
    They follow the four posts that the list under every post picks by section and date."""
    path = os.path.join(POSTS, "more-links.json")
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}


def post_page(cfg, blog, post):
    lang, slug = post["lang"], post["slug"]
    u = ui(lang, cfg)
    depth = 2 if lang == cfg["default"] else 3
    up = "../" * depth
    blog_url = abs_url(cfg, f"{base(cfg, lang)}blog/")
    canonical = f"{blog_url}{post['path']}/"
    same = {l: next((p for p in blog[l]["posts"] if p["slug"] == slug), None) for l in blog}
    same = {l: p for l, p in same.items() if p}
    hrefs = {l: abs_url(cfg, f"{base(cfg, l)}blog/{p['path']}/") for l, p in same.items()}
    rest = [p for p in blog[lang]["posts"] if p["slug"] != slug]
    others = ([p for p in rest if post["section"] and p["section"] == post["section"]]
              + [p for p in rest if not (post["section"] and p["section"] == post["section"])])[:4]
    picked = more_links().get(lang, {}).get(post["path"], {})
    others += [p for p in rest if p["path"] in picked and p not in others]
    more = ""
    if others:
        more = (f'<aside class="more-posts"><h2>{esc(u["more"])}</h2><ul>' + "".join(
            f'<li><a href="../{p["path"]}/">{esc(p["title"])}</a><time datetime="{p["date"].isoformat()}">{nice_date(p["date"], lang)}</time></li>'
            for p in others) + "</ul></aside>")
    when = f'<time datetime="{post["date"].isoformat()}">{nice_date(post["date"], lang)}</time>'
    hub = country_hub(post.get("country"))
    if hub and hub["lang"] == lang:
        when = f'<a class="post-section" href="../{hub["slug"]}/">{esc(post["section"] or hub["name"])}</a> · ' + when
    elif post["section"]:
        when = f'<span class="post-section">{esc(post["section"])}</span> · ' + when
    if post["updated"] > post["date"]:
        when += f' · {esc(u["updated"])}: <time datetime="{post["updated"].isoformat()}">{nice_date(post["updated"], lang)}</time>'
    cta = cfg["cta"].get(lang) or cfg["cta"].get("en")
    home = home_href(cfg, lang, depth)
    icon = f'<img src="{up}{cfg["icon"]}" width="56" height="56" alt="">' if cfg.get("icon") else ""
    body = (f'<article class="post"><header class="post-head"><p class="post-date">{when}</p>'
            f'<h1>{esc(post["title"])}</h1><p class="post-lead">{esc(post["description"])}</p></header>'
            f'<div class="prose">{markdown(live_links(post["body"], blog[lang]["posts"]))}</div></article>'
            f'<div class="post-cta">{icon}<p><strong>{esc(cfg["name"])}</strong></p>'
            f'<a class="pill" href="{home}#{cfg["cta_anchor"]}">{esc(cta)}</a></div>{more}')
    article = posting(cfg, lang, post, canonical, True)
    webpage = {"@type": "WebPage", "@id": f"{canonical}#webpage", "url": canonical, "name": post["title"],
               "description": post["description"], "inLanguage": lang,
               "publisher": publisher_node(cfg, lang),
               "breadcrumb": {"@id": f"{canonical}#breadcrumb"}, "mainEntity": article}
    part = site_ref(cfg, lang)
    if part:
        webpage["isPartOf"] = part
    image = post_image(cfg, post)
    if image:
        webpage["primaryImageOfPage"] = image
    crumb_items = [(cfg["name"], abs_url(cfg, base(cfg, lang))), (u["blog"], blog_url)]
    visible = [(cfg["name"], home), (u["blog"], "../")]
    if hub and hub["lang"] == lang:
        crumb_items.append((hub["name"], abs_url(cfg, hub_path(cfg, hub))))
        visible.append((hub["name"], f'../{hub["slug"]}/'))
    crumb_items.append((post["title"], canonical))
    visible.append((post["title"], None))
    ld = [webpage, *org_nodes(cfg, lang), crumbs_ld(crumb_items, f"{canonical}#breadcrumb")]
    options = [(l, up + f"{base(cfg, l)}blog/{same[l]['path']}/") for l in cfg["langs"] if l in same]
    return shell(cfg, lang, depth, f'{post["title"]} — {cfg["name"]}', post["description"], canonical,
                 alternates_for(cfg, hrefs), visible,
                 body, ld, options, "../feed.xml", "article", post["image"])


def feed(cfg, blog, lang):
    b = blog[lang]
    url = abs_url(cfg, f"{base(cfg, lang)}blog/")
    items = "".join(
        f"<item><title>{esc(p['title'])}</title><link>{url}{p['path']}/</link><guid>{url}{p['path']}/</guid>"
        f"<pubDate>{datetime.datetime.combine(p['date'], datetime.time(9)).strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate>"
        f"<description>{esc(p['description'])}</description></item>"
        for p in b["posts"])
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
            f'<title>{esc(b["info"]["title"])}</title><link>{url}</link>'
            f'<description>{esc(b["info"]["description"])}</description><language>{lang}</language>'
            f"{items}</channel></rss>\n")


def entries(cfg, blog):
    """Every blog page: [(url, lastmod date, [(hreflang, url)])], for a sitemap."""
    out = []
    idx = {l: abs_url(cfg, f"{base(cfg, l)}blog/") for l in cfg["langs"] if l in blog}
    out += [(idx[l], blog[l]["posts"][0]["updated"], alt_pairs(cfg, idx)) for l in idx]
    slugs = sorted({p["slug"] for b in blog.values() for p in b["posts"]})
    for slug in slugs:
        same = {l: p for l in cfg["langs"] if l in blog for p in blog[l]["posts"] if p["slug"] == slug}
        hrefs = {l: abs_url(cfg, f"{base(cfg, l)}blog/{p['path']}/") for l, p in same.items()}
        out += [(hrefs[l], same[l]["updated"], alt_pairs(cfg, hrefs)) for l in same]
    for lang, b in blog.items():
        for hub in hubs_for(lang, b["posts"]):
            posts = [p for p in b["posts"] if p.get("country") == hub["code"]]
            url = abs_url(cfg, hub_path(cfg, hub))
            last = max(p["updated"] for p in posts)
            out.append((url, last, alt_pairs(cfg, {lang: url})))
    return out


def sitemap(cfg, blog, home_langs):
    homes = {l: abs_url(cfg, base(cfg, l)) for l in cfg["langs"] if l in home_langs}
    rows = [(u, None, alt_pairs(cfg, homes)) for u in homes.values()] + entries(cfg, blog)
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for url, lastmod, alts in rows:
        out.append(f"<url><loc>{url}</loc>" + (f"<lastmod>{lastmod.isoformat()}</lastmod>" if lastmod else ""))
        out += [f'<xhtml:link rel="alternate" hreflang="{l}" href="{h}"/>' for l, h in alts]
        out.append("</url>")
    out.append("</urlset>")
    return "\n".join(out) + "\n"


def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


def build(cfg, home_langs, sitemap_files=True):
    """cfg: brand, name, owner, site_url, default, langs, rtl, icon, logo, favicon, og_image,
    cta {lang: label}, cta_anchor, nav_label {lang: label}; optional hreflang (function),
    og_locale {lang: xx_XX}, org_id, graph_nodes or graph_for(lang), author,
    site_id, og_width, og_height, timezone. home_langs: languages with a home page.
    With sitemap_files=False the site writes its own sitemap.xml and robots.txt and adds the
    blog pages it gets back: [(url, lastmod date, [(hreflang, url)])]."""
    cfg = dict(cfg, site_url=cfg["site_url"].rstrip("/"))
    blog = load(cfg["langs"])
    for lang, b in blog.items():  # blog.json wins; otherwise the title and description come from UI49
        own = b.get("own", b["info"]) if "own" in b else b["info"]
        b["own"] = own
        u = ui(lang, cfg)
        if own:
            b["info"] = dict(own, page_title=f'{own["title"]} — {cfg["name"]}')
        else:
            t, d = u["title"].format(name=cfg["name"]), u["desc"].format(name=cfg["name"])
            b["info"] = {"title": t, "description": d, "page_title": f'{t} — {d.rstrip(".。।۔")}'}
    for lang in cfg["langs"]:  # start clean: posts that were removed disappear
        d = f"{base(cfg, lang)}blog"
        if os.path.isdir(d):
            shutil.rmtree(d)
    count = 0
    for lang in blog:
        root = f"{base(cfg, lang)}blog"
        write(f"{root}/index.html", index_page(cfg, blog, lang))
        write(f"{root}/feed.xml", feed(cfg, blog, lang))
        paths = {p["path"] for p in blog[lang]["posts"]}
        for hub in hubs_for(lang, blog[lang]["posts"]):
            if hub["slug"] in paths:
                raise ValueError(f"{lang}: country hub '{hub['slug']}' collides with a post address")
            write(f"{root}/{hub['slug']}/index.html", hub_page(cfg, blog, lang, hub))
        for post in blog[lang]["posts"]:
            write(f"{root}/{post['path']}/index.html", post_page(cfg, blog, post))
            count += 1
    if sitemap_files:
        write("sitemap.xml", sitemap(cfg, blog, home_langs))
        write("robots.txt", f"User-agent: *\nDisallow: /posts/\n\nSitemap: {cfg['site_url']}/sitemap.xml\n")
    print(f"blog: {count} pages in {len(blog)} languages" + (f" ({', '.join(blog)})" if blog else ""))
    return entries(cfg, blog)
