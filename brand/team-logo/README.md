# Amplified Agents team logo: site-ready files

Put all of these at the site root (or change the paths below and in site.webmanifest).
Colors: navy #0E1A2B, teal #12A39A, white only. The wordmark is real outlined artwork from the current site logo.

## Files

| File | Use |
|---|---|
| logo-header-animated.svg | Animated horizontal logo for the dark (navy) header. CSS animation is inside the file. |
| logo-header-animated-light.svg | Same, for white backgrounds. |
| logo-header-static.svg / .png | Static fallback for the header (same artwork, no motion). PNG is 1200px wide. |
| logo-footer-dark.svg / .png | Static horizontal logo for the navy footer. No padding, PNG is 800px wide. |
| logo-footer-light.svg / .png | Same, for a white footer. |
| favicon.ico | 16, 32 and 48px inside. |
| favicon.svg | Vector favicon (single front agent, teal head, reads on light and dark tabs). |
| favicon-16x16.png, favicon-32x32.png | PNG favicons. |
| apple-touch-icon.png | 180x180, full team on navy (iOS needs a solid background). |
| android-chrome-192x192.png, android-chrome-512x512.png | Full team on navy. |
| site.webmanifest | Name "Amplified Agents", theme_color #0E1A2B. Paths assume the site root. |
| og-image.png | 1200x630 share image: navy background, team and wordmark. |

## Exact <head> tags

```html
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32x32.png" type="image/png" sizes="32x32">
<link rel="icon" href="/favicon-16x16.png" type="image/png" sizes="16x16">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#0E1A2B">
<meta property="og:image" content="https://amplifiedagents.ai/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Amplified Agents logo: a team of three friendly AI agents">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://amplifiedagents.ai/og-image.png">
```

Add the usual og:title, og:description and og:url as you already do (keep title 60 characters or fewer, description under 155).

## Header logo: two ways to use the animated SVG

The artwork is 1037 x 380 (about 2.73 : 1). At a 64px header height the width is about 175px.

**1. As an image (simplest, recommended).** The CSS inside the SVG animates in an <img> tag in current browsers. Use <picture> so visitors who ask for reduced motion get the still logo:

```html
<a class="brand" href="/" aria-label="Amplified Agents home">
  <picture>
    <source srcset="/logo-header-static.svg" media="(prefers-reduced-motion: reduce)">
    <img src="/logo-header-animated.svg" width="175" height="64" alt="Amplified Agents">
  </picture>
</a>
```

Tested in Chrome: a plain <img> keeps animating even when "reduce motion" is on, so the <picture> wrapper is what honors that setting. Animation also works as a CSS background-image.

**2. Inline (paste the SVG markup into the HTML).** It animates too, and it honors prefers-reduced-motion by itself (the rule is inside the SVG's style block). Notes: the SVG uses ids and class names prefixed "aah" and "aa-", so use it once per page, and don't paste the static or footer files inline on the same page (they use different prefixes: aas, aaf). The existing header uses aria-hidden on the svg inside a labelled link; do the same.

Neither approach needs JavaScript. The animation file is about 12 KB.

## Footer

```html
<img src="/logo-footer-dark.svg" width="200" height="68" alt="Amplified Agents">
```

Use logo-footer-light.svg on a white footer.

## Notes

- favicon.svg is the simplified single-agent head; the full team is too small to read at 16px.
