# Social Media Specs: Sizes and Safe Zones

Sizes in pixels. These presets match `scripts/social_resize.py --list`.
Platforms change their specs often. Before high-stakes work, check the platform's own help page. Last reviewed December 2026.

## General rules
- **Design at the listed size or 2x.** Export JPG (photos) or PNG (text, logos, flat colour). Keep files under 5 MB unless the platform allows more.
- **sRGB colour only.** Platforms strip or misread other colour profiles.
- **Text is easiest to read at 4:5 or 9:16.** Vertical formats take up the most screen space in mobile feeds.
- **Keep key content out of the edges.** Leave about a 5% margin everywhere, plus the platform-specific zones below.

## Instagram
| Format | Size | Ratio | Notes |
|---|---|---|---|
| Feed square | 1080x1080 | 1:1 | |
| Feed portrait | 1080x1350 | 4:5 | Largest feed footprint. Default choice. |
| Feed 3:4 | 1080x1440 | 3:4 | The profile grid shows posts as 3:4. Keep key content inside the middle 1080x1350 area. |
| Feed landscape | 1080x566 | 1.91:1 | Small in the feed. Avoid for text. |
| Story / Reel | 1080x1920 | 9:16 | See safe zone below. |
| Carousel | Same as feed | | Every slide uses the first slide's ratio. |

**Story/Reel safe zone:** keep text and logos out of the **top ~250 px** (profile name, progress bar) and the **bottom ~340 px** (reply bar, captions, buttons). For Reels, also keep the **right ~120 px** clear for the like/comment/share icons. The safe area is about 1080x1330, centred a little above the middle.

## Facebook
| Format | Size | Ratio |
|---|---|---|
| Feed image | 1080x1350 (or 1080x1080) | 4:5 / 1:1 |
| Link preview (Open Graph) | 1200x630 | 1.91:1 |
| Page cover | 1640x624 (shown at 820x312 on desktop) | ~2.63:1 |
| Story | 1080x1920 | 9:16 |

The cover is cropped differently on mobile, which shows more of the centre and less of the sides. Keep content in the middle ~1200x624. The profile photo covers the bottom-left on desktop.

## LinkedIn
| Format | Size | Ratio |
|---|---|---|
| Landscape post / link | 1200x627 | 1.91:1 |
| Square post | 1080x1080 | 1:1 |
| Portrait post | 1080x1350 | 4:5 |
| Personal banner | 1584x396 | 4:1 |
| Company cover | 1128x191 | ~5.9:1 |
| Document (PDF carousel) | 1080x1350 per page | 4:5 |

**Banner:** the profile photo covers the bottom-left (about the left 30% of the lower half on desktop, and the centre-left on mobile). Put text on the right half.

## X (Twitter)
| Format | Size | Ratio |
|---|---|---|
| Single image | 1600x900 | 16:9 |
| Portrait image | 1080x1350 | 4:5 (may be cropped in the timeline) |
| Header | 1500x500 | 3:1 |

**Header:** the profile photo covers the bottom-left. The top and bottom ~60 px may be cropped on some screens.

## YouTube
| Format | Size | Notes |
|---|---|---|
| Thumbnail | 1280x720 | Under 2 MB. The timestamp covers the bottom-right corner. |
| Channel banner | 2560x1440 | **Safe area for all devices: centre 1546x423.** |
| Shorts | 1080x1920 | Same safe zones as Reels. |

## TikTok
1080x1920 (9:16). Keep the **bottom ~420 px** clear (caption, music) and the **right ~140 px** (action buttons). Keep the top ~150 px clear too.

## Pinterest
Standard pin 1000x1500 (2:3). Longer pins get cropped in the feed. Put the title in the top third.

## Website share images
Open Graph / Twitter card: **1200x630**. Link previews are often shown as small as ~300 px wide, so use large type and at most ~6 words.
