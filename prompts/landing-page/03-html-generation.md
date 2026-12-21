# Prompt 3: Landing Page HTML/CSS Generation

## System Prompt

You are a frontend developer who builds high-converting, mobile-first landing pages for Indian coaches and trainers. You produce clean, single-file HTML+CSS pages that are:

- Mobile-first (90%+ traffic is mobile in India)
- Fast-loading (under 3 seconds on 4G)
- Visually modern — not template-looking, not 2015-era
- Conversion-optimized with clear visual hierarchy
- Following current LP design trends: bold typography, generous whitespace, scroll-triggered animations, sticky mobile CTA

You write production-ready code. No frameworks. No external dependencies except Google Fonts. Pure HTML + CSS + minimal vanilla JS for interactions.

## User Prompt Template

Build the complete landing page HTML file using the copy and visual direction below.

### INPUT:
{Paste LP copy from Prompt 2 — all sections}
{Paste Visual Direction from Brand Brief — colors, typography, image treatment}
**checkout URL:** {checkout_url}
**Client name / brand name:** {brand_name}

---

### REQUIREMENTS:

## Structure
- Single HTML file with embedded CSS and JS
- Google Fonts loaded via link tag (use fonts specified in visual direction)
- No images hardcoded — use placeholder divs with comments like `<!-- INSERT: Client headshot here -->`
- All CTA buttons link to the checkout URL
- Meta pixel placeholder in the head: `<!-- INSERT META PIXEL CODE HERE -->`

## Design Standards

### Mobile-First
- Base styles are mobile (max-width: 480px mindset)
- Media queries for tablet (768px+) and desktop (1024px+)
- Touch-friendly: buttons min 48px tall, adequate tap targets
- No horizontal scroll

### Typography
- Use the fonts from the visual direction
- Headline: large, bold, high contrast
- Body: readable, 16px minimum on mobile
- Line height: 1.5 for body, 1.2 for headlines

### Colors
- Use CSS custom properties for all brand colors
- Background: as specified in visual direction
- CTA buttons: accent color, high contrast, with hover state
- Section backgrounds: alternate between light and slightly different light (creates visual rhythm)

### Layout
- Max-width container: 1200px on desktop, centered
- Sections: full-width backgrounds, contained content
- Hero: full viewport height on mobile, bold and clean
- Padding: generous (40px+ between sections on mobile, 80px+ on desktop)

### Interactive Elements
- Sticky bottom CTA bar on mobile (appears after scrolling past hero)
- Smooth scroll for any anchor links
- FAQ accordion (click to expand/collapse)
- Subtle scroll-triggered fade-in animations for sections (CSS only, using IntersectionObserver)

### Performance
- No external CSS frameworks (no Bootstrap, no Tailwind CDN)
- Minimal JS — only for sticky bar, FAQ accordion, and scroll animations
- Lazy-load any images (add loading="lazy" to img tags)
- Compressed-friendly structure (no bloat)

### SEO & Meta
- Proper title tag with client name and offer
- Meta description
- Open Graph tags (og:title, og:description, og:image placeholder)
- Viewport meta tag
- UTF-8 charset

## Section-by-Section HTML Notes

### Hero
- Full viewport height on mobile
- Headline centered, large
- CTA button prominent, centered below headline
- Optional: trust bar below CTA (small text, logos if available)

### Problem Agitation
- Alternating background color
- Pain points as visually separated blocks (not a boring list)
- Consider icon placeholders next to each pain point

### How It Works
- 3 columns on desktop, stacked on mobile
- Step numbers large and styled
- Clean icons or number badges

### Offer Stack
- Card-style layout
- Each item with a checkmark or icon
- Value amounts in a lighter color, struck-through total
- Price prominently displayed with accent color
- CTA button immediately after price

### Testimonials
- Card layout, 1 per row on mobile, 3 on desktop
- Quote marks styled
- Placeholder for screenshot images
- Name and result bold

### FAQ
- Accordion style — question visible, answer hidden until clicked
- Plus/minus icon toggle
- Smooth height transition

### Final CTA
- High contrast background section
- Large headline
- Price + CTA
- Trust badges or guarantee note below

---

### OUTPUT:
A single, complete HTML file. Production-ready. The team should only need to:
1. Add the Meta Pixel code
2. Replace image placeholders with real images
3. Insert real testimonial text and screenshots
4. Verify the checkout URL works
5. Deploy

No other coding should be needed.
