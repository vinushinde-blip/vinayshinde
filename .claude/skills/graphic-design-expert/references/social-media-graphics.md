# Social Media Graphics: A Strategic Guide

How to make social graphics that get attention and get understood. Use this together with `social-media-specs.md`, which covers sizes.

## 1. One message, one proof point
Each graphic says **one thing** and backs it up with **one piece of evidence**.
- **Message:** the single idea someone should remember. Write it in ≤ 8 words before you design anything.
- **Proof point:** one number, quote, product shot, before/after or result.
- Anything else goes in the caption, a carousel slide or the landing page.

> Weak: "Our new platform offers speed, security, integrations and 24/7 support."
> Strong: "Reports in 3 seconds, not 3 minutes." + a screenshot of the report.

## 2. The 1-second test
People decide in about a second whether to stop scrolling. At thumbnail size (about 30% scale) check:
- Can you read the headline?
- Is there **one** obvious focal point?
- Is it clearly different from the posts around it?

Shrink the design to 300 px wide and look again. If the message disappears, simplify.

## 3. Hierarchy
1. **Hook:** headline or striking image, the largest element
2. **Proof:** the number, image or quote that backs it up
3. **Brand:** logo or colour, small and consistent in position
4. **Action (optional):** short and specific ("Save this", "Link in bio")

Limit each graphic to 3 type sizes and 2 typefaces.

## 4. Text on images
- **≤ 20 words** on a single image. Put longer explanations in a carousel.
- Headline size: at least **60-80 px** on a 1080 px-wide canvas. Body text at least **32 px**.
- Contrast: ≥ 4.5:1 for text (`scripts/color_utils.py contrast`). For text over photos, use a solid panel, a gradient scrim (black at 0→60% opacity), or a blurred area behind it.
- Left-aligned text is easier to read than centred text when it's longer than 2 lines.

## 5. Formats that work
| Format | Best for | Tips |
|---|---|---|
| **Carousel** | Teaching, step-by-step, lists | Slide 1 = hook only. Last slide = summary + CTA. Keep a consistent grid and slide numbers. |
| **Single stat** | Proof, announcements | Huge number + one-line context + source. |
| **Quote card** | Testimonials, thought leadership | Real face + name + role builds trust. Keep the quote ≤ 25 words. |
| **Before / after** | Product results, redesigns | Same framing on both sides. Clear labels. |
| **Native-style / lo-fi** | Reach on TikTok, Reels, LinkedIn | Can outperform polished ad-style graphics. Real photos beat stock. |
| **Meme / trend format** | Awareness, community | Only when it fits the brand voice. They date quickly. |

## 6. Current trends (late 2026)
- **Authenticity over polish:** real people, behind-the-scenes and "made by a human" textures tend to beat glossy stock.
- **Vertical first:** design for 4:5 and 9:16, then adapt to 1:1 and 16:9.
- **Bold, expressive type:** oversized headlines, variable fonts, type as the main image.
- **Recognisable brand system** rather than one-off designs: the same colours, type and layout grid across posts, so people recognise you before they read the name.
- **Accessibility as standard:** alt text, captions on video, good contrast, no meaning carried by colour alone.
- **Disclose AI imagery** where the platform or audience expects it. Avoid AI-generated faces in testimonials.

## 7. Platform tone
- **Instagram:** visual first, aspirational but personal. Carousels for saves.
- **LinkedIn:** insight and proof. Clean charts, document carousels, real faces. Less hype.
- **X:** fast and conversational. Strong single images, simple charts.
- **TikTok / Reels / Shorts:** native video. Text overlays in safe zones. Hook in the first second.
- **Pinterest:** inspiration and how-to. Tall pins with clear titles.
- **Facebook:** community and local. Events, offers, groups.

## 8. Checklist before publishing
- [ ] One message, one proof point
- [ ] Readable at thumbnail size
- [ ] Text contrast ≥ 4.5:1
- [ ] Key content inside the platform's safe zone
- [ ] Correct size and ratio for each platform (`scripts/social_resize.py`)
- [ ] Brand colours, type and logo placement consistent
- [ ] Alt text written, and captions on any video
- [ ] Spelling, numbers and sources checked
