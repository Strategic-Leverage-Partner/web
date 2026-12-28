# -*- coding: utf-8 -*-
import json, os, re, sys, html, datetime, subprocess
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(__file__))
from contenido import SERVICIOS, NOTICIAS, DISCL_FIN

W = os.environ.get("SLP_WEB", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
B = "https://www.strategicleverage.partners"
TPL = open(f"{W}/actualidad/zonas-francas-ecuador-beneficios-tributarios-2026/index.html", encoding="utf-8").read().split("\n")
HEAD_BASE = "\n".join(TPL[0:23])          # hasta el schema de la firma (línea 23)
HEADER = "\n".join(TPL[25:46])            # <body> ... <main>
FOOT = "</main>\n" + "\n".join(TPL[83:])               # </main> en adelante
SIDE = "\n".join(TPL[60:62])              # tarjeta lateral (aside abierto + CTA)
OLD_T = "Zonas francas en Ecuador: beneficios tributarios y cuándo convienen | Actualidad SLP"
OLD_D = "El régimen de zonas francas del COPCI ofrece impuesto a la renta 0 % durante los primeros cinco años y exoneraciones de IVA, ISD y tributos al comercio exterior. Antes de aplicar, conviene modelar el caso con números."
OLD_U = f"{B}/actualidad/zonas-francas-ecuador-beneficios-tributarios-2026/"
FIRMA = {"@id": f"{B}/#firma"}
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script>'

def head(title, desc, url, schemas, ogtype="website"):
    h = HEAD_BASE.replace(OLD_T, html.escape(title, quote=True)).replace(OLD_D, html.escape(desc, quote=True)).replace(OLD_U, url)
    h = h.replace('content="website"', f'content="{ogtype}"')
    return h + "\n" + "\n".join(ld(s) for s in schemas) + "\n</head>"

def crumbs(items):
    vis, lst = [], []
    for i, (n, u) in enumerate(items, 1):
        e = {"@type": "ListItem", "position": i, "name": n}
        if u: e["item"] = B + u; vis.append(f'<a href="{u}">{html.escape(n)}</a>')
        else: vis.append(f'<span>{html.escape(n)}</span>')
        lst.append(e)
    return ('<nav class="crumbs" aria-label="Ruta">' + ' <span aria-hidden="true">/</span> '.join(vis) +
            ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": lst}) + '</nav>')

def hero(cr, eyebrow, h1, lead):
    return ('<section class="page-hero dark texture"><div class="ph-iso3" aria-hidden="true"><img src="/assets/img/isotipo-3d-obsidiana-sm.webp" alt="" width="505" height="520"></div><div class="wrap">\n'
            + cr + f'\n<div style="margin-top:28px"><span class="eyebrow">{html.escape(eyebrow)}</span></div>\n<h1>{html.escape(h1)}</h1><p class="lead">{html.escape(lead)}</p>\n</div></section>')

def side(wa_text, h3="Diagnóstico sin costo", p="Un consultor senior revisa tu caso y te dice qué hacer. Confidencial y sin compromiso."):
    s = SIDE
    s = re.sub(r'<h3>.*?</h3>', f'<h3>{html.escape(h3)}</h3>', s, count=1)
    s = re.sub(r'<p>Un consultor senior.*?</p>', f'<p>{html.escape(p)}</p>', s, count=1)
    s = re.sub(r'https://wa\.me/593995728488\?text=[^"]*', 'https://wa.me/593995728488?text=' + quote(wa_text), s, count=1)
    s = s.replace('<span class="eyebrow">¿Te afecta?</span>', '<span class="eyebrow">Habla con un especialista</span>')
    return s + '\n</aside>'

def header(active):
    h = HEADER.replace(' aria-current="page"', '')
    if active: h = h.replace(f'<a href="{active}">', f'<a href="{active}" aria-current="page">', 1)
    return h

def write(path, txt):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(txt)

LABEL = {s["slug"]: s["service"] for s in SERVICIOS}
LABEL.update({"servicios-contables-auditoria": "Auditoría y contabilidad", "servicios-financieros": "Estructuración financiera",
              "servicios-de-consultoria-empresarial": "Consultoría empresarial", "cumplimiento-normativo": "Cumplimiento normativo",
              "calendario-tributario-ecuador": "Calendario tributario en línea", "actualidad": "Actualidad tributaria"})
def rel_label(u):
    k = u.strip("/").split("/")[-1]
    for n in NOTICIAS:
        if n["slug"] == k: return n["title"]
    if k == "zonas-francas-ecuador-beneficios-tributarios-2026": return "Zonas francas: beneficios tributarios"
    if k == "reglamento-lavado-activos-decreto-298-obligaciones": return "Reglamento contra el lavado de activos"
    return LABEL.get(k, k)

# ---------- páginas de servicio ----------
for s in SERVICIOS:
    url = f"{B}/{s['slug']}/"
    svc = {"@context": "https://schema.org", "@type": "Service", "name": s["service"], "serviceType": s["service"],
           "description": s["desc"], "url": url, "provider": {"@type": "ProfessionalService", **FIRMA, "name": "Strategic Leverage Partner"},
           "areaServed": [{"@type": "City", "name": "Quito"}, {"@type": "Country", "name": "Ecuador"}],
           "offers": {"@type": "Offer", "description": "Diagnóstico inicial sin costo", "price": "0", "priceCurrency": "USD"}}
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in s["faqs"]]}
    body = "".join(f"<h2>{html.escape(t)}</h2>{c}\n" for t, c in s["sections"])
    body += '<h2>Preguntas frecuentes</h2><div class="faq-list">' + "".join(
        f'<details class="faq-i"><summary>{html.escape(q)}</summary><div><p>{html.escape(a)}</p></div></details>' for q, a in s["faqs"]) + '</div>\n'
    body += '<h2>También te puede interesar</h2><ul>' + "".join(f'<li><a href="{u}">{html.escape(rel_label(u))}</a></li>' for u in s["rel"]) + '</ul>\n'
    if "apalancamiento" in s["slug"] or "financ" in s["slug"]:
        pass
    body += ('<p class="note">Atención en Quito y todo Ecuador, con cita previa. Canales oficiales: WhatsApp +593 99 572 8488 y correos @strategicleverage.partners. '
             'Strategic Leverage Partner es una firma de auditoría y consultoría; no es una entidad financiera.</p>')
    page = (head(s["title"], s["desc"], url, [svc, faq]) + "\n<body>\n" + header("") + "\n" +
            hero(crumbs([("Inicio", "/"), ("Servicios", "/servicios/"), (s["service"], None)]), s["eyebrow"], s["h1"], s["lead"]) +
            '<section class="section" style="padding-top:56px"><div class="wrap art-layout">\n<article class="art">\n' + body + '</article>\n' +
            side(s["wa"]) + '\n</div></section>\n' + FOOT)
    write(f"{W}/{s['slug']}/index.html", page)

# ---------- noticias ----------
for n in NOTICIAS:
    url = f"{B}/actualidad/{n['slug']}/"
    art = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": n["title"], "description": n["desc"],
           "datePublished": n["date"], "dateModified": n["date"], "inLanguage": "es-EC", "mainEntityOfPage": url,
           "image": [f"{B}/images/og-slp.jpg"], "articleSection": n["k"],
           "author": {"@type": "Organization", "name": "Strategic Leverage Partner", "url": B + "/"},
           "publisher": {"@type": "Organization", "name": "Strategic Leverage Partner", "logo": {"@type": "ImageObject", "url": f"{B}/assets/img/logo-color.webp"}},
           "citation": [u for _, u in n["src"]]}
    body = (f'<p class="art-meta"><time datetime="{n["date"]}">{n["fecha"]}</time> · Por el equipo de Strategic Leverage Partner</p>\n' + n["body"] +
            '\n<h2>Fuentes</h2><ul class="src">' + "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{html.escape(t)}</a></li>' for t, u in n["src"]) + '</ul>\n'
            '<p class="note">Contenido informativo de carácter general, elaborado con base en las fuentes citadas y vigente a la fecha de publicación. No sustituye la asesoría sobre el caso concreto de tu empresa.</p>\n')
    wa = f"Hola, Strategic Leverage Partner. Leí el análisis «{n['title']}» y quiero saber cómo afecta a mi empresa."
    page = (head(n["title"] + " | Actualidad SLP", n["desc"], url, [art], ogtype="article") + "\n<body>\n" + header("/actualidad/") + "\n" +
            hero(crumbs([("Inicio", "/"), ("Actualidad", "/actualidad/"), (n["k"], None)]), n["k"], n["title"], n["desc"]) +
            '<section class="section" style="padding-top:56px"><div class="wrap art-layout">\n<article class="art">\n' + body + '</article>\n' +
            side(wa, "Revisamos tu caso sin costo", "Un consultor senior te explica qué cambia para tu empresa y qué hacer antes del vencimiento.") + '\n</div></section>\n' + FOOT)
    write(f"{W}/actualidad/{n['slug']}/index.html", page)

# ---------- calendario tributario ----------
CAL_URL = f"{B}/calendario-tributario-ecuador/"
cal_faq = [("¿Cuándo se declara el IVA mensual en Ecuador?", "Del 10 al 28 del mes siguiente, según el noveno dígito del RUC."),
           ("¿Hasta cuándo se pagan los aportes al IESS?", "Hasta el 15 del mes siguiente al que corresponden."),
           ("¿Cuándo se presentan los estados financieros a la Superintendencia de Compañías?", "Hasta el 30 de abril de cada año."),
           ("¿Cuándo se paga el 15 % de utilidades?", "Hasta el 15 de abril de cada año."),
           ("¿Cuándo se paga el décimo tercer sueldo?", "Hasta el 24 de diciembre.")]
CAL_WIDGET = ('<div class="cv"><div class="cv-head"><h2 style="margin:0">Próximos vencimientos</h2><small>Actualizado automáticamente: <span data-cv-hoy></span></small></div>'
              '<ol class="cv-list" data-n="{n}"><li class="cv-i"><div class="cv-d"><b>…</b></div><div><strong>Cargando vencimientos</strong></div></li></ol>'
              '<p class="note" style="margin:12px 0 10px">Fechas generales de referencia. Confirma la fecha exacta de tu noveno dígito en el calendario oficial del SRI.</p></div>')
static = "<ul>" + "".join(f"<li><strong>{html.escape(q.replace('¿','').replace('?',''))}:</strong> {html.escape(a)}</li>" for q, a in cal_faq) + \
         "<li><strong>IVA semestral:</strong> segundo semestre en enero y primer semestre en julio, del 10 al 28 según el noveno dígito.</li>" \
         "<li><strong>Anexo transaccional (ATS):</strong> en el mes subsiguiente, del 10 al 28 según el noveno dígito.</li>" \
         "<li><strong>Impuesto a la renta:</strong> personas naturales en marzo y sociedades en abril, del 10 al 28 según el noveno dígito.</li>" \
         "<li><strong>Décimo cuarto sueldo:</strong> hasta el 15 de marzo en Costa y Galápagos, y hasta el 15 de agosto en Sierra y Amazonía.</li>" \
         "<li><strong>Predial de Quito:</strong> 10 % de descuento del 1 al 15 de enero; baja un punto cada quincena hasta el 30 de junio.</li>" \
         "<li><strong>Contribución a la Superintendencia de Compañías:</strong> hasta el 30 de septiembre.</li></ul>"
cal_body = (CAL_WIDGET.format(n=10) + '\n<h2>Calendario anual de obligaciones</h2>' + static +
            '<h2>Preguntas frecuentes</h2><div class="faq-list">' + "".join(
              f'<details class="faq-i"><summary>{html.escape(q)}</summary><div><p>{html.escape(a)}</p></div></details>' for q, a in cal_faq) + '</div>' +
            '<aside class="tip"><span class="eyebrow">Consejo del experto</span><p>¿Prefieres no estar pendiente de cada fecha? Con nuestro <a href="/outsourcing-contable-quito/">outsourcing contable</a> recibes alertas antes de cada vencimiento.</p></aside>')
cal_schema = [{"@context": "https://schema.org", "@type": "WebPage", "name": "Calendario tributario Ecuador", "url": CAL_URL, "inLanguage": "es-EC",
               "about": ["SRI", "IESS", "Superintendencia de Compañías", "Impuesto predial Quito"], "publisher": FIRMA},
              {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in cal_faq]}]
page = (head("Calendario tributario Ecuador 2027: vencimientos SRI, IESS y Supercias | SLP",
             "Calendario tributario de Ecuador actualizado automáticamente: próximos vencimientos del SRI, IESS, Superintendencia de Compañías, UAFE y predial de Quito.", CAL_URL, cal_schema)
        + "\n<body>\n" + header("") + "\n" +
        hero(crumbs([("Inicio", "/"), ("Calendario tributario", None)]), "Herramienta gratuita · Se actualiza sola",
             "Calendario tributario de Ecuador: lo que vence en los próximos días",
             "Los vencimientos del SRI, el IESS, la Superintendencia de Compañías, la UAFE y el Municipio de Quito, ordenados desde hoy.") +
        '<section class="section" style="padding-top:56px"><div class="wrap art-layout">\n<article class="art">\n' + cal_body + '\n</article>\n' +
        side("Hola, Strategic Leverage Partner. Quiero que me ayuden a cumplir mis vencimientos tributarios.") + '\n</div></section>\n' +
        FOOT.replace('</body>', '<script src="/assets/js/calendario.js?v=1" defer></script>\n</body>'))
write(f"{W}/calendario-tributario-ecuador/index.html", page)

# ---------- actualidad: portada ----------
p = f"{W}/actualidad/index.html"; a = open(p, encoding="utf-8").read()
if "cv-list" not in a:
    top = NOTICIAS[0]
    lead = (f'<a class="news lead-news rv" href="/actualidad/{top["slug"]}/"><span class="k">Lo más reciente · {top["k"]}</span><h2>{top["title"]}</h2>'
            f'<p>{top["card"]}</p><span class="meta"><time datetime="{top["date"]}">{top["fecha"]}</time> · Leer análisis completo</span></a>\n')
    cards = '<div class="news-grid light" style="margin-top:22px">' + "".join(
        f'<a class="news rv" href="/actualidad/{n["slug"]}/"><span class="k">{n["k"]}</span><h3>{n["title"]}</h3><p>{n["card"]}</p>'
        f'<span class="meta"><time datetime="{n["date"]}">{n["fecha"]}</time> · Leer análisis</span></a>' for n in NOTICIAS[1:]) + '</div>\n'
    old_lead = re.search(r'<a class="news lead-news rv".*?</a>\n', a, re.S).group(0)
    demoted = old_lead.replace('class="news lead-news rv"', 'class="news rv"').replace('Lo más reciente · ', '').replace('<h2>', '<h3>').replace('</h2>', '</h3>')
    widget = '<div style="margin-bottom:34px">' + CAL_WIDGET.format(n=5) + '<p style="margin-top:10px"><a class="link" href="/calendario-tributario-ecuador/">Ver calendario completo</a></p></div>\n'
    a = a.replace(old_lead, widget + lead + cards)
    a = a.replace('<div class="news-grid light" style="margin-top:22px"><a class="news rv"', '<div class="news-grid light" style="margin-top:22px">' + demoted.strip() + '<a class="news rv"', 1) if False else a
    # la nota anterior queda como primera tarjeta de la grilla existente
    a = a.replace(cards, cards.replace('</div>\n', '') + demoted + '</div>\n', 1)
    a = re.sub(r'<span class="eyebrow">Actualidad · [^<]*</span>', '<span class="eyebrow">Actualidad · Diciembre 2026 – Enero 2027</span>', a)
    a = a.replace('</body>', '<script src="/assets/js/calendario.js?v=1" defer></script>\n</body>')
    open(p, "w", encoding="utf-8").write(a)

# ---------- enlaces internos en el pie de todas las páginas ----------
FOOT_OLD = '<li><a href="/cumplimiento-normativo/">Cumplimiento normativo</a></li></ul></div>'
FOOT_NEW = ('<li><a href="/cumplimiento-normativo/">Cumplimiento normativo</a></li>'
            '<li><a href="/auditoria-externa-quito/">Auditoría externa</a></li><li><a href="/auditoria-forense-quito/">Auditoría forense</a></li>'
            '<li><a href="/outsourcing-contable-quito/">Outsourcing contable</a></li><li><a href="/asesoria-tributaria-sri-quito/">Asesoría tributaria SRI</a></li>'
            '<li><a href="/asesoria-apalancamiento-financiero-ecuador/">Asesoría en apalancamiento</a></li><li><a href="/planificacion-estrategica-empresarial/">Planificación estratégica</a></li>'
            '<li><a href="/cfo-externo-gerencia-financiera/">CFO externo</a></li><li><a href="/oficial-cumplimiento-uafe-ecuador/">Cumplimiento UAFE</a></li>'
            '<li><a href="/asesoria-zonas-francas-ecuador/">Zonas francas</a></li><li><a href="/calendario-tributario-ecuador/">Calendario tributario</a></li></ul></div>')
pages = [os.path.join(r, f) for r, _, fs in os.walk(W) if ".git" not in r for f in fs if f == "index.html"]
for pth in pages:
    t = open(pth, encoding="utf-8").read()
    if FOOT_OLD in t and "/auditoria-forense-quito/\">Auditoría forense" not in t:
        open(pth, "w", encoding="utf-8").write(t.replace(FOOT_OLD, FOOT_NEW))

# ---------- bloque de especialidades en /servicios/ y en la portada ----------
SPEC = ('<section class="section" style="padding-top:0"><div class="wrap"><div class="sec-head"><span class="eyebrow">Especialidades</span>'
        '<h2 style="margin-top:12px">Encuentra el servicio exacto que tu empresa necesita</h2></div><div class="spec-grid">' + "".join(
        f'<a href="/{s["slug"]}/"><b>{html.escape(s["service"])}</b><span>{html.escape(s["eyebrow"].split("·")[-1].strip())}</span></a>' for s in SERVICIOS) +
        '<a href="/calendario-tributario-ecuador/"><b>Calendario tributario en línea</b><span>Herramienta gratuita</span></a></div></div></section>\n')
for pth in [f"{W}/servicios/index.html", f"{W}/index.html"]:
    t = open(pth, encoding="utf-8").read()
    if "spec-grid" not in t:
        t = t.replace("</main>", SPEC + "</main>", 1)
        open(pth, "w", encoding="utf-8").write(t)
print("ok", len(pages), "páginas")
