# UI Design QA Checklist

Use this before handing over any interface design or front-end code.

## 1. Spacing and layout
- [ ] All spacing uses one scale based on 4 px or 8 px (4, 8, 12, 16, 24, 32, 48, 64…). No one-off values like 13 px.
- [ ] Related items sit closer together than unrelated ones. Space inside a group < space between groups.
- [ ] Consistent page margins and a clear column grid (e.g. 12 columns on desktop, 4 on mobile).
- [ ] Text measure: 45-75 characters per line for body text (`max-width: 65ch`).
- [ ] Elements are aligned. Check left edges and baselines.
- [ ] Visual weight is balanced, with one obvious primary action per screen.

## 2. Typography
- [ ] ≤ 2 typefaces. A clear type scale, e.g. 12/14/16/20/24/30/36/48.
- [ ] Body text at least 16 px on the web. Line height 1.4-1.6 for body, 1.1-1.25 for headings.
- [ ] Heading levels (h1→h6) follow the visual hierarchy and don't skip levels.
- [ ] No long passages in all caps or centred text. Add letter spacing (+0.05em) to small caps labels.
- [ ] Numbers in tables use tabular figures (`font-variant-numeric: tabular-nums`).

## 3. Colour and contrast
- [ ] Text contrast ≥ 4.5:1, or ≥ 3:1 for large text (24 px+, or 18.66 px+ bold).
- [ ] UI components and focus indicators ≥ 3:1 against neighbouring colours.
- [ ] Meaning is never carried by colour alone. Add icons, text or patterns too.
- [ ] Colour proportions follow roughly 60-30-10: neutral base / secondary / accent.
- [ ] Error, warning, success and info colours are consistent everywhere.
- [ ] Dark mode, if supported, uses its own tested colours rather than inverted ones.

Check colours with `scripts/color_utils.py contrast FG BG` or `palette`.

## 4. Interactive states
Every interactive element needs:
- [ ] **Default**
- [ ] **Hover**: for pointer devices only (`@media (hover: hover)`)
- [ ] **Focus-visible**: a clear ring, ≥ 2 px, ≥ 3:1 contrast. Never `outline: none` without a replacement.
- [ ] **Active / pressed**
- [ ] **Disabled**: clearly muted, with `aria-disabled` or `disabled`. Explain why if it isn't obvious.
- [ ] **Loading**: spinner or skeleton, and the button doesn't change width.
- [ ] **Selected / checked** where relevant

## 5. Screen states
- [ ] **Empty**: explains what goes here and how to start
- [ ] **Loading**: skeletons that match the final layout
- [ ] **Error**: plain-language message, what to do next, and a retry
- [ ] **Partial / too much**: long names, 0 items, 1 item, 1,000 items, missing images
- [ ] **Success**: confirmation of what happened

## 6. Forms
- [ ] Visible labels, not just placeholders. Mark which fields are optional.
- [ ] Inputs use the correct `type` and `autocomplete` so the right keyboard and autofill appear.
- [ ] Errors show next to the field, in text, and are linked with `aria-describedby`.
- [ ] Validate on blur or submit, not on every keystroke.
- [ ] Primary button describes the action ("Create account", not "Submit").

## 7. Responsive
Test at **320, 375, 768, 1024, 1280 and 1440+ px** wide.
- [ ] No horizontal scrolling at 320 px.
- [ ] Touch targets ≥ 44 x 44 px (24 x 24 px minimum under WCAG 2.2, with spacing).
- [ ] Images use `srcset`/`sizes` and keep their aspect ratio (`aspect-ratio` or width/height set).
- [ ] Navigation collapses sensibly. Nothing important is hidden only on mobile.
- [ ] Respects `prefers-reduced-motion`, `prefers-color-scheme` and 200% zoom.

## 8. Accessibility basics
- [ ] All functions usable by keyboard, in a logical tab order.
- [ ] Images have meaningful `alt` text, or `alt=""` if decorative.
- [ ] Icon-only buttons have an accessible name (`aria-label`).
- [ ] Landmarks used: `header`, `nav`, `main`, `footer`.
- [ ] Page has a `lang` attribute and a unique `<title>`.

## 9. Polish
- [ ] Consistent corner radius, border widths, shadows and icon style.
- [ ] Icons the same size and stroke weight, aligned to the text.
- [ ] Transitions 150-300 ms with ease-out. Nothing blocks the user.
- [ ] Real content used, not lorem ipsum, to check lengths.
