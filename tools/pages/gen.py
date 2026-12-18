"""Generator for CivicsWA's pages. Run: python3 tools/pages/gen.py

The page head, banner, navigation, footer, guide and Engage templates, search
tags, sitemap, stylesheet and small shared scripts come from the shared page
builder in the Civics engine (engine/pages/framework.py), so CivicsWA, CivicsID
and CivicsOR share one build and one look. This file holds what is CivicsWA's
own: the guides (guides_wa.py, guides_wa_es.py), the Engage sections, and the
main part of each other page, kept as HTML in tools/pages/body/.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "engine" / "pages"))
import guides_wa  # noqa: E402
import guides_wa_es  # noqa: E402
from framework import Site  # noqa: E402

site = Site()
G, GE = guides_wa.G, guides_wa_es.G
BODY = HERE / "body"

# ---------- guides ----------
for slug, g in G.items():
    site.guide(slug, g, alt=("../es/guides/" + slug + ".html") if slug in GE else "../es/engage.html")
for slug, g in GE.items():
    assert slug in G, slug  # every Spanish guide has an English twin
    site.guide(slug, g, lang="es", alt="../../guides/" + slug + ".html")
print(len(G), "guides and", len(GE), "Spanish guides written")

# ---------- Engage ----------
SECTIONS = [
    [
        "Start here",
        [
            [
                "reps.html",
                "Who represents you",
                "Enter your address to see your city, county, state and federal representatives."
            ],
            [
                "guides/contact-your-representatives.html",
                None,
                "Picking the right office and writing a message that gets read."
            ]
        ]
    ],
    [
        "Your city and county",
        [
            [
                "guides/local-government.html",
                "How local government works",
                "Counties, cities and the special districts that run schools, ports, fire and more."
            ],
            [
                "guides/speak-at-a-public-meeting.html",
                None,
                "Your rights under Washington's open meetings law, and how to use two minutes well."
            ],
            [
                "guides/your-neighborhood.html",
                None,
                "Getting problems fixed, finding out what's planned and getting neighbors organized."
            ],
            [
                "guides/your-school-board.html",
                None,
                "What the board decides, how to speak at a meeting, and how to run."
            ],
            [
                "guides/local-ballot-measures.html",
                None,
                "Levies, bonds, and why a school bond can get 58 percent and still fail."
            ]
        ]
    ],
    [
        "Washington State",
        [
            [
                "guides/legislature.html",
                "How the Legislature works",
                "Who's in it, the session calendar, how a bill moves, cutoffs, and where your voice counts."
            ],
            [
                "guides/weigh-in-on-a-state-bill.html",
                None,
                "Four ways to tell the Legislature what you think, and the deadlines that catch people."
            ],
            [
                "guides/state-budgets.html",
                "The three state budgets and how to influence each",
                "Operating, capital and transportation, and when each is open to input."
            ],
            [
                "guides/boards-and-commissions.html",
                None,
                "How residents get appointed to state, county and city boards."
            ],
            [
                "guides/public-disclosure-commission.html",
                None,
                "Following the money in Washington campaigns and lobbying."
            ],
            [
                "guides/state-agencies.html",
                None,
                "A short directory for the most common needs, and what to do when you're stuck."
            ],
            [
                "guides/running-for-office.html",
                "Running for office",
                "Which offices are up when, filing week, and campaign finance basics."
            ],
            [
                "guides/state-initiatives.html",
                None,
                "The three paths for voters, signature counts and deadlines."
            ]
        ]
    ],
    [
        "The federal government",
        [
            [
                "guides/federal-offices.html",
                None,
                "The House, Senate and President, and the Constitution's requirements for each."
            ],
            [
                "guides/courts.html",
                None,
                "Washington's state courts and the federal courts, side by side."
            ],
            [
                "guides/constitution.html",
                None,
                "The U.S. and Washington constitutions, and how each one changes."
            ],
            [
                "guides/federal-agencies.html",
                None,
                "Casework, commenting on rules and requesting records."
            ],
            [
                "guides/federal-budget.html",
                None,
                "Appropriations, the fiscal year, and community project requests."
            ]
        ]
    ],
    [
        "Skills and everyday",
        [
            [
                "guides/two-minute-pitch.html",
                None,
                "A simple shape for making your case in the time you get."
            ],
            [
                "guides/read-a-bill-or-agenda.html",
                None,
                "Bill prefixes, strike-throughs, consent agendas and packets."
            ],
            [
                "guides/media-literacy.html",
                "Media literacy",
                "Quick habits for sorting good information from bad."
            ],
            [
                "guides/volunteer-and-public-service.html",
                None,
                "Where to find volunteer roles and government jobs."
            ],
            [
                "guides/problem-to-policy.html",
                None,
                "Finding the right level of government and shaping a specific ask."
            ]
        ]
    ]
]
SECTIONS_ES = [
    [
        "Empiece aquí",
        [
            [
                "reps.html",
                "Quién lo representa",
                "Escriba su dirección para ver a sus representantes de la ciudad, el condado, el estado y el gobierno federal."
            ],
            [
                "guides/contact-your-representatives.html",
                None,
                "Cómo escoger la oficina correcta y escribir un mensaje que sí se lea."
            ]
        ]
    ],
    [
        "Su ciudad y su condado",
        [
            [
                "guides/local-government.html",
                "Cómo funciona el gobierno local",
                "Los condados, las ciudades y los distritos especiales que manejan las escuelas, los puertos, los bomberos y más."
            ],
            [
                "guides/speak-at-a-public-meeting.html",
                None,
                "Sus derechos según la ley de reuniones públicas abiertas de Washington, y cómo aprovechar dos minutos."
            ],
            [
                "guides/your-neighborhood.html",
                None,
                "Cómo lograr que se arreglen los problemas, enterarse de lo que se planea y organizar a sus vecinos."
            ],
            [
                "guides/your-school-board.html",
                None,
                "Qué decide la junta, cómo hablar en una reunión y cómo postularse."
            ],
            [
                "guides/local-ballot-measures.html",
                None,
                "Los impuestos (levies), los bonos, y por qué un bono escolar puede recibir el 58 por ciento y aun así no aprobarse."
            ]
        ]
    ],
    [
        "El estado de Washington",
        [
            [
                "guides/legislature.html",
                "Cómo funciona la Legislatura",
                "Quiénes la forman, el calendario de la sesión, cómo avanza un proyecto de ley, las fechas límite y dónde cuenta su voz."
            ],
            [
                "guides/weigh-in-on-a-state-bill.html",
                None,
                "Cuatro formas de decirle a la Legislatura lo que piensa, y las fechas límite que toman a la gente por sorpresa."
            ],
            [
                "guides/state-budgets.html",
                "Los tres presupuestos estatales y cómo influir en cada uno",
                "El operativo, el de capital y el de transporte, y cuándo cada uno está abierto a opiniones."
            ],
            [
                "guides/boards-and-commissions.html",
                None,
                "Cómo se nombra a residentes en las juntas estatales, del condado y de la ciudad."
            ],
            [
                "guides/public-disclosure-commission.html",
                None,
                "Cómo seguir el dinero en las campañas y el cabildeo de Washington."
            ],
            [
                "guides/state-agencies.html",
                None,
                "Un directorio corto para las necesidades más comunes, y qué hacer cuando un trámite se atasca."
            ],
            [
                "guides/running-for-office.html",
                "Cómo postularse para un cargo",
                "Qué cargos se eligen y cuándo, la semana de inscripción y lo básico del financiamiento de campañas."
            ],
            [
                "guides/state-initiatives.html",
                None,
                "Los tres caminos para los votantes, cuántas firmas se necesitan y las fechas límite."
            ]
        ]
    ],
    [
        "El gobierno federal",
        [
            [
                "guides/federal-offices.html",
                None,
                "La Cámara de Representantes, el Senado y la Presidencia, y los requisitos de la Constitución para cada uno."
            ],
            [
                "guides/courts.html",
                None,
                "Las cortes estatales de Washington y las cortes federales, una al lado de la otra."
            ],
            [
                "guides/constitution.html",
                None,
                "Las constituciones de EE. UU. y de Washington, y cómo cambia cada una."
            ],
            [
                "guides/federal-agencies.html",
                None,
                "Ayuda con trámites, comentarios sobre reglas y solicitudes de registros."
            ],
            [
                "guides/federal-budget.html",
                None,
                "Las asignaciones, el año fiscal y las solicitudes de fondos para proyectos comunitarios."
            ]
        ]
    ],
    [
        "Habilidades y vida diaria",
        [
            [
                "guides/two-minute-pitch.html",
                None,
                "Una forma sencilla de presentar su caso en el tiempo que le den."
            ],
            [
                "guides/read-a-bill-or-agenda.html",
                None,
                "Los prefijos de los proyectos de ley, el texto tachado, las agendas de consentimiento y los paquetes de documentos."
            ],
            [
                "guides/media-literacy.html",
                "Alfabetización mediática",
                "Hábitos rápidos para distinguir la buena información de la mala."
            ],
            [
                "guides/volunteer-and-public-service.html",
                None,
                "Dónde encontrar oportunidades de voluntariado y empleos en el gobierno."
            ],
            [
                "guides/problem-to-policy.html",
                None,
                "Cómo encontrar el nivel de gobierno correcto y darle forma a una petición concreta."
            ]
        ]
    ]
]
site.engage(SECTIONS, G, title="Washington civics guides: how to take part | CivicsWA",
            desc="Plain-language guides to how government works in Washington and where you can step in.",
            h1="Engage: how to take part, from your block to Congress.",
            lede="Plain-language guides to how government works in Washington and where you can step in. Every guide lists its sources so you can check them yourself.",
            foot="Guides are written in plain language, list their sources, and are built to work with screen readers.",
            after='', alt="es/engage.html")
site.engage(SECTIONS_ES, GE, lang="es", title="Participe | CivicsWA",
            desc="Guías en lenguaje sencillo sobre cómo funciona el gobierno en Washington y dónde puede participar.",
            h1="Participe: cómo tomar parte, desde su cuadra hasta el Congreso.",
            lede="Guías en lenguaje sencillo sobre cómo funciona el gobierno en Washington y dónde puede participar. Cada guía cita sus fuentes para que usted pueda verificarlas.",
            foot="Las guías están escritas en lenguaje sencillo, citan sus fuentes y funcionan con lectores de pantalla.",
            after='\n  <p class="muted">Las guías enlazan a muchas fuentes oficiales que solo están en inglés. Cada enlace lo indica con “(en inglés)”.</p>', alt="../engage.html")

# ---------- the other pages ----------
# path, browser title, search description, share title, skip link, nav entry,
# footer line, extra script hosts, scripts after the footer. The main part of
# each page is in tools/pages/body/ (es_ in front for the Spanish ones).
REPS_SCRIPTS = " https://webgis.dor.wa.gov https://services.arcgis.com"
CURRENT = {"./": "calendar", "reps.html": "reps", "federal.html": "federal", "hearings.html": "hearings", "coverage.html": ""}
PAGES = [
    ('index.html', 'CivicsWA: Washington public meetings calendar and guides',
     'See when your city council, county, school board and the Legislature are meeting, and learn how to speak up.',
     'CivicsWA: Washington public meetings calendar and guides', ('#events', 'Skip to events'), './',
     'Listings come straight from public agency calendars and are refreshed every night. <span id="updated"></span> Schedules change, so confirm with the host before you go.',
     "", '<script src="app.js"></script>\n<script src="spotlight.js"></script>'),
    ('reps.html', 'Who represents me in Washington? | CivicsWA',
     'Enter a Washington street address to see every district you live in, from Congress to fire, library and port districts, and how to reach your representatives.',
     'Who represents me in Washington?', ('#results', 'Skip to results'), 'reps.html',
     "State legislators come from the Washington State Legislature's public member list and members of Congress from a public roster, both refreshed nightly. County links cover all 39 counties, and city links cover 163 cities and towns.",
     REPS_SCRIPTS, '<script src="local.js"></script>\n<script src="districts.js"></script>\n<script src="reps.js"></script>'),
    ('coverage.html', 'Coverage | CivicsWA',
     'Which Washington counties, cities, school districts and library boards CivicsWA reads, and when each calendar was last read.',
     'Coverage', ('#coverage', 'Skip to content'), '',
     'Guides are written in plain language, list their sources, and are built to work with screen readers.',
     "", '<script src="coverage.js"></script>'),
    ('disaster.html', 'Disaster Help: Apply for FEMA Assistance in Washington | CivicsWA',
     'Federal disaster declarations in Washington that are taking applications from homeowners and renters, with deadlines, recovery centers and where else to get help.',
     'Disaster Help: Apply for FEMA Assistance in Washington', ('#apply', 'Skip to disaster aid you can apply for'), '',
     'Declarations and deadlines come from FEMA’s public data (OpenFEMA) and are refreshed every night. <span id="updated"></span> Recovery centers and local links are added by hand from FEMA, state and local government announcements. FEMA can extend a deadline or add counties, so check DisasterAssistance.gov before you act.',
     "", '<script src="disaster.js"></script>'),
    ('federal.html', 'Congress and Federal Rules: Have Your Say | CivicsWA',
     'What the U.S. House is scheduled to vote on, federal rules open for public comment, and how to reach Washington’s members of Congress.',
     'Congress and Federal Rules: Have Your Say', ('#votes', 'Skip to the votes'), 'federal.html',
     'The House floor schedule comes from the House’s own “Bills This Week” feed and proposed rules from the Federal Register; both are refreshed every night. <span id="updated"></span> CivicsWA lists what’s scheduled and links the official text. We don’t take positions on bills or rules. Schedules change, so check the official page before you act.',
     "", '<script src="federal.js"></script>'),
    ('hearings.html', 'This Week in Olympia | CivicsWA',
     'Every Washington Legislature committee meeting by day: which bills are up, which hearings take public testimony, and where to sign in.',
     'This Week in Olympia', ('#hearings', 'Skip to the meetings'), 'hearings.html',
     'Committee meetings come from the Legislature’s own committee schedule and are refreshed every night. <span id="updated"></span> Topics are matched by keyword from the committee’s name and each bill’s description, so they’re a guide, not an official category. Agendas change, so check the Legislature’s page before you go.',
     "", '<script src="hearings.js"></script>'),
    ('playbook.html', 'Playbook moved to Engage | CivicsWA',
     'The CivicsWA playbook is now Engage: plain-language guides to how government works in Washington and where you can step in.',
     'Engage', ('#moved', 'Skip to content'), '',
     'Guides are written in plain language, list their sources, and are built to work with screen readers.',
     "", ''),
    ('about.html', 'About | CivicsWA',
     'Who runs CivicsWA, where its meeting listings come from, how current they are, and how to report a mistake.',
     'About', ('#about', 'Skip to content'), '',
     'Guides are written in plain language, list their sources, and are built to work with screen readers.',
     "", ''),
    ('privacy.html', 'Privacy | CivicsWA',
     'CivicsWA has no accounts or ads, and it uses Google Analytics to count visits.',
     'Privacy', ('#privacy', 'Skip to content'), '',
     'Guides are written in plain language, list their sources, and are built to work with screen readers.',
     "", ''),
    ('es/index.html', 'Participe | CivicsWA',
     'Vea cuándo se reúnen su concejo municipal, su condado, su junta escolar y la Legislatura, y aprenda cómo hacerse oír.',
     'Participe', ('#events', 'Ir a las reuniones'), './',
     'Los listados vienen directamente de los calendarios de las agencias públicas y se actualizan cada noche. <span id="updated"></span> Los horarios cambian; confirme con el organizador antes de ir.',
     "", '<script src="../app.js"></script>\n<script src="../spotlight.js"></script>'),
    ('es/reps.html', 'CivicsWA: quién lo representa',
     'Escriba una dirección de Washington para ver todos los distritos donde usted vive, desde el Congreso hasta los distritos de bomberos, bibliotecas y puertos, y cómo comunicarse con quienes lo representan.',
     'CivicsWA: quién lo representa', ('#results', 'Ir a los resultados'), 'reps.html',
     'Los legisladores estatales vienen de la lista pública de miembros de la Legislatura del Estado de Washington, y los miembros del Congreso vienen de una lista pública. Ambas se actualizan cada noche. Los enlaces de los condados cubren los 39 condados, y los enlaces de las ciudades cubren 163 ciudades y pueblos.',
     REPS_SCRIPTS, '<script src="../local.js"></script>\n<script src="../districts.js"></script>\n<script src="../reps.js"></script>'),
    ('es/coverage.html', 'Cobertura | CivicsWA',
     'Qué condados, ciudades, distritos escolares y juntas de bibliotecas de Washington lee CivicsWA, y cuándo se leyó cada calendario por última vez.',
     'Cobertura', ('#coverage', 'Ir al contenido'), 'coverage.html',
     'Las guías están escritas en lenguaje sencillo, indican sus fuentes y están hechas para funcionar con lectores de pantalla.',
     "", '<script src="../coverage.js"></script>'),
    ('es/disaster.html', 'Ayuda por desastres: solicite asistencia de FEMA en Washington | CivicsWA',
     'Las declaraciones federales de desastre en Washington que aceptan solicitudes de propietarios e inquilinos, con fechas límite, centros de recuperación y otros lugares donde pedir ayuda.',
     'Ayuda por desastres: solicite asistencia de FEMA en Washington', ('#apply', 'Ir a la ayuda que puede solicitar'), '',
     'Las declaraciones y fechas límite vienen de los datos públicos de FEMA (OpenFEMA) y se actualizan cada noche. <span id="updated"></span> Los centros de recuperación y los enlaces locales se agregan a mano a partir de anuncios de FEMA y de los gobiernos estatal y locales. FEMA puede extender una fecha límite o agregar condados, así que revise DisasterAssistance.gov antes de actuar.',
     "", '<script src="../disaster.js"></script>'),
    ('es/federal.html', 'El Congreso y las reglas federales: dé su opinión | CivicsWA',
     'Qué votará la Cámara de Representantes de EE. UU., qué reglas federales aceptan comentarios del público y cómo comunicarse con los miembros del Congreso de Washington.',
     'El Congreso y las reglas federales: dé su opinión', ('#votes', 'Ir a las votaciones'), 'federal.html',
     'El calendario de la Cámara viene de su propia lista “Bills This Week” y las reglas propuestas del Federal Register (Registro Federal); ambos se actualizan cada noche. <span id="updated"></span> CivicsWA muestra lo que está programado y enlaza el texto oficial. No tomamos posición sobre proyectos de ley ni reglas. Los calendarios cambian, así que revise la página oficial antes de actuar.',
     "", '<script src="../federal.js"></script>'),
    ('es/hearings.html', 'Esta semana en Olympia | CivicsWA',
     'Cada reunión de los comités de la Legislatura de Washington, día por día: qué proyectos de ley se tratan, qué audiencias reciben testimonio del público y dónde registrarse.',
     'Esta semana en Olympia', ('#hearings', 'Ir a las reuniones'), 'hearings.html',
     'Las reuniones de los comités vienen del propio calendario de comités de la Legislatura y se actualizan cada noche. <span id="updated"></span> Los temas se asignan por palabras clave del nombre del comité y de la descripción de cada proyecto de ley, así que son una guía, no una categoría oficial. Las agendas cambian, así que revise la página de la Legislatura antes de ir.',
     "", '<script src="../hearings.js"></script>'),
    ('es/about.html', 'Acerca de CivicsWA',
     'Quién maneja CivicsWA, de dónde vienen los listados de reuniones, qué tan actualizados están y cómo reportar un error.',
     'Acerca de CivicsWA', ('#about', 'Ir al contenido'), '',
     'CivicsWA es gratis y no le pide nada.',
     "", ''),
    ('es/privacy.html', 'Privacidad | CivicsWA',
     'CivicsWA no tiene cuentas ni anuncios, y usa Google Analytics para contar las visitas.',
     'Privacidad', ('#privacy', 'Ir al contenido'), '',
     'CivicsWA es gratis y no le pide nada.',
     "", ''),
]
for path, title, desc, share, skip, current, foot, scripts, tail in PAGES:
    body = (BODY / path.replace("/", "_")).read_text()
    es = path.startswith("es/")
    alt = path[3:] if es else "es/" + path
    if not (site.out / alt).exists() and alt.replace("es/", "") != path:
        alt = None
    alt_href = None
    if es:
        alt_href = "../" + path[3:] if path[3:] != "index.html" else "../"
    elif (BODY / ("es_" + path)).exists():
        alt_href = "es/" + (path if path != "index.html" else "")
    site.page(path, body="\n" + body, title=title, desc=desc, share=share or None, skip=skip,
              current=CURRENT.get(current, ""), alt=alt_href, foot=foot, scripts=scripts,
              tail=("\n" + tail) if tail else "")
print(len(PAGES), "other pages written")

# es/acerca.html was the Spanish About page's address; send old links on.
site.write("es/acerca.html", """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url=about.html"><link rel="canonical" href="https://civicswa.org/es/about.html">
<title>Acerca de CivicsWA</title></head>
<body><p><a href="about.html">Acerca de CivicsWA</a></p></body></html>
""")

site.finish("A free calendar of what Washington's city councils, county commissions, school and library boards and the Legislature are deciding, with plain-language guides to taking part.",
            "Un calendario gratuito de lo que deciden los concejos municipales, las comisiones de condado, las juntas escolares y de bibliotecas y la Legislatura de Washington, con guías en lenguaje sencillo para participar.")
