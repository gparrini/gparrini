"""Gera os SVGs do README de perfil no visual do parrini.dev.

    python scripts/build.py            # tudo (cards estáticos + atividade)
    python scripts/build.py metrics    # só stats.svg, langs.svg e heatmap.svg

A parte de atividade consulta o GitHub com `gh api graphql`. Na Action, o
token vem do secret METRICS_TOKEN (precisa ler repositórios privados).
Só usa a biblioteca padrão.
"""
import base64
import json
import os
import subprocess
import sys
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
IMG = ROOT / "assets" / "img"
OUT = ROOT / "profile"
USER = "gparrini"

# Paleta do parrini.dev
BG = "#0d0d0d"
DARK = "#18181f"
LIGHT = "#e0e0e8"
ORANGE = "#f06a00"
TEXT_DARK = "#0d0d12"
TEXT_MID = "#60607a"
MUTED = "#a1a1aa"
BORDER = "#27272a"


# ───────────────────────── utilidades ─────────────────────────

def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def data_uri(path: Path) -> str:
    mime = {".webp": "image/webp", ".jpg": "image/jpeg", ".gif": "image/gif",
            ".png": "image/png"}[path.suffix]
    return f"data:{mime};base64,{b64(path)}"


def font_css(display=True, sans=True) -> str:
    css = ""
    if display:
        css += ("@font-face{font-family:'Bebas';src:url(data:font/woff2;base64,"
                f"{b64(FONTS / 'BebasNeue.woff2')}) format('woff2');}}")
    if sans:
        css += ("@font-face{font-family:'Grotesk';font-weight:300 700;"
                f"src:url(data:font/woff2;base64,{b64(FONTS / 'SpaceGrotesk.woff2')})"
                " format('woff2');}")
    css += (".d{font-family:'Bebas','Bebas Neue',Impact,sans-serif;}"
            ".s{font-family:'Grotesk','Space Grotesk',system-ui,sans-serif;}")
    return css


def svg(w, h, body, css="", label=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">'
            f"<style>{css}</style>{body}</svg>")


def wrap(text, max_chars):
    lines, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + (1 if cur else 0) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}" if cur else word
    if cur:
        lines.append(cur)
    return lines


def text_lines(lines, x, y, lh, cls, size, fill, weight=400):
    out = []
    for i, line in enumerate(lines):
        out.append(f'<text x="{x}" y="{y + i * lh}" class="{cls}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{fill}">{escape(line)}</text>')
    return "".join(out)


def chips(items, x, y, dark=True):
    """Pílulas de tecnologia; devolve (svg, largura_total)."""
    out, cx = [], x
    for it in items:
        w = int(len(it) * 6.6 + 20)
        fill = "rgba(255,255,255,0.06)" if dark else "rgba(0,0,0,0.05)"
        stroke = "rgba(255,255,255,0.08)" if dark else "rgba(0,0,0,0.08)"
        color = "#d4d4dc" if dark else TEXT_DARK
        out.append(f'<rect x="{cx}" y="{y}" width="{w}" height="24" rx="12" fill="{fill}" stroke="{stroke}"/>'
                   f'<text x="{cx + w / 2}" y="{y + 16}" text-anchor="middle" class="s" font-size="11.5" '
                   f'font-weight="600" fill="{color}">{escape(it)}</text>')
        cx += w + 6
    return "".join(out), cx - x


def write(name, content):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"  profile/{name}  {len(content) // 1024} KB")


def logo(x, y, dark_text=True):
    color = TEXT_DARK if dark_text else "#ffffff"
    return (f'<rect x="{x}" y="{y}" width="30" height="30" rx="7" fill="{DARK}"/>'
            f'<text x="{x + 15}" y="{y + 19.5}" text-anchor="middle" class="s" font-size="10.5" '
            f'font-weight="700" fill="#fff">&lt;/&gt;</text>'
            f'<text x="{x + 40}" y="{y + 20}" class="s" font-size="14" font-weight="700" '
            f'letter-spacing="0.4" fill="{color}">PARRINI <tspan fill="{ORANGE}">DEV</tspan></text>')


# ───────────────────────── cards estáticos ─────────────────────────

def header():
    w, h = 880, 330
    gif = data_uri(IMG / "Giuseppe.gif")
    css = font_css() + """
      .f1{animation:float 4s ease-in-out infinite}
      .f2{animation:float 4s ease-in-out .15s infinite}
      .bob{animation:bob 3.2s ease-in-out infinite}
      .pulse{animation:pulse 2s ease-in-out infinite;transform-origin:center;transform-box:fill-box}
      @keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
      @keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
      @keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}
    """
    body = f"""
    <defs>
      <radialGradient id="glow" cx="50%" cy="50%" r="50%">
        <stop offset="0" stop-color="{ORANGE}" stop-opacity=".55"/>
        <stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/>
      </radialGradient>
      <clipPath id="card"><rect width="{w}" height="{h}" rx="26"/></clipPath>
      <pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">
        <circle cx="2" cy="2" r="1.2" fill="{TEXT_DARK}" opacity=".07"/>
      </pattern>
    </defs>
    <g clip-path="url(#card)">
      <rect width="{w}" height="{h}" fill="{LIGHT}"/>
      <rect width="{w}" height="{h}" fill="url(#dots)"/>
      <rect x="560" y="0" width="320" height="{h}" fill="{DARK}"/>
      <circle cx="720" cy="175" r="150" fill="url(#glow)"/>
      <g class="bob">
        <image x="625" y="78" width="192" height="192" href="{gif}" xlink:href="{gif}"
               style="image-rendering:pixelated" preserveAspectRatio="xMidYMid meet"/>
      </g>
      <rect x="612" y="284" width="216" height="28" rx="14" fill="rgba(255,255,255,0.06)" stroke="rgba(255,255,255,0.1)"/>
      <circle class="pulse" cx="630" cy="298" r="5" fill="#22c55e"/>
      <text x="642" y="302.5" class="s" font-size="12" font-weight="600" fill="#e8e8f4">Disponível para novos projetos</text>
    </g>
    {logo(36, 30)}
    <text x="36" y="148" class="d f1" font-size="104" fill="{TEXT_DARK}">GIUSEPPE</text>
    <text x="36" y="236" class="d f2" font-size="104" fill="{TEXT_DARK}">PARRINI<tspan fill="{ORANGE}">.</tspan></text>
    <text x="38" y="274" class="s" font-size="15" font-weight="700" fill="{TEXT_DARK}">Desenvolvedor Full Stack · Engenharia de Software na UFG</text>
    <text x="38" y="298" class="s" font-size="13.5" fill="{TEXT_MID}">Estagiário no SENAI/CNI · Fundador do <tspan font-weight="700" fill="{ORANGE}">parrini.dev</tspan></text>
    """
    write("header.svg", svg(w, h, body, css,
                            "Giuseppe Parrini: desenvolvedor Full Stack, Engenharia de Software na UFG, "
                            "estagiário no SENAI/CNI e fundador do parrini.dev"))


def title(n, name, slug):
    w, h = 880, 64
    css = font_css(sans=False) + f"""
      .t{{fill:{TEXT_DARK}}} .l{{stroke:#d0d7de}}
      @media (prefers-color-scheme: dark){{ .t{{fill:#ffffff}} .l{{stroke:{BORDER}}} }}
    """
    body = (f'<text x="0" y="48" class="d" font-size="44" fill="{ORANGE}">{n}</text>'
            f'<text x="{24 + len(n) * 18}" y="48" class="d t" font-size="44">{escape(name)}</text>'
            f'<line x1="{40 + len(n) * 18 + len(name) * 17.5}" y1="33" x2="{w}" y2="33" class="l" stroke-width="2" stroke-dasharray="2 8" stroke-linecap="round"/>')
    write(f"title-{slug}.svg", svg(w, h, body, css, f"{n} {name}"))


def about(total_contrib):
    w, h = 880, 300
    av = data_uri(IMG / "avatar.jpg")
    bio = ("Sou estudante de Engenharia de Software na UFG, com foco em desenvolvimento Full Stack "
           "e cibersegurança. Trabalho como estagiário no SENAI/CNI automatizando processos com "
           "Python e, pelo parrini.dev, crio sites e sistemas para pequenos negócios. Gosto de unir "
           "performance, usabilidade e segurança no que construo.")
    stats = [("+2", "anos de experiência"), ("+20", "projetos entregues"),
             (f"{total_contrib:,}".replace(",", "."), "contribuições em 12 meses")]
    css = font_css() + ".pulse{animation:p 2s ease-in-out infinite}@keyframes p{50%{opacity:.35}}"
    st = ""
    for i, (num, lab) in enumerate(stats):
        y = 72 + i * 74
        st += (f'<text x="662" y="{y + 34}" class="d" font-size="50" fill="{ORANGE}">{escape(num)}</text>'
               f'<text x="662" y="{y + 54}" class="s" font-size="12.5" fill="{MUTED}">{escape(lab)}</text>')
    body = f"""
    <defs><clipPath id="av"><circle cx="70" cy="70" r="38"/></clipPath></defs>
    <rect width="{w}" height="{h}" rx="26" fill="{DARK}"/>
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="25.5" fill="none" stroke="rgba(255,255,255,0.06)"/>
    <circle cx="70" cy="70" r="41" fill="none" stroke="{ORANGE}" stroke-width="2"/>
    <image x="32" y="32" width="76" height="76" href="{av}" xlink:href="{av}" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>
    <circle cx="100" cy="100" r="8" fill="{DARK}"/><circle class="pulse" cx="100" cy="100" r="5.5" fill="#22c55e"/>
    <text x="128" y="64" class="s" font-size="22" font-weight="700" fill="#fff">Giuseppe Parrini</text>
    <text x="128" y="88" class="s" font-size="13.5" fill="{MUTED}">Desenvolvedor Full Stack Freelancer · Goiás, Brasil</text>
    <line x1="32" y1="132" x2="600" y2="132" stroke="{BORDER}"/>
    <text x="32" y="162" class="d" font-size="24" fill="#fff" letter-spacing="1">SOBRE</text>
    {text_lines(wrap(bio, 82), 32, 190, 22, "s", 14, "#d4d4dc")}
    <line x1="628" y1="32" x2="628" y2="{h - 32}" stroke="{BORDER}"/>
    <text x="662" y="62" class="d" font-size="24" fill="#fff" letter-spacing="1">EM NÚMEROS</text>
    {st}
    """
    write("about.svg", svg(w, h, body, css, "Sobre: " + bio))


def repo_card(slug, name, desc, stack, lang_color, status, status_on=True):
    """Card de repositório (sem imagem), fundo escuro."""
    w, h = 430, 210
    css = font_css()
    st_fill = ORANGE if status_on else "rgba(255,255,255,0.08)"
    st_text = "#fff" if status_on else MUTED
    sw = len(status) * 6.8 + 22
    ch, _ = chips(stack, 24, 166)
    body = f"""
    <rect width="{w}" height="{h}" rx="22" fill="{DARK}"/>
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="21.5" fill="none" stroke="rgba(255,255,255,0.06)"/>
    <rect x="24" y="24" width="34" height="34" rx="9" fill="rgba(255,255,255,0.07)" stroke="rgba(255,255,255,0.06)"/>
    <path transform="translate(32 32) scale(1.125)" fill="#bbbbd8" d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"/>
    <rect x="{w - 24 - sw}" y="29" width="{sw}" height="24" rx="12" fill="{st_fill}"/>
    <text x="{w - 24 - sw / 2}" y="45" text-anchor="middle" class="s" font-size="11.5" font-weight="700" fill="{st_text}">{escape(status)}</text>
    <text x="24" y="98" class="d" font-size="34" fill="#fff" letter-spacing=".5">{escape(name)}</text>
    {text_lines(wrap(desc, 56)[:3], 24, 122, 18, "s", 12.5, MUTED)}
    <circle cx="{w - 30}" cy="178" r="6" fill="{lang_color}"/>
    {ch}
    """
    write(f"repo-{slug}.svg", svg(w, h, body, css, f"{name}: {desc}"))


def project_card(slug, img, name, sub, stack, status, dot_on, label=None):
    """Card de projeto no estilo do portfólio: imagem em cima, informações embaixo."""
    w, h = 430, 330
    pic = data_uri(IMG / img)
    css = font_css()
    sw = len(status) * 6.8 + 24
    ch, _ = chips(stack, 22, 286)
    dot = "#22c55e" if dot_on else "#71717a"
    label = label or ("No ar" if dot_on else "Privado")
    body = f"""
    <defs><clipPath id="t"><path d="M0 22a22 22 0 0 1 22-22h386a22 22 0 0 1 22 22v188H0z"/></clipPath></defs>
    <rect width="{w}" height="{h}" rx="22" fill="{DARK}"/>
    <image x="0" y="0" width="{w}" height="210" href="{pic}" xlink:href="{pic}" clip-path="url(#t)" preserveAspectRatio="xMidYMid slice"/>
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="21.5" fill="none" stroke="rgba(255,255,255,0.06)"/>
    <rect x="16" y="16" width="{sw}" height="26" rx="13" fill="{ORANGE}"/>
    <text x="{16 + sw / 2}" y="33.5" text-anchor="middle" class="s" font-size="12" font-weight="700" fill="#fff">{escape(status)}</text>
    <text x="22" y="244" class="s" font-size="19" font-weight="700" fill="#fff">{escape(name)}</text>
    <text x="22" y="266" class="s" font-size="13" fill="{MUTED}">{escape(sub)}</text>
    <circle cx="{w - 34 - len(label) * 7.4}" cy="239" r="4.5" fill="{dot}"/>
    <text x="{w - 22}" y="243.5" text-anchor="end" class="s" font-size="12" font-weight="600" fill="{MUTED}">{label}</text>
    {ch}
    """
    write(f"project-{slug}.svg", svg(w, h, body, css, f"{name}: {sub}"))


def wip():
    items = [
        ("DevCanvas", "Tela infinita de estudos: notas, PDFs e projetos", "React · Firebase"),
        ("CRM parrini.dev", "Prospecção, CRM e gestão de projetos do estúdio", "TypeScript · Supabase"),
        ("Repasses Escolares", "Previsão de repasses da alimentação escolar", "React · Supabase"),
        ("Garimpo", "Descoberta de produtos com experiência de swipe", "TypeScript"),
    ]
    w, h = 880, 250
    css = font_css()
    rows = ""
    for i, (n, d, s) in enumerate(items):
        x = 32 + (i % 2) * 424
        y = 40 + (i // 2) * 92
        rows += (f'<rect x="{x}" y="{y}" width="392" height="76" rx="16" fill="rgba(0,0,0,0.04)" stroke="rgba(0,0,0,0.07)"/>'
                 f'<text x="{x + 18}" y="{y + 28}" class="s" font-size="15.5" font-weight="700" fill="{TEXT_DARK}">{escape(n)}</text>'
                 f'<text x="{x + 374}" y="{y + 28}" text-anchor="end" class="s" font-size="11" font-weight="700" fill="{ORANGE}">{escape(s)}</text>'
                 f'<text x="{x + 18}" y="{y + 52}" class="s" font-size="12.5" fill="{TEXT_MID}">{escape(d)}</text>')
    body = f"""
    <rect width="{w}" height="{h}" rx="26" fill="{LIGHT}"/>
    {rows}
    <text x="{w / 2}" y="{h - 14}" text-anchor="middle" class="s" font-size="12" fill="{TEXT_MID}">Repositórios privados enquanto estão em desenvolvimento</text>
    """
    write("wip.svg", svg(w, h, body, css, "Em construção: " + "; ".join(f"{n}: {d}" for n, d, _ in items)))


def footer():
    w, h = 880, 150
    css = font_css() + ".f{animation:f 4s ease-in-out infinite}@keyframes f{50%{transform:translateY(-3px)}}"
    body = f"""
    <defs><clipPath id="k"><rect width="{w}" height="{h}" rx="26"/></clipPath></defs>
    <rect width="{w}" height="{h}" rx="26" fill="{DARK}"/>
    <circle cx="{w - 90}" cy="75" r="120" fill="{ORANGE}" opacity=".12" clip-path="url(#k)"/>
    <text x="36" y="82" class="d f" font-size="58" fill="#fff">VAMOS CONSTRUIR ALGO<tspan fill="{ORANGE}">?</tspan></text>
    <text x="38" y="114" class="s" font-size="14" fill="{MUTED}">Aberto a freelas, estágios e boas conversas sobre tecnologia.</text>
    {logo(w - 170, 98, dark_text=False)}
    """
    write("footer.svg", svg(w, h, body, css, "Vamos construir algo? Aberto a freelas, estágios e boas conversas sobre tecnologia."))


# ───────────────────────── atividade (GitHub) ─────────────────────────

QUERY = """
query($login:String!, $cursor:String) {
  user(login:$login) {
    contributionsCollection {
      totalCommitContributions restrictedContributionsCount totalPullRequestContributions
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
    repositories(first:100, after:$cursor, ownerAffiliations:OWNER, isFork:false) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes { homepageUrl languages(first:10, orderBy:{field:SIZE, direction:DESC}) { edges { size node { name color } } } }
    }
  }
}
"""


def gh_graphql(cursor=None):
    cmd = ["gh", "api", "graphql", "-f", f"query={QUERY}", "-F", f"login={USER}"]
    if cursor:
        cmd += ["-f", f"cursor={cursor}"]
    gh = os.environ.get("GH_BIN", "gh")
    cmd[0] = gh
    return json.loads(subprocess.check_output(cmd))["data"]["user"]


IGNORE_LANGS = {"Jupyter Notebook", "ShaderLab", "HLSL", "Batchfile"}


def fetch():
    data = gh_graphql()
    repos = list(data["repositories"]["nodes"])
    page = data["repositories"]["pageInfo"]
    while page["hasNextPage"]:
        more = gh_graphql(page["endCursor"])["repositories"]
        repos += more["nodes"]
        page = more["pageInfo"]
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            if n in IGNORE_LANGS:
                continue
            langs.setdefault(n, [0, e["node"]["color"] or "#888"])
            langs[n][0] += e["size"]
    cc = data["contributionsCollection"]
    return {
        "total": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "private": cc["restrictedContributionsCount"],
        "prs": cc["totalPullRequestContributions"],
        "repos": data["repositories"]["totalCount"],
        "live": sum(1 for r in repos if r["homepageUrl"]),
        "langs": sorted(langs.items(), key=lambda kv: -kv[1][0]),
        "weeks": cc["contributionCalendar"]["weeks"],
    }


def stats_svg(m):
    w, h = 430, 250
    css = font_css()
    items = [(m["total"], "contribuições em 12 meses"), (m["private"], "em repositórios privados"),
             (m["repos"], "repositórios"), (m["live"], "projetos com deploy no ar")]
    cells = ""
    for i, (v, lab) in enumerate(items):
        x = 24 + (i % 2) * 196
        y = 74 + (i // 2) * 82
        cells += (f'<rect x="{x}" y="{y}" width="186" height="70" rx="14" fill="rgba(255,255,255,0.04)" stroke="rgba(255,255,255,0.06)"/>'
                  f'<text x="{x + 16}" y="{y + 38}" class="d" font-size="36" fill="{ORANGE}">{f"{v:,}".replace(",", ".")}</text>'
                  f'<text x="{x + 16}" y="{y + 57}" class="s" font-size="11" fill="{MUTED}">{escape(lab)}</text>')
    body = f"""
    <rect width="{w}" height="{h}" rx="22" fill="{DARK}"/>
    <text x="24" y="50" class="d" font-size="28" fill="#fff" letter-spacing=".5">ESTATÍSTICAS</text>
    <text x="{w - 24}" y="48" text-anchor="end" class="s" font-size="11" fill="{MUTED}">inclui repositórios privados</text>
    {cells}
    """
    write("stats.svg", svg(w, h, body, css, f"{m['total']} contribuições nos últimos 12 meses, {m['repos']} repositórios"))


def langs_svg(m):
    w, h = 430, 250
    css = font_css()
    top = m["langs"][:6]
    total = sum(v[0] for _, v in top) or 1
    bar, x = "", 24
    for name, (size, color) in top:
        bw = (w - 48) * size / total
        bar += f'<rect x="{x}" y="72" width="{max(bw - 2, 1)}" height="12" fill="{color}"/>'
        x += bw
    legend = ""
    for i, (name, (size, color)) in enumerate(top):
        lx = 24 + (i % 2) * 196
        ly = 120 + (i // 2) * 38
        legend += (f'<circle cx="{lx + 6}" cy="{ly - 4}" r="6" fill="{color}"/>'
                   f'<text x="{lx + 20}" y="{ly}" class="s" font-size="13" font-weight="600" fill="#e8e8f4">{escape(name)}</text>'
                   f'<text x="{lx + 180}" y="{ly}" text-anchor="end" class="s" font-size="12" fill="{MUTED}">{100 * size / total:.1f}%</text>')
    body = f"""
    <defs><clipPath id="b"><rect x="24" y="72" width="{w - 48}" height="12" rx="6"/></clipPath></defs>
    <rect width="{w}" height="{h}" rx="22" fill="{DARK}"/>
    <text x="24" y="50" class="d" font-size="28" fill="#fff" letter-spacing=".5">LINGUAGENS</text>
    <text x="{w - 24}" y="48" text-anchor="end" class="s" font-size="11" fill="{MUTED}">por volume de código</text>
    <g clip-path="url(#b)">{bar}</g>
    {legend}
    """
    write("langs.svg", svg(w, h, body, css, "Linguagens mais usadas: " + ", ".join(n for n, _ in top)))


def heatmap_svg(m):
    weeks = m["weeks"][-53:]
    cell, gap = 12, 3
    w = 48 + len(weeks) * (cell + gap) + 24
    w = max(w, 880)
    h = 210
    css = font_css() + "rect.c{animation:in .6s ease-out both}@keyframes in{from{opacity:0}}"
    levels = ["#232330", "#5a2e0f", "#8f430a", "#c45604", ORANGE]
    mx = max((d["contributionCount"] for wk in weeks for d in wk["contributionDays"]), default=1) or 1
    ox = (w - len(weeks) * (cell + gap) + gap) / 2
    cells, months, last_month = "", "", None
    nomes = "jan fev mar abr mai jun jul ago set out nov dez".split()
    for wi, wk in enumerate(weeks):
        for d in wk["contributionDays"]:
            dow = date.fromisoformat(d["date"]).isoweekday() % 7
            c = d["contributionCount"]
            lvl = 0 if c == 0 else min(4, 1 + int(3 * c / mx + 0.25))
            cells += (f'<rect class="c" x="{ox + wi * (cell + gap):.1f}" y="{62 + dow * (cell + gap)}" width="{cell}" height="{cell}" '
                      f'rx="3" fill="{levels[lvl]}" style="animation-delay:{wi * 5}ms"><title>{d["date"]}: {c}</title></rect>')
        mth = date.fromisoformat(wk["contributionDays"][0]["date"]).month
        if mth != last_month and wi < len(weeks) - 2:
            months += f'<text x="{ox + wi * (cell + gap):.1f}" y="54" class="s" font-size="11" fill="{MUTED}">{nomes[mth - 1]}</text>'
            last_month = mth
    legend = "".join(f'<rect x="{w - 130 + i * 16}" y="{h - 28}" width="12" height="12" rx="3" fill="{c}"/>' for i, c in enumerate(levels))
    body = f"""
    <rect width="{w}" height="{h}" rx="22" fill="{DARK}"/>
    <text x="24" y="36" class="d" font-size="28" fill="#fff" letter-spacing=".5">CONTRIBUIÇÕES · <tspan fill="{ORANGE}">{m['total']:,}</tspan> NO ÚLTIMO ANO</text>
    {months}{cells}
    <text x="{w - 138}" y="{h - 18}" text-anchor="end" class="s" font-size="11" fill="{MUTED}">menos</text>
    {legend}
    <text x="{w - 46}" y="{h - 18}" class="s" font-size="11" fill="{MUTED}">mais</text>
    """.replace(f"{m['total']:,}", f"{m['total']:,}".replace(",", "."))
    write("heatmap.svg", svg(w, h, body, css, f"{m['total']} contribuições no último ano"))


# ───────────────────────── main ─────────────────────────

def static(m):
    header()
    for n, name, slug in [("01", "SOBRE", "sobre"), ("02", "PROJETOS EM DESTAQUE", "destaque"),
                          ("03", "CLIENTES E SISTEMAS", "clientes"), ("04", "PESQUISA E CONQUISTAS", "pesquisa"),
                          ("05", "EM CONSTRUÇÃO", "construcao"), ("06", "STACK", "stack"),
                          ("07", "ATIVIDADE", "atividade"), ("08", "CONTATO", "contato")]:
        title(n, name, slug)
    about(m["total"])
    repo_card("consumo-obd", "CONSUMO OBD", "App Android para multimídia de carro: lê o consumo via OBD-II ELM327 por Bluetooth, registra abastecimentos e calcula a autonomia.",
              ["Kotlin", "Compose", "Room", "Supabase"], "#A97BFF", "Android")
    repo_card("dda", "ENDLESS RUNNER DDA", "Jogo 2D na Unity cuja dificuldade é ajustada em tempo real por um agente de IA local em Python. Projeto de Iniciação Científica.",
              ["Unity", "C#", "Python", "IA"], "#178600", "Pesquisa")
    repo_card("rd-busca", "RD BUSCA SENAI", "Nova interface de busca dos Recursos Didáticos do SENAI, com a base real de recursos e saída em pacote SCORM.",
              ["JavaScript", "SCORM", "Vercel"], "#f1e05a", "No ar")
    repo_card("blog", "BLOG PARRINI.DEV", "Diário técnico: um artigo por atividade da Iniciação Científica, do projeto de extensão e dos estudos.",
              ["Astro", "Markdown", "RSS"], "#ff5a03", "No ar")
    repo_card("teleprompter", "TELEPROMPTER IPHONE", "Teleprompter que roda no Safari do iPhone e grava o vídeo enquanto você lê o roteiro.",
              ["JavaScript", "MediaRecorder", "iOS"], "#f1e05a", "No ar")
    repo_card("portfolio", "PARRINI.DEV", "Meu portfólio: links, projetos, certificados e habilidades num só lugar.",
              ["HTML", "CSS", "JavaScript"], "#e34c26", "No ar")
    project_card("iloog", "iloog.webp", "iLoog Delivery", "Site de delivery", ["HTML", "CSS", "JavaScript"], "Cliente", True)
    project_card("skull", "skull.webp", "Skull Multimarcas", "Catálogo integrado ao Maqplan e biolink", ["HTML", "CSS", "Maqplan"], "Cliente", True)
    project_card("mecanica", "mecanica.webp", "Mecânica S.A", "Sistema de gestão para oficina", ["React", "Supabase", "TypeScript"], "Sistema interno", False, "Privado")
    project_card("senai", "senai.webp", "Contratos SENAI", "Sistema web de gestão de contratos", ["React", "TanStack Start", "Cloudflare"], "Sistema interno", False, "Interno")
    project_card("bolao", "bolao.webp", "Bolão 2026", "Web app · PWA", ["React", "FastAPI", "PostgreSQL"], "Produto próprio", True)
    project_card("ufg-calendar", "ufg-calendar.webp", "UFG Calendar", "PWA de agenda acadêmica para o SIGAA", ["PWA", "Playwright"], "Extensão UFG", True, "Em testes")
    project_card("ic", "iniciacao-cientifica.webp", "Iniciação Científica", "Gamificação adaptativa com IA · 2026/27", ["Unity", "Python", "Agentes"], "Pesquisa", False, "Em andamento")
    project_card("hackathon", "hackathon.webp", "Hackathon PMI-DF", "2º lugar com o Krill Radar (KrillTech)", ["JavaScript", "Node.js"], "2º lugar", False, "Protótipo")
    wip()
    footer()


if __name__ == "__main__":
    print("Consultando o GitHub...")
    metrics = fetch()
    print(f"  {metrics['total']} contribuições, {metrics['repos']} repositórios")
    if len(sys.argv) < 2 or sys.argv[1] != "metrics":
        static(metrics)
    else:
        about(metrics["total"])
    stats_svg(metrics)
    langs_svg(metrics)
    heatmap_svg(metrics)
