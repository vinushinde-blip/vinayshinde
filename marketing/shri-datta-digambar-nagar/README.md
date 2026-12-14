# श्री दत्त दिगंबर नगर: Poster and social media kit

All copy, figures and contact details come from the project brochure (`Datta_Digambar_Nagar_Brochure_with_logo.pdf`).
Brand: deep green `#0e3b39`, gold `#e3a21a`, cream `#f7e6bc`; Mukta + Baloo 2 type; Silkroute Developers emblem.

## Print (`print/`)

| File | Size | Use |
|---|---|---|
| `poster-A2-print.pdf` | 426 x 600 mm (A2 + 3 mm bleed), vector text | **Send this to the printer.** Scales cleanly to A3, A1 or A0 (same proportions). |
| `poster-A2.jpg` | 4830 x 6804 px (~290 dpi at A2) | For printers who ask for a JPG; also good for WhatsApp/email preview. |
| `standee-3x6ft-print.pdf` | 36.5 x 72.5 in (3 x 6 ft + 0.25 in bleed), vector text | Roll-up standee. |
| `standee-3x6ft.jpg` | 3504 x 6960 px (~96 dpi at full size) | JPG version for flex printers. |
| `hoarding-20x10ft-scale-1-4-print.pdf` | 60 x 30 in, **1:4 scale** | Hoarding / flex banner. Tell the printer to print at 400%. Same file works for 40x20, 30x15 and 12x6 ft (all 2:1). |
| `hoarding-20x10ft.jpg` | 12000 x 6000 px (50 dpi at 20 x 10 ft) | Full-size JPG for flex printing. |

**Print notes**
- Files are RGB. Ask the printer to convert to CMYK with their profile and to show a proof first: bright gold can print slightly duller.
- Keep the 3 mm bleed on the poster; the printer trims it off.
- The QR code opens the Google Maps location (`maps.app.goo.gl/t7dXujhXis22nJN39`). It was tested on every file.

## Social media (`social/`)

| File | Size | Use |
|---|---|---|
| `instagram-post-4x5.png` | 1080 x 1350 | Instagram / Facebook feed post, WhatsApp share |
| `square-1x1.png` | 1080 x 1080 | Instagram / Facebook / LinkedIn / WhatsApp |
| `story-9x16.png` | 1080 x 1920 | Instagram & Facebook Stories, WhatsApp Status, Reel cover (kept inside safe zones) |
| `carousel/carousel-01…06.png` | 1080 x 1350 each | 6-slide carousel: cover → at a glance → location → amenities → plot sizes → contact |
| `facebook-cover-1640x624.png` | 1640 x 624 | Facebook page cover (content kept in the centre for mobile) |
| `link-preview-1200x630.png` | 1200 x 630 | Website / WhatsApp link preview, LinkedIn, X |
| `youtube/youtube-thumb-hero-ad.png` | 1280 x 720 | Thumbnail for *Cop Hero Ad* video |
| `youtube/youtube-thumb-corporate.png` | 1280 x 720 | Thumbnail for *Corporate* video |
| `youtube/youtube-thumb-explainer.png` | 1280 x 720 | Thumbnail for *Explainer* video |

## Editing

Everything is generated from HTML/CSS, so text changes are quick:

1. Change wording, numbers or phone numbers in `src/content.mjs` (layout tweaks live in `src/formats/*.mjs`, colours in `src/styles.css`).
2. Rebuild (needs Node and Playwright):

```bash
cd src && node build.mjs              # everything
cd src && node build.mjs poster       # just one format (name prefix)
```

Fonts (Mukta, Baloo 2) are SIL Open Font License, free for commercial use.
