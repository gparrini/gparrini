"""Gera os SVGs do README de perfil no visual do parrini.dev.

    python scripts/build.py            # tudo (cards estáticos + atividade)
    python scripts/build.py metrics    # só stats.svg, langs.svg e contrib-3d.svg

A parte de atividade consulta o GitHub com `gh api graphql`. Na Action, o
token vem do secret METRICS_TOKEN (precisa ler repositórios privados).
Na Action (.github/workflows/metrics.yml) isso roda todo dia às 03:00.
Só usa a biblioteca padrão.
"""
import base64
import json
import os
import subprocess
import sys
import zlib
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


def feature_card(slug, img, name, desc, stack, status, label):
    """Card largo do projeto mais novo: foto à esquerda, texto à direita."""
    w, h, pw = 880, 300, 440
    pic = data_uri(IMG / img)
    sw = len(status) * 6.8 + 24
    ch, _ = chips(stack, pw + 32, 248)
    body = f"""
    <defs><clipPath id="t"><path d="M0 24a24 24 0 0 1 24-24H{pw}V{h}H24a24 24 0 0 1-24-24z"/></clipPath></defs>
    <rect width="{w}" height="{h}" rx="24" fill="{DARK}"/>
    <image x="0" y="0" width="{pw}" height="{h}" href="{pic}" xlink:href="{pic}" clip-path="url(#t)" preserveAspectRatio="xMidYMid slice"/>
    <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="23.5" fill="none" stroke="rgba(255,255,255,0.06)"/>
    <rect x="{pw + 32}" y="32" width="{sw}" height="26" rx="13" fill="{ORANGE}"/>
    <text x="{pw + 32 + sw / 2}" y="49.5" text-anchor="middle" class="s" font-size="12" font-weight="700" fill="#fff">{escape(status)}</text>
    <text x="{w - 32}" y="49.5" text-anchor="end" class="s" font-size="12" font-weight="600" fill="{MUTED}">{escape(label)}</text>
    <text x="{pw + 32}" y="112" class="d" font-size="46" fill="#fff" letter-spacing=".5">{escape(name)}</text>
    {text_lines(wrap(desc, 50)[:5], pw + 32, 142, 21, "s", 14, MUTED)}
    {ch}
    """
    write(f"feature-{slug}.svg", svg(w, h, body, font_css(), f"{name}: {desc}"))


def wip():
    items = [
        ("DevCanvas", "Tela infinita de estudos: notas, PDFs e projetos", "React · Firebase"),
        ("CRM parrini.dev", "Prospecção, CRM e gestão de projetos do estúdio", "TypeScript · Supabase"),
        ("Repasses Escolares", "Previsão de repasses da alimentação escolar", "React · Supabase"),
        ("Garimpo", "Descoberta de produtos com experiência de swipe", "TypeScript"),
        ("Bola Cheia", "Agendamento de quadras: reservas, agenda e painel do dono", "HTML · Protótipo"),
    ]
    w = 880
    h = 40 + ((len(items) + 1) // 2) * 92 + 26
    css = font_css()
    rows = ""
    for i, (n, d, s) in enumerate(items):
        x = 32 + (i % 2) * 424
        if i == len(items) - 1 and len(items) % 2:
            x = 244  # último card sozinho fica centralizado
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



def city_svg(m):
    """Contribuições como uma cidade isométrica: cada dia é um prédio."""
    weeks = m["weeks"][-53:]
    days = [(wi, date.fromisoformat(d["date"]).isoweekday() % 7, d["contributionCount"], d["date"])
            for wi, wk in enumerate(weeks) for d in wk["contributionDays"]]
    counts = [c for *_, c, _ in days]
    mx = max(counts, default=1) or 1
    # maior sequência e melhor dia
    best = streak = cur = 0
    for c in counts:
        cur = cur + 1 if c else 0
        best = max(best, cur)
    # hoje ainda sem contribuição não quebra a sequência atual
    tail = counts[:-1] if counts and counts[-1] == 0 else counts
    streak = 0
    for c in reversed(tail):
        if not c:
            break
        streak += 1
    top_day = max(days, key=lambda d: d[2]) if days else None

    w, h = 880, 400
    WX, WY = 12.0, 2.5     # passo de uma semana na tela
    DX, DY = -7.2, 5.4     # passo de um dia na tela
    tile = 0.78            # fração do lote ocupada pelo prédio
    ox = (w - (len(weeks) * WX + 7 * -DX)) / 2 + 7 * -DX
    oy = 138
    pt = lambda u, v: (ox + u * WX + v * DX, oy + u * WY + v * DY)
    # (topo, face +semana, face +dia) por nível
    tones = [("#2a2a38", "#1f1f2a", "#191922"), ("#7a3a10", "#5e2c0c", "#4a2209"),
             ("#b04f08", "#8a3e06", "#6c3005"), ("#e06200", "#b04d00", "#8a3c00"),
             ("#ff8a2a", "#f06a00", "#c25500")]
    css = font_css() + (".fly{animation:fly %ds linear infinite}@keyframes fly{to{transform:translate(%dpx,%.1fpx)}}"
                        ".bob{animation:bob 1.6s ease-in-out infinite}@keyframes bob{50%%{transform:translateY(-3px)}}"
                        ".b{animation:up .9s cubic-bezier(.2,.8,.2,1) both}"
                        "@keyframes up{from{transform:translateY(14px);opacity:0}}") % (PLANE_LAP, PLANE_RUN, PLANE_RUN * WY / WX)
    blds = ""

    def windows(day, H, u0, u1, v0, v1):
        """Janelinhas nas duas fachadas visíveis; algumas acesas, outras apagadas."""
        if H < 12:
            return ""
        lit, off = [], []
        def quad(fn, s0, s1, z0, z1):
            ps = [fn(s0), fn(s1)]
            return ("M" + " L".join(f"{x:.1f},{y - z:.1f}" for (x, y), z in
                    [(ps[0], z0), (ps[1], z0), (ps[1], z1), (ps[0], z1)]) + "Z")
        faces = [(lambda t: pt(u1, v0 + t * (v1 - v0)), [(0.3, 0.7)]),            # fachada +semana
                 (lambda t: pt(u0 + t * (u1 - u0), v1), [(0.16, 0.42), (0.58, 0.84)])]  # fachada +dia
        z = 5.0
        floor = 0
        while z + 3 < H - 3:
            for fi, (fn, cols) in enumerate(faces):
                for ci, (s0, s1) in enumerate(cols):
                    on = zlib.crc32(f"{day}{floor}{fi}{ci}".encode()) % 100 < 55
                    (lit if on else off).append(quad(fn, s0, s1, z, z + 2.8))
            z += 6.5
            floor += 1
        out = ""
        if off:
            out += f'<path d="{"".join(off)}" fill="#000" fill-opacity=".28"/>'
        if lit:
            out += f'<path d="{"".join(lit)}" fill="#ffd98a" fill-opacity=".9"/>'
        return out
    for wi, dow, c, d in sorted(days, key=lambda t: (t[0] + t[1], t[1])):
        lvl = 0 if c == 0 else min(4, 1 + int(3 * c / mx + 0.25))
        H = 1.6 if c == 0 else 4 + 84 * (c / mx) ** 0.75
        pad = (1 - tile) / 2
        u0, u1, v0, v1 = wi + pad, wi + 1 - pad, dow + pad, dow + 1 - pad
        a, b, cc, dd = pt(u0, v0), pt(u1, v0), pt(u1, v1), pt(u0, v1)
        up = lambda p: (p[0], p[1] - H)
        poly = lambda ps, f: '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in ps) + f'" fill="{f}"/>'
        t, fw, fd = tones[lvl]
        g = (poly([b, cc, up(cc), up(b)], fw) +          # face voltada para +semana
             poly([dd, cc, up(cc), up(dd)], fd) +        # face voltada para +dia
             poly([up(a), up(b), up(cc), up(dd)], t))    # telhado
        g += windows(d, H, u0, u1, v0, v1)
        delay = f' style="animation-delay:{wi * 14}ms"' if c else ""
        blds += f'<g class="b"{delay}><title>{d}: {c}</title>{g}</g>'
        if top_day and d == top_day[3] and c:
            blds += "{kong}"  # o boneco entra logo depois do prédio mais alto

    plane, shadow, plane_x = plane_svg(pt, WX, WY, DX, DY, oy, w)
    kong, kong_css, kong_front = "", "", False
    if top_day and top_day[2]:
        H = 4 + 84
        kong, kong_css = kong_svg(pt, top_day[0] + .5, top_day[1] + .5, H, WX, WY, DX, DY, plane_x)
        kong_front = top_day[1] + .5 > PLANE_V  # mais perto da câmera que a rota do avião
    css += kong_css
    blds = blds.replace("{kong}", "" if kong_front else kong)

    def stat(x, label, value):
        return (f'<text x="{x}" y="{h - 46}" class="d" font-size="30" fill="#fff">{value}</text>'
                f'<text x="{x}" y="{h - 26}" class="s" font-size="11.5" fill="{MUTED}">{label}</text>')
    fmt = lambda n: f"{n:,}".replace(",", ".")
    stats = (stat(24, "contribuições no último ano", f'<tspan fill="{ORANGE}">{fmt(m["total"])}</tspan>') +
             stat(250, "maior sequência (dias)", best) +
             stat(430, "sequência atual (dias)", streak))
    if top_day:
        dd_, mm_ = top_day[3][8:], top_day[3][5:7]
        stats += stat(610, f"melhor dia ({dd_}/{mm_})", top_day[2])
    body = f"""
    <rect width="{w}" height="{h}" rx="22" fill="{DARK}"/>
    <text x="24" y="40" class="d" font-size="28" fill="#fff" letter-spacing=".5">CIDADE DE <tspan fill="{ORANGE}">COMMITS</tspan></text>
    <text x="{w - 24}" y="40" text-anchor="end" class="s" font-size="11.5" fill="{MUTED}">cada prédio é um dia · inclui repositórios privados</text>
    {shadow}
    {blds}
    {plane}
    {kong if kong_front else ""}
    {stats}
    """
    write("contrib-3d.svg", svg(w, h, body, css, f"Cidade 3D de contribuições: {m['total']} no último ano"))


def plane_svg(pt, WX, WY, DX, DY, oy, w):
    """Aviãozinho de voxels (pixel art isométrica) sobrevoando a cidade.

    Voa ao longo do eixo das semanas, acima do prédio mais alto, e projeta
    uma sombra no chão que acompanha o mesmo movimento."""
    import math
    k = 4.0  # tamanho do voxel em px
    lu, lv = math.hypot(WX, WY), math.hypot(DX, DY)
    eu, ev = (WX / lu * k, WY / lu * k), (DX / lv * k, DY / lv * k)
    P = lambda u, v, z: (u * eu[0] + v * ev[0], u * eu[1] + v * ev[1] - z * k)
    body, wing, glass, dark = "#ececf2", ORANGE, "#7cc4ff", "#3a3a48"
    vox = {}
    for u in range(0, 9):
        vox[(u, 0, 0)] = body                      # fuselagem
    for u in range(1, 8):
        vox[(u, 0, 1)] = body
    vox[(9, 0, 0)] = dark                          # nariz / hélice
    vox[(9, 0, 1)] = dark
    vox[(6, 0, 2)] = glass                         # cabine
    vox[(5, 0, 2)] = glass
    for v in range(-5, 6):
        vox[(4, v, 0)] = wing                      # asas
        vox[(5, v, 0)] = wing
    for v in range(-2, 3):
        vox[(0, v, 1)] = wing                      # estabilizador
    vox[(0, 0, 2)] = wing                          # leme
    vox[(0, 0, 3)] = wing
    vox[(1, 0, 2)] = body

    def shade(hexc, f):
        r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
        return "#%02x%02x%02x" % tuple(int(x * f) for x in (r, g, b))

    poly = lambda ps, f: ('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)
                          + f'" fill="{f}"/>')
    shapes = ""
    for (u, v, z), col in sorted(vox.items(), key=lambda t: (t[0][0] + t[0][1] + t[0][2], t[0][2])):
        a, b, c, d = P(u, v, z + 1), P(u + 1, v, z + 1), P(u + 1, v + 1, z + 1), P(u, v + 1, z + 1)
        b0, c0, d0 = P(u + 1, v, z), P(u + 1, v + 1, z), P(u, v + 1, z)
        if (u + 1, v, z) not in vox:
            shapes += poly([b, c, c0, b0], shade(col, .78))
        if (u, v + 1, z) not in vox:
            shapes += poly([d, c, c0, d0], shade(col, .6))
        if (u, v, z + 1) not in vox:
            shapes += poly([a, b, c, d], col)
    # sombra: só o contorno no chão (z = 0), achatada
    sh = ""
    for (u, v, z) in {(u, v, 0) for (u, v, _) in vox}:
        sh += poly([P(u, v, 0), P(u + 1, v, 0), P(u + 1, v + 1, 0), P(u, v + 1, 0)], "#000")

    v_mid, alt = PLANE_V, 118         # passa no meio da cidade, acima do prédio mais alto
    u0 = (-90 - pt(0, v_mid)[0]) / WX
    gx, gy = pt(u0, v_mid)
    plane = (f'<g transform="translate({gx:.1f},{gy - alt:.1f})"><g class="fly"><g class="bob">'
             f'{shapes}</g></g></g>')
    shadow = (f'<g transform="translate({gx:.1f},{gy:.1f})" opacity=".35"><g class="fly">'
              f'{sh}</g></g>')
    return plane, shadow, gx + 5 * (eu[0] + ev[0])  # x do meio do avião em t=0


PLANE_V = 3.2       # faixa (em dias) por onde o avião passa
PLANE_LAP = 16      # segundos para atravessar a cidade
PLANE_RUN = 1150    # px percorridos por volta


def kong_svg(pt, u, v, H, WX, WY, DX, DY, plane_x):
    """O bonequinho (assets/img/joinha.svg) em voxels no topo do prédio mais alto.

    Cada pixel da arte vira uma coluna de voxels com DEPTH de profundidade.
    Fica no telhado feito o King Kong: respira, e quando o avião passa
    ele se inclina para dar um tapa nele."""
    import math
    import re
    src = (IMG / "joinha.svg").read_text()
    vw, vh = (int(n) for n in re.search(r'viewBox="0 0 (\d+) (\d+)"', src).groups())
    px = {}
    for col, d in re.findall(r'<path fill="(#[0-9a-fA-F]{6})" d="([^"]+)"', src):
        for x, y, rw, rh in re.findall(r"M(\d+) (\d+)h(\d+)v(\d+)h-\d+z", d):
            x, y, rw, rh = int(x), int(y), int(rw), int(rh)
            for i in range(x, x + rw):
                for j in range(y, y + rh):
                    px[(i, j)] = col.lower()
    spark = "#e49405"
    DEPTH = 12
    # tamanho do voxel: cabe entre o telhado e o título
    k = .27  # bem pequeno: um detalhe no telhado (~25 px de altura)
    lu, lv = math.hypot(WX, WY), math.hypot(DX, DY)
    eu, ev = (WX / lu * k, WY / lu * k), (DX / lv * k, DY / lv * k)
    # (x da arte, profundidade, altura) → tela, com os pés (centro) na origem
    cx = vw / 2
    P = lambda x, d, z: ((x - cx) * eu[0] + d * ev[0], (x - cx) * eu[1] + d * ev[1] - z * k)
    def shade(hexc, f):
        r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
        return "#%02x%02x%02x" % tuple(min(255, int(c * f)) for c in (r, g, b))
    outline = "#040303"

    def inner(x, y, dx, dy):
        """Cor do boneco por trás do contorno: anda para dentro até sair do preto."""
        c = px.get((x, y))
        while c == outline:
            x, y = x + dx, y + dy
            c = px.get((x, y))
        return c or "#201f1f"
    # laterais e topo com as cores do próprio boneco, sombreadas pela perspectiva
    side = lambda x, y: shade(inner(x, y, -1, 0), .7)
    top = lambda x, y: shade(inner(x, y, 0, 1), 1.08)
    f, b = DEPTH / 2, -DEPTH / 2   # frente (+dia, para a câmera) e fundo
    q = lambda ps: "M" + "L".join(f"{x:.2f},{y:.2f}" for x, y in ps) + "Z"

    def layer(keep):
        """Paths de um subconjunto dos pixels: laterais e topos primeiro, frente por cima."""
        cells = {p: c for p, c in px.items() if keep(c)}
        out, run_col, run = "", None, ""
        # laterais e topos, de trás para frente (u + z crescente)
        for (x, y), c in sorted(cells.items(), key=lambda t: (t[0][0] - t[0][1], -t[0][1])):
            z0, z1 = vh - y - 1, vh - y
            ps = ""
            if (x, y - 1) not in cells:
                ps += q([P(x, f, z1), P(x + 1, f, z1), P(x + 1, b, z1), P(x, b, z1)])
                if run_col != top(x, y):
                    out += f'<path d="{run}" fill="{run_col}"/>' if run else ""
                    run_col, run = top(x, y), ""
                run += ps
            if (x + 1, y) not in cells:
                ps = q([P(x + 1, f, z0), P(x + 1, f, z1), P(x + 1, b, z1), P(x + 1, b, z0)])
                if run_col != side(x, y):
                    out += f'<path d="{run}" fill="{run_col}"/>' if run else ""
                    run_col, run = side(x, y), ""
                run += ps
        out += f'<path d="{run}" fill="{run_col}"/>' if run else ""
        # frente: trechos horizontais da mesma cor viram um quadrilátero só
        fronts = {}
        for y in range(vh):
            x = 0
            while x < vw:
                c = cells.get((x, y))
                if not c:
                    x += 1
                    continue
                x1 = x
                while cells.get((x1 + 1, y)) == c:
                    x1 += 1
                z0, z1 = vh - y - 1, vh - y
                fronts[c] = fronts.get(c, "") + q([P(x, f, z0), P(x1 + 1, f, z0), P(x1 + 1, f, z1), P(x, f, z1)])
                x = x1 + 1
        out += "".join(f'<path d="{d}" fill="{c}"/>' for c, d in fronts.items())
        return out

    body, sparks = layer(lambda c: c != spark), layer(lambda c: c == spark)
    gx, gy = pt(u, v)
    gy -= H
    # momento em que o avião passa por cima dele (fração da volta)
    t = min(.9, max(.1, (gx - plane_x) / PLANE_RUN))
    # prepara (inclina para longe), dá o tapa quando o avião chega e volta
    a, b_, c_, d_ = t - .09, t - .035, t - .005, t + .05
    css = (".k-in{animation:k-in .7s cubic-bezier(.3,1.6,.5,1) 1.3s both}"
           "@keyframes k-in{from{transform:translateY(-24px);opacity:0}}"
           ".k-br{animation:k-br 1.4s ease-in-out infinite}"
           "@keyframes k-br{50%{transform:scale(1.03,.97)}}"
           f".k-sw{{animation:k-sw {PLANE_LAP}s ease-in-out infinite}}"
           f"@keyframes k-sw{{0%,{a*100:.1f}%,{d_*100:.1f}%,100%{{transform:rotate(0)}}"
           f"{b_*100:.1f}%{{transform:rotate(10deg)}}{c_*100:.1f}%{{transform:rotate(-16deg)}}}}"
           ".k-sp{animation:k-sp 1.4s steps(2) infinite}@keyframes k-sp{50%{opacity:.15}}")
    # sombrinha no telhado
    sh = q([P(cx - 18, f, 0), P(cx + 16, f, 0), P(cx + 16, b, 0), P(cx - 18, b, 0)])
    svg_ = (f'<g transform="translate({gx:.1f},{gy:.1f})"><g class="k-in">'
            f'<path d="{sh}" fill="#000" fill-opacity=".35"/>'
            f'<g class="k-sw"><g class="k-br">{body}<g class="k-sp">{sparks}</g></g></g></g></g>')
    return svg_, css


# ───────────────────────── main ─────────────────────────

def static(m):
    header()
    for n, name, slug in [("01", "SOBRE", "sobre"), ("02", "PROJETOS EM DESTAQUE", "destaque"),
                          ("03", "CLIENTES E SISTEMAS", "clientes"), ("04", "PESQUISA E CONQUISTAS", "pesquisa"),
                          ("05", "EM CONSTRUÇÃO", "construcao"), ("06", "STACK", "stack"),
                          ("07", "ATIVIDADE", "atividade"), ("08", "CONTATO", "contato")]:
        title(n, name, slug)
    about(m["total"])
    feature_card("display", "display.webp", "DISPLAY DE MESA", "Um celular velho que virou painel de mesa: mostra minhas entregas do Notion, marca hábitos, abre programas no PC e recebe os alertas do meu assistente. A case é impressa em 3D.",
                 ["JavaScript", "Node.js", "Android", "Notion API"], "Novo", "Projeto pessoal")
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
    city_svg(metrics)
