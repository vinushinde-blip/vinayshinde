# Font Catalog

Fonts to suggest, grouped by role. Everything in the main list is **free and open-licensed (SIL Open Font License)**, available from Google Fonts and usable in commercial work, on the web and in print.

## Your own fonts
If the user has their own or licensed fonts, list them here and prefer them. To list fonts installed on a computer:
- **macOS:** Font Book, or `system_profiler SPFontsDataType | grep "Family:" | sort -u`
- **Windows (PowerShell):** `Get-ChildItem C:\Windows\Fonts | Select-Object Name`
- **Linux:** `fc-list : family | sort -u`

| Font | Licence | Use for |
|---|---|---|
| *(add yours here)* | | |

## Sans-serif: UI, body text, modern brands
| Font | Character | Good for |
|---|---|---|
| **Inter** | Neutral, highly readable on screens | UI, dashboards, body text |
| **Geist** | Clean, technical, slightly geometric | Developer and tech brands |
| **IBM Plex Sans** | Engineered, friendly | Corporate, tech, documentation |
| **Source Sans 3** | Humanist, calm | Long-form web text |
| **DM Sans** | Geometric, soft | Startups, product marketing |
| **Manrope** | Modern, semi-condensed | Fintech, SaaS |
| **Plus Jakarta Sans** | Friendly geometric | Consumer apps |
| **Work Sans** | Wide, plain | Headlines and body |
| **Figtree** | Rounded, approachable | Friendly brands |
| **Atkinson Hyperlegible** | Made for low-vision readers | Accessibility-first products |
| **Noto Sans** | Covers almost every script | Multilingual products |

## Display: headlines, posters, social
| Font | Character | Good for |
|---|---|---|
| **Space Grotesk** | Quirky, techy | Tech brands, posters |
| **Syne** | Wide, artistic | Creative studios, events |
| **Archivo / Archivo Black** | Strong grotesque | Bold headlines, sports |
| **Bricolage Grotesque** | Expressive, variable | Editorial, trendy brands |
| **Anton / Bebas Neue** | Tall, condensed, all caps | Posters, impact headlines |
| **Unbounded** | Wide, rounded | Web3, playful tech |
| **Clash Display / General Sans** | *(Fontshare, free licence)* | Modern brand headlines |

## Serif: editorial, premium, trust
| Font | Character | Good for |
|---|---|---|
| **Fraunces** | Soft, "wonky" old-style, variable | Food, lifestyle, editorial |
| **Playfair Display** | High contrast, elegant | Fashion, luxury headlines |
| **Instrument Serif** | Condensed, refined | Modern editorial, portfolios |
| **DM Serif Display** | Bold, high contrast | Headlines |
| **Newsreader** | Built for reading on screen | Articles, long-form |
| **Source Serif 4** | Sturdy, readable | Reports, body text |
| **Lora** | Calligraphic, warm | Blogs, books |
| **Libre Caslon** | Classic book type | Literary, heritage |
| **EB Garamond** | Classic old-style | Books, academic |

## Monospace: code, data, technical accents
**JetBrains Mono**, **IBM Plex Mono**, **Geist Mono**, **Fira Code**, **Space Mono** (display).

## Handwritten and script: use sparingly
**Caveat** (casual notes), **Kalam** (marker), **Dancing Script** (elegant script). Use only for short accents, never for body text.

## Proven pairings
| Headline | Body | Mood |
|---|---|---|
| Fraunces | Inter | Warm, editorial |
| Playfair Display | Source Sans 3 | Elegant, classic |
| Instrument Serif | Geist | Refined, modern |
| Space Grotesk | IBM Plex Sans | Technical, confident |
| Archivo Black | Work Sans | Bold, energetic |
| Bebas Neue | DM Sans | Loud posters |
| DM Serif Display | DM Sans | Matched family, simple |
| Syne | Manrope | Creative, contemporary |
| IBM Plex Serif | IBM Plex Sans | Corporate, coherent |

## Choosing fonts
1. **Start from the brand's personality.** Trustworthy → humanist sans or sturdy serif. Premium → high-contrast serif. Playful → rounded sans. Technical → grotesque or mono accents.
2. **Contrast the pair:** serif + sans, or display + neutral. Don't pair two similar sans fonts.
3. **Check the basics:** language support, weights you need (at least regular, medium, bold), tabular figures for data, and a variable version for the web.
4. **Licensing:** OFL fonts are free for any use. Commercial fonts such as Graphik, Canela, GT America or Söhne need a paid licence for each use (desktop, web, app). Suggest them only if the user says they own them.
5. **Web performance:** use at most 2 families and 4 weights. Use `font-display: swap`, and subset when possible.
